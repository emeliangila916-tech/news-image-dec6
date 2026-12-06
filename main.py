#!/usr/bin/env python3
"""Ship the December 6 world-news front page.

This entry's image (``entry.png``, kept next to this script) is a
dense newspaper front page: one headline, eight illustrated stories
and twenty one-line briefs, 29 stories from six continents. The
picture itself was drawn ahead of time by a local build tool; this
program's job is only to hand it to the competition runner, safely.

It uses nothing but the Python standard library, because that is all
the runner provides. Before it writes anything it takes the PNG
apart chunk by chunk, checks every chunk's CRC, reads the size out
of the IHDR header, and refuses a file that is too big, oddly
shaped, or damaged. After copying it reads the output back and
compares SHA-256 digests, so a bad write fails loudly instead of
being submitted quietly.

Usage:
    python3 main.py                       # write /output/entry.png
    python3 main.py --output-dir DIR      # write DIR/entry.png
    MAKEFUN_OUTPUT_DIR=DIR python3 main.py
    python3 main.py --verify-only         # check the image, write nothing
    python3 main.py --list-chunks          # print the PNG chunk inventory
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

SOURCE_NAME = "entry.png"
SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


class BadImage(Exception):
    """The bundled PNG failed validation."""


def digest(data):
    """SHA-256 of ``data`` as a hex string."""
    return hashlib.sha256(data).hexdigest()


def fail(message):
    """Print an error to stderr; the caller turns it into exit code 1."""
    print(f"error: {message}", file=sys.stderr)


def iter_chunks(data):
    """Yield (type, payload) for every chunk in PNG ``data``.

    Verifies each chunk's CRC as it goes, insists the first chunk
    is IHDR, and stops at IEND. Raises BadImage on any problem.
    """
    if len(data) < len(SIGNATURE) + 8:
        raise BadImage("file is too short to be a PNG at all")
    if data[: len(SIGNATURE)] != SIGNATURE:
        raise BadImage("missing PNG signature, not a PNG file")

    pos = len(SIGNATURE)
    first = True
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        ctype = data[pos + 4 : pos + 8]
        start = pos + 8
        end = start + length
        if end + 4 > len(data):
            raise BadImage(f"chunk {ctype.decode('latin-1')} runs past the end of the file")
        payload = data[start:end]
        (stored,) = struct.unpack(">I", data[end : end + 4])
        computed = zlib.crc32(ctype)
        computed = zlib.crc32(payload, computed) & 0xFFFFFFFF
        if computed != stored:
            raise BadImage(
                f"chunk {ctype.decode('latin-1')} CRC mismatch: "
                f"stored {stored:08x}, computed {computed:08x}"
            )
        if first:
            if ctype != b"IHDR":
                raise BadImage("first chunk is not IHDR")
            if len(payload) != 13:
                raise BadImage(f"IHDR is {len(payload)} bytes, expected 13")
            first = False
        yield ctype, payload
        pos = end + 4
        if ctype == b"IEND":
            if pos != len(data):
                raise BadImage("trailing bytes after the IEND chunk")
            return
    raise BadImage("no IEND chunk found, file is truncated")


def validate(data):
    """Check the whole PNG and return its (width, height)."""
    if len(data) > MAX_BYTES:
        raise BadImage(f"file is {len(data)} bytes, over the {MAX_BYTES} byte limit")
    width = height = 0
    seen_iend = False
    for ctype, payload in iter_chunks(data):
        if ctype == b"IHDR":
            width, height = struct.unpack(">II", payload[:8])
            if width <= 0 or height <= 0:
                raise BadImage(f"invalid dimensions {width}x{height}")
            if width > MAX_SIDE or height > MAX_SIDE:
                raise BadImage(f"dimensions {width}x{height} exceed {MAX_SIDE}x{MAX_SIDE}")
        if ctype == b"IEND":
            seen_iend = True
    if width == 0:
        raise BadImage("no IHDR chunk found")
    if not seen_iend:
        raise BadImage("no IEND chunk found")
    return width, height


def load_source():
    """Read the bundled image; return (bytes, path)."""
    path = Path(__file__).resolve().parent / SOURCE_NAME
    try:
        return path.read_bytes(), path
    except OSError as exc:
        raise BadImage(f"cannot read {path}: {exc}") from exc


def pick_output_dir(argv):
    """Decide where entry.png goes: flag, env var, then /output."""
    if "--output-dir" in argv:
        idx = argv.index("--output-dir")
        if idx + 1 >= len(argv):
            fail("--output-dir needs a directory argument")
            sys.exit(2)
        return Path(argv[idx + 1])
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(override) if override else Path("/output")


def verify_only():
    """Check the bundled image without writing anything."""
    try:
        data, path = load_source()
        width, height = validate(data)
    except BadImage as exc:
        fail(f"verification failed: {exc}")
        return 1
    print(
        f"verified OK: {path} ({len(data)} bytes, "
        f"{width}x{height}, sha256 {digest(data)[:12]}...)"
    )
    return 0


def list_chunks():
    """Print each chunk's type and payload size, then the dimensions."""
    try:
        data, path = load_source()
        width, height = validate(data)
    except BadImage as exc:
        fail(f"verification failed: {exc}")
        return 1
    print(f"{path} ({len(data)} bytes, {width}x{height}):")
    for ctype, payload in iter_chunks(data):
        print(f"  {ctype.decode('latin-1'):4s} {len(payload):7d} bytes")
    return 0


def run(argv):
    """Copy the validated image to the output directory."""
    try:
        data, path = load_source()
        width, height = validate(data)
    except BadImage as exc:
        fail(f"image check failed: {exc}")
        return 1

    source_hash = digest(data)
    out_dir = pick_output_dir(argv)
    out_path = out_dir / SOURCE_NAME
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(data)
        os.chmod(out_path, 0o644)
        written = out_path.read_bytes()
    except OSError as exc:
        fail(f"could not write output: {exc}")
        return 1

    if digest(written) != source_hash:
        fail("output hash does not match the source image, refusing to continue")
        return 1

    print(
        f"done: wrote {out_path} ({len(written)} bytes, "
        f"{width}x{height}, sha256 {source_hash[:12]}...)"
    )
    return 0


def main(argv):
    if "--verify-only" in argv:
        return verify_only()
    if "--list-chunks" in argv:
        return list_chunks()
    return run(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

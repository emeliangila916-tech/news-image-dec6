#!/usr/bin/env python3
"""Deliver the December 6 world-news front page image.

This program does one small job: it takes the finished newspaper front
page (entry.png, sitting next to this script) and places an exact copy
at the location the competition runner expects. Nothing is redrawn or
re-encoded here, so the bytes that come out are the bytes that went in.

Because the whole point of this entry is that the picture is produced
the same way every time, the program also inspects the PNG before it
hands it over: it walks the chunk structure, checks every chunk's CRC,
reads the declared width and height out of the header, and refuses to
ship a file that is too big, oddly shaped, or damaged. A bad file fails
loudly instead of being submitted quietly.
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

# The finished front page, kept beside this script in the repository.
SOURCE_NAME = "entry.png"

# Hard limits the competition puts on the deliverable.
MAX_FILE_BYTES = 1_048_576
MAX_SIDE_PIXELS = 1024

# PNG's eight-byte file signature, the fixed marker every valid PNG
# starts with.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class ImageProblem(Exception):
    """Raised when the PNG fails any part of the integrity check."""


def sha256_hex(data: bytes) -> str:
    """Return the SHA-256 digest of a byte string as hex text."""
    return hashlib.sha256(data).hexdigest()


def _check_chunk_crc(chunk_type: bytes, payload: bytes, stored_crc: int) -> None:
    """Compare a chunk's stored CRC against the value recomputed here."""
    computed = zlib.crc32(chunk_type)
    computed = zlib.crc32(payload, computed) & 0xFFFFFFFF
    if computed != stored_crc:
        raise ImageProblem(
            f"chunk {chunk_type.decode('latin-1')} CRC mismatch: "
            f"stored {stored_crc:08x}, computed {computed:08x}"
        )


def inspect_png(data: bytes) -> tuple[int, int]:
    """Fully validate PNG bytes and return its (width, height).

    Walks the file chunk by chunk, verifying each chunk's CRC, insisting
    the first chunk is IHDR and the last is IEND, and pulling the image
    dimensions out of IHDR. Any structural problem raises ImageProblem
    with a plain-language explanation of what went wrong.
    """
    if len(data) > MAX_FILE_BYTES:
        raise ImageProblem(
            f"file is {len(data)} bytes, over the {MAX_FILE_BYTES} byte limit"
        )
    if len(data) < len(PNG_SIGNATURE) + 8:
        raise ImageProblem("file is too short to be a PNG at all")
    if data[: len(PNG_SIGNATURE)] != PNG_SIGNATURE:
        raise ImageProblem("missing PNG signature, not a PNG file")

    offset = len(PNG_SIGNATURE)
    first_chunk = True
    saw_iend = False
    width = height = 0

    while offset + 8 <= len(data):
        (chunk_len,) = struct.unpack(">I", data[offset : offset + 4])
        chunk_type = data[offset + 4 : offset + 8]
        body_start = offset + 8
        body_end = body_start + chunk_len
        if body_end + 4 > len(data):
            raise ImageProblem(
                f"chunk {chunk_type.decode('latin-1')} runs past the end of the file"
            )
        payload = data[body_start:body_end]
        (stored_crc,) = struct.unpack(">I", data[body_end : body_end + 4])
        _check_chunk_crc(chunk_type, payload, stored_crc)

        if first_chunk:
            if chunk_type != b"IHDR":
                raise ImageProblem("first chunk is not IHDR")
            if len(payload) != 13:
                raise ImageProblem(f"IHDR is {len(payload)} bytes, expected 13")
            width, height = struct.unpack(">II", payload[:8])
            if width <= 0 or height <= 0:
                raise ImageProblem(f"invalid dimensions {width}x{height}")
            if width > MAX_SIDE_PIXELS or height > MAX_SIDE_PIXELS:
                raise ImageProblem(
                    f"dimensions {width}x{height} exceed the "
                    f"{MAX_SIDE_PIXELS}x{MAX_SIDE_PIXELS} limit"
                )
            first_chunk = False

        if chunk_type == b"IEND":
            saw_iend = True
            offset = body_end + 4
            break
        offset = body_end + 4

    if first_chunk:
        raise ImageProblem("no IHDR chunk found")
    if not saw_iend:
        raise ImageProblem("no IEND chunk found, file is truncated")
    if offset != len(data):
        raise ImageProblem("trailing bytes after the IEND chunk")

    return width, height


def load_source() -> tuple[bytes, Path]:
    """Read the bundled entry.png and return its bytes and path."""
    source_path = Path(__file__).resolve().parent / SOURCE_NAME
    try:
        data = source_path.read_bytes()
    except OSError as exc:
        raise ImageProblem(f"cannot read {source_path}: {exc}") from exc
    return data, source_path


def output_directory(argv: list[str]) -> Path:
    """Pick where the copy goes.

    An explicit --output-dir <path> argument wins; otherwise the
    competition runner's MAKEFUN_OUTPUT_DIR is used; without either,
    fall back to the conventional /output directory.
    """
    if "--output-dir" in argv:
        idx = argv.index("--output-dir")
        if idx + 1 >= len(argv):
            print("--output-dir needs a directory argument", file=sys.stderr)
            sys.exit(2)
        return Path(argv[idx + 1])
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(override) if override else Path("/output")


def verify_only() -> int:
    """Check the bundled image without copying it anywhere."""
    try:
        data, source_path = load_source()
        width, height = inspect_png(data)
    except ImageProblem as exc:
        print(f"verification failed: {exc}", file=sys.stderr)
        return 1
    digest = sha256_hex(data)
    print(
        f"verified OK: {source_path} ({len(data)} bytes, "
        f"{width}x{height}, sha256 {digest[:12]}...)"
    )
    return 0


def main(argv: list[str]) -> int:
    if "--verify-only" in argv:
        return verify_only()

    try:
        data, source_path = load_source()
        width, height = inspect_png(data)
    except ImageProblem as exc:
        print(f"image check failed: {exc}", file=sys.stderr)
        return 1

    source_digest = sha256_hex(data)
    out_dir = output_directory(argv)
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / SOURCE_NAME
        out_path.write_bytes(data)
        os.chmod(out_path, 0o644)
        written = out_path.read_bytes()
    except OSError as exc:
        print(f"could not write output: {exc}", file=sys.stderr)
        return 1

    if sha256_hex(written) != source_digest:
        print(
            "output hash does not match the source image, refusing to continue",
            file=sys.stderr,
        )
        return 1

    print(
        f"done: wrote {out_path} ({len(written)} bytes, "
        f"{width}x{height}, sha256 {source_digest[:12]}...)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

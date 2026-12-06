[![Bounty](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/emeliangila916-tech/news-image-dec6/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard)
[![Reward](https://make.fun/badge/news-image-20261206/emeliangila916-tech/news-image-dec6/reward.svg)](https://make.fun/bounty/news-image-20261206/leaderboard)

# news-image-dec6 — December 6 World News, One Front Page

A 1024×1024 newspaper front page summing up the world news of
**December 6, 2026**, drawn as a single image (`entry.png`).

## What's on the front page

**Headline** — The gunman in the Fort Hood shooting, Hasan, is executed
by firing squad — the first time the U.S. military has used a firing
squad since World War II.

**Three section stories**

- A tunnel fire in Fujian kills 26 people.
- An F-16 crash is suspected to have been caused by friendly fire.
- The Houthis threaten Riyadh.

**Bottom briefs**

- Trump speaks at the Reagan Library.
- Lula has a skin lesion removed.
- MI6 says 600,000 Russian soldiers have been killed.

## How the image is made

`main.py` is a small, dependency-free Python 3.13 program. It does not
redraw anything: it copies the finished `entry.png` next to it into the
output directory and verifies the copy byte for byte.

```bash
# Produce the entry (writes /output/entry.png)
python3 main.py

# Or point the output somewhere else (flag wins over the env var)
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
python3 main.py --output-dir /tmp/out

# Check the image without copying it
python3 main.py --verify-only
```

Before writing anything, the program fully validates the PNG: it walks
the chunk structure, verifies every chunk's CRC, reads the dimensions
from IHDR, and rejects files over 1,048,576 bytes or larger than
1024×1024. After copying, it re-reads the output and compares SHA-256
hashes; any mismatch aborts with exit code 1. The output file is
written with mode 0644.

## Determinism

The deliverable is a fixed image file, so running the program twice
produces byte-identical output — the same SHA-256 every time. The run
prints a one-line summary (byte count, the first 12 hex characters of
the SHA-256, and the image dimensions) so the result can be checked at
a glance.

## Bounty

- **Reward:** 100 USDC, shared by 50 winners
- **Bounty:** [news-image-20261206](https://make.fun/bounty/news-image-20261206)
- **Deadline:** 2026-12-08 08:00 CST

## License

MIT — see [LICENSE](LICENSE).

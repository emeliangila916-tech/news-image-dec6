[![Bounty](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/emeliangila916-tech/news-image-dec6/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard)
[![Reward](https://make.fun/badge/news-image-20261206/emeliangila916-tech/news-image-dec6/reward.svg)](https://make.fun/bounty/news-image-20261206/leaderboard)

# news-image-dec6 — December 6 World News, One Front Page

A 1024×1024 newspaper front page summing up the world news of
**December 6, 2026**, drawn as a single image (`entry.png`).

## What's on the front page

29 stories from six continents, in the style of the classic dense
front page: one headline, eight illustrated stories, twenty briefs.

**Headline** — The gunman in the Fort Hood shooting, Hasan, is executed
by firing squad — the first time the U.S. military has used a firing
squad since World War II.

**The day in pictures** (eight illustrated stories)

- A tunnel fire in Fujian kills 26 people.
- An F-16 goes down over the Strait of Hormuz; the pilot is rescued
  by a drone boat and friendly fire is suspected.
- The Houthis threaten Riyadh.
- Russian strikes hit Kyiv and the Kaniv dam, killing 12.
- Iran claims five tankers were hit in the Strait of Hormuz.
- Gunmen attack the Reko Diq mine in Pakistan; eight are killed.
- Gambia votes, with marbles as ballots, as Barrow seeks a third term.
- Flooding swamps tents in Gaza.

**World in brief** (twenty one-liners)

Trump's Reagan Library speech · Lula's skin lesion removed · MI6's
600,000 Russian dead · Mangione's apology · U.S. jobs down 6,000 ·
henna joins UNESCO's heritage list · Nvidia delays its filing ·
Waltz named press secretary · Putin to skip the G20 · CIA on Iran's
oil income · OpenAI and Anthropic flag encryption flaws · MI6 on
Russian AI disinformation · Australia's 40°C heat · Zaporizhzhia
back on the grid · Israel seeks a UN meeting on Syria · Bangladesh
presses India over a border fence · the icebreaker Leningrad
launches · Georgia's SEC title · Indiana's Big Ten crown ·
Jennifer Hudson at the Vatican.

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

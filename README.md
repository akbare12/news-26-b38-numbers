# The World in One Page — 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b38-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b38-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One 1024×1024 front page summing up **Thursday 26 November 2026** in
**50 stories**: 3 heroes, 10 cards, 37 more in the ALSO rail.

## Layout (V36)

- Masthead + a two-line **DATE CHECK**: every story is verified for
  Thursday 26 November 2026; events from 25 Nov are marked `[CL]`.
- **Left rail (30%)** — ALSO, a full-height column of 37 more stories.
- **Right (70%), top to bottom** — three hero bands stacked horizontally
  (art left, text right), a 2×5 card grid, a full-width world-map strip
  with 12 pins, and a thin 25 Nov → 26 Nov timeline.
- Tags: `[C]` confirmed · `[R]` reported · `[CL]` claim / 25 Nov event.
- Map pins: New York, Washington, London, Cologne, Kyiv, Jerusalem,
  Gaza, Hormuz, Dubai, Bangkok, Bogor, Pyongyang — each label placed in
  a free lane with a real leader line to its dot.

## The three heroes

1. **Macy's 100th Thanksgiving Parade postponed** — first weather
   postponement ever; rescheduled Sat 28 Nov, 08:30 ET, gusts 60 mph.
2. **IRGC claims two tankers hit by mines in Hormuz** — a supertanker
   carrying 2M barrels among them; UKMTO confirms a projectile blast
   50 nm west of Dubai, crew safe.
3. **Markets rebound as Trump tariffs look milder** — STOXX +1.6%,
   MSCI +0.4%; levies on 14 partners will not stack on July tariffs.

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow
  (1024×1024). All text is measured with real font metrics against the
  real column widths; every fit rule is asserted in the script, including
  map pin/label clearance and a duplicate-story scan.
- `main.py` is standard-library only: it copies the pre-rendered
  `entry.png` into `$MAKEFUN_OUTPUT_DIR` and verifies the copy by
  SHA-256. It never imports Pillow or any third-party package.

## Verification

- `entry.png`: 264266 bytes
- SHA-256: `5b9089bc69d560fad9a6d21ca16d8557fcce80172a2c8e146c31b1dd7ce38c7b`
- Dimensions: 1024×1024, RGB
- Stories: 50 (3 heroes + 10 cards + 37 ALSO)
- Stdlib-venv simulation (fresh venv without Pillow, different cwd,
  empty output dir, read-only repo copy): exit 0, output SHA-256 matches.
- Sources: Reuters, AP, BBC, CNN, UKMTO, ONS, FCC, European Council.

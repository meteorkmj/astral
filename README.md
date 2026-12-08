# Astral Age Sprint: One Minute of Star Magic

[![make.fun bounty](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/meteorkmj/astral/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/meteorkmj/astral/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

- Bounty: https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c
- Prize: $2 total across 10 places (1st $0.63 / 2nd $0.43 / 3rd $0.30 / 4th $0.21 / 5th $0.15 / 6th $0.10 / 7th $0.07 / 8th $0.05 / 9th $0.04 / 10th $0.02, per the kit's payout curve)
- Deadline (Beijing): 2026-12-11 10:00 (Round 1 ends 2026-12-09 13:16)
- Entrants: 3,130

## Entry

A 45-second vertical video (1080×1920, H.264 + AAC), one continuous shot:
a hooded traveller holding a small glowing orb stands under an 80s New Age
sky — indigo/magenta/cyan nebulae, a starfield streaming past as the camera
pushes in, and a golden portal that opens and pulls the viewer in (the
astral journey moment), with the traveller still there, reaching for the
light, in the final frames. The soundtrack is a synthesised ambient pad
with chimes.

Everything is generated in code (`generate_video.py`, numpy + PIL +
ffmpeg); no stock footage, no borrowed art or music, no real people.

## Files (repo contents)

| File | Notes |
|---|---|
| `video.mp4` | 45.0 s, 1080×1920, H.264 + AAC, 18.6 MB (< 100 MiB) |
| `keyframes.jpg` | 1004×886, 143,065 bytes (< 1 MiB); made with the exact ffprobe/ffmpeg commands from RULES.txt |
| `main.py` | stdlib only; copies `keyframes.jpg` to `/output/entry.png`, prints the path |
| `generate_video.py` | the program that made the video (run on our own machine) |
| `LICENSE` | MIT |

`still-*.png` intermediates are intentionally not kept in the repo
(RULES.txt: leave them out).

## Local verification

- `ffprobe`: video H.264 1080×1920 24 fps 45.000 s; audio AAC 45.000 s.
- `keyframes.jpg`: 1004×886, 143,065 bytes — gate caps are 1024×1024 and
  1,048,576 bytes. PASS.
- `main.py` run locally writes `/output/entry.png` (identical bytes to
  `keyframes.jpg`). PASS.
- Visually checked the sheet: hooded traveller present in first and last
  stills, portal rings + glow grow through the middle stills, no cuts,
  no text, no watermark.

## Status

Prepared for submission: the user has confirmed this entry and a Solana
wallet is linked to @meteorkmj for signing ("make.fun entry v1"). This
repository is the public entry repository (meteorkmj/astral).

## Regenerate

```
python3 generate_video.py   # needs numpy, Pillow, ffmpeg; ~3 minutes
```

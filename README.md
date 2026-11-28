[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/chrihh/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/chrihh/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# 27 November 2026: The World in One Page

Entry for the make.fun bounty **news-image-20261127** — "Sum up
27 November's world news in one image."

`main.py` is a pure-stdlib Python program that draws a one-page
morning-edition broadsheet of the day's world news — a hand-built
5×7 pixel typeface, flat-shape pictures (two tankers burning on
mines between the headlands of the Strait of Hormuz; a Thanksgiving
parade balloon slumped in the rain) and a from-scratch PNG encoder —
and writes it to `/output/entry.png` (or
`$MAKEFUN_OUTPUT_DIR/entry.png`). No network, no randomness, no
clock: two runs write the same bytes. The image is 1024×1024 and
well under the 1 MiB cap.

The day it sums up, Friday 27 November 2026:

- **Lead** — Iran's Revolutionary Guards said two oil tankers
  exploded and caught fire after striking naval mines near Khasab
  port and east of the Strait of Hormuz; Kuwait summoned Iran's
  envoy after the drone that killed two Italian technicians was
  confirmed Iranian-made.
- A US Thanksgiving storm cancelled 400 flights, left 724,000
  homes without power and pushed the New York parade to Saturday.
- Spain votes in a snap election on Sunday amid housing anger,
  days after a migrant boat tragedy off the Canary Islands killed
  at least 10 people.
- Russia passed a record defence budget — spending may top
  $1.3 trillion — as its strikes on Ukraine killed five.
- All hostages were freed after a 16-hour supermarket siege in
  Colombia.
- OpenAI sued Apple, accusing it of stealing trade secrets.
- In the numbers: 104 attacks in Yemen in 24 hours, as counted by
  the Houthis; UN agencies warn hunger will worsen in 16
  countries.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

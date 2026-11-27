# The World in One Picture — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/ALENSALIM/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/ALENSALIM/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

![news-image-20261127](entry.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-blue.svg)](main.py)
[![Size](https://img.shields.io/badge/image-1024%C3%971024-lightgrey.svg)](entry.png)
[![make.fun](https://img.shields.io/badge/make.fun-news--image--20261127-orange.svg)](https://make.fun/bounty/news-image-20261127)

An entry for the make.fun bounty [`news-image-20261127`](https://make.fun/bounty/news-image-20261127) — one image summing up a single day of world news.

## What it is

A newspaper front page that sums up Friday 27 November 2026's world news in
a single 1024×1024 image — drawn entirely in code, with no photographs and
no network access at run time.

- **Lead:** SpaceX's Starmind — US regulators clear a million orbital AI
  data-centre satellites, the biggest constellation ever approved.
- **Also on the page:** Nvidia chief Jensen Huang's apology and return,
  the Houthi strike on Aramco's Jazan refinery, Thanksgiving travel storms
  and US GDP revised up to 4.3%, the biggest Russia–Ukraine prisoner swap,
  Kim Jong Un's nuclear expansion vow, and an eight-item IN BRIEF strip.

Built for the [make.fun](https://make.fun/) bounty
`news-image-20261127` — "Sum up 27 November's world news in one image".

## How to run

```sh
# Build the image (needs Pillow, build time only)
python3 draw.py        # writes entry.png (1024x1024, < 1 MiB)

# Run the entry (Python standard library only)
python3 main.py        # copies entry.png to /output/entry.png
```

`main.py` copies the bundled `entry.png` to `/output/entry.png` (creating
`/output` if needed). It never deletes the output folder, uses no network,
no timestamps and no randomness — two runs produce byte-identical output.

## Layout

Newsprint-cream paper (`#f7f2e7`), black ink, one red accent (`#b3271e`),
deep space blue (`#1b2a4a`) used only inside the lead illustration.
Masthead, lead story with a drawn space illustration, two supporting rows
with drawn thumbnails, an IN BRIEF strip, and a footer.

## License

MIT — see [LICENSE](LICENSE).

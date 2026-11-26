# World News Poster — Thursday 26 November 2026

[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/kimdubu1993-cyber/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/kimdubu1993-cyber/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

An entry for the [make.fun news-image-20261126 bounty](https://make.fun/bounty/news-image-20261126).

`main.py` is a small Python 3.13 program that uses only the standard library — no packages to install and nothing to download. When it runs, it draws a single square poster — 1024 by 1024 pixels — that sums up the world news of Thursday 26 November 2026, and saves it as `entry.png` in the output folder (`/output/entry.png` in the judging environment). Everything in the picture is painted in code: headlines, layout, colours, and shapes are all laid out by the script itself. The result is fully deterministic, so every run produces exactly the same bytes — no network access, no random numbers, and no outside files are involved.

## Running it locally

Point the output folder at a local directory and run the script with Python 3.13:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png`. To reproduce the judging layout instead, leave `MAKEFUN_OUTPUT_DIR` unset and the program falls back to `/output/entry.png`.

## License

MIT — see [LICENSE](LICENSE).

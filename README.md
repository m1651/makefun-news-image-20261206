# The World Today — Sunday 6 December 2026 in One Image

[![Competition](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/m1651/makefun-news-image-20261206/rank.svg)](https://make.fun/leaderboard)
[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/m1651/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A program that draws a single newspaper-style front page summing up the
world news of **Sunday 6 December 2026** (UTC), as reported by 08:30 UTC
that day, and writes it to `/output/entry.png` — a 1024×1024 PNG under
1 MiB.

## The page

- **Lead — The Gambia votes:** polls closed on Saturday 5 December in a
  presidential election with 1.15 million people registered; President
  Adama Barrow seeks a third term and final results are due on Sunday
  night. (Reuters)
- **Yemen / Red Sea:** the Saudi-led coalition launched a "decisive
  military response" after a Houthi missile hit a pier at Farasan port
  and a missile was fired towards Riyadh. (Reuters)
- **Strait of Hormuz:** UN Secretary-General António Guterres floated
  trading a reopening of the strait for Iranian enrichment rights, and
  US Central Command confirmed an F-16 pilot ejected safely off Oman.
  (Reuters / US Central Command)
- **Pakistan:** the hostage standoff at Barrick's Reko Diq copper mine
  entered a fourth day — about two dozen staff held, including two
  Australians; five people killed. (Associated Press)
- **London / security:** MI6 chief Blaise Metreweli warned at the Doha
  Forum that AI could bring "catastrophic" cyber disruption. (Reuters)
- **Also today:** Bitcoin below $50,000 for the first time since 2024;
  Nvidia delays its 10-Q; MI6 puts Russian war deaths above 600,000;
  US payrolls fell 6,000 in November.

Every story names its source and the edition date; each story's text
states the day its events happened, as a Sunday paper reports Saturday's
news. All news text is embedded in `main.py` — the program needs no
network. Each story card carries a small scene drawn in code.

## Run

```sh
python3 -P -s main.py        # writes /output/entry.png
```

Requires Python 3.13 and Pillow. The two DejaVu fonts in `fonts/` are
bundled so the page renders identically anywhere; the program falls back
to the system DejaVu fonts if they are present instead.

## License

MIT — see `LICENSE`.

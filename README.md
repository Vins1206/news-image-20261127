# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![make.fun rank](https://make.fun/badge/news-image-20261127/Vins1206/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![make.fun reward](https://make.fun/badge/news-image-20261127/Vins1206/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One image summing up world news for **Friday 27 November 2026**: a
poster — "THE WORLD TODAY" — led by one big procedurally textured
night scene of the day's lead story (drones over Kuwait's harbour, the
Kuwait Towers on a lit skyline, tracer fire, a blast with sparks and a
fractal smoke plume, lights reflected in the water), with six stories
from the day in large type throughout and textured scene bands for
Gaza and the US storm.

- **Lead:** drone strike in Kuwait kills two Italian technicians; Iran denies any role.
- **Gaza:** 10 killed as Hamas weighs its response.
- **United States:** Thanksgiving storm cuts power to 500,000+; the 100th Macy's parade moves to Saturday, a first.
- **Chess:** Gukesh and Sindarov draw Game 3 of the World Championship.
- **Britain:** net migration falls to its lowest since 1997.
- **Mediterranean:** diesel tanker capsizes off Ibiza; one dead.

## Run

```sh
python3 main.py
```

Pure Python 3.13 standard library only — no network, no randomness, no
clock. Deterministic: every run writes the same bytes to
`/output/entry.png` (override with `MAKEFUN_OUTPUT_DIR`). Output is a
1024x1024 PNG, well under 1 MiB.

## License

MIT — see [LICENSE](LICENSE).

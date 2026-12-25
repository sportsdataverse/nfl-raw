# **nfl-raw** <a href='https://py.sportsdataverse.org'><img alt="sportsdataverse-py logo" src='https://raw.githubusercontent.com/sportsdataverse/sportsdataverse-py/main/docs/static/img/sdv-py-logo.png' align="right" width="20%" min-width="100px"/></a>

**Raw NFL game JSON from api.nfl.com and ESPN, one file per game, 1999 to the current season.**

<!-- badges: start -->

[![scrape](https://img.shields.io/github/actions/workflow/status/sportsdataverse/nfl-raw/scrape_nfl_raw.yml?branch=main&label=scrape&logo=github&style=for-the-badge)](https://github.com/sportsdataverse/nfl-raw/actions/workflows/scrape_nfl_raw.yml?query=branch%3Amain)
[![tests](https://img.shields.io/github/actions/workflow/status/sportsdataverse/nfl-raw/tests.yml?branch=main&label=tests&logo=github&style=for-the-badge)](https://github.com/sportsdataverse/nfl-raw/actions/workflows/tests.yml?query=branch%3Amain)
[![orphan scripts](https://img.shields.io/github/actions/workflow/status/sportsdataverse/nfl-raw/orphan_scripts.yml?branch=main&label=orphan%20scripts&logo=github&style=for-the-badge)](https://github.com/sportsdataverse/nfl-raw/actions/workflows/orphan_scripts.yml?query=branch%3Amain)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-blue.svg?style=for-the-badge)](https://github.com/sportsdataverse/nfl-raw/blob/main/LICENSE)
[![Contributors](https://img.shields.io/github/contributors/sportsdataverse/nfl-raw?style=for-the-badge)](https://github.com/sportsdataverse/nfl-raw/graphs/contributors)
[![GitHub stars](https://img.shields.io/github/stars/sportsdataverse/nfl-raw?logo=github&style=for-the-badge)](https://github.com/sportsdataverse/nfl-raw)
[![X Follow](https://img.shields.io/twitter/follow/SportsDataverse?color=blue&label=%40SportsDataverse&logo=x&style=for-the-badge)](https://x.com/SportsDataverse)

<!-- badges: end -->

This repository only saves what the two sources answer. Reshaping, modeling and publishing happen in
[`nfl-data`](https://github.com/sportsdataverse/nfl-data), and the finished tables are
[release files](https://github.com/sportsdataverse/sportsdataverse-data/releases). To load data, start there or
with [`sportsdataverse-py`](https://py.sportsdataverse.org).

It is an unofficial copy. Neither source documents its API, and both can change without notice.

## **Pipeline diagram**

```mermaid
flowchart LR
  A[api.nfl.com<br/>weekly game details] -->|nfl_raw_01 to 03| B[nfl-raw<br/>nfl/raw and nfl/box_scores]
  E[ESPN<br/>summaries and plays] -->|nfl_espn_01| F[nfl-raw<br/>nfl/espn]
  B --> X[nfl/espn/crosswalk]
  F -->|nfl_espn_02| X
  B -->|raw.githubusercontent.com| D[nfl-data]
  F --> D
  D -->|release upload| R[sportsdataverse-data releases]
```

The api.nfl.com capture has two steps. The first saves whole weeks to a local cache, `data/raw/`, which git ignores.
The second splits each week into one file per game under `nfl/raw/`, and those are the files committed here.

## **What it produces**

| Stage | What it saves | Path | Seasons saved |
|---|---|---|---|
| `nfl_raw_01_scrape.py` | Game summary and drive chart for each game from api.nfl.com | `nfl/raw/{season}/{game_id}.json` | 1999 to 2026 |
| `nfl_raw_02_extract.py` | The same game files, split again from the local weekly cache with no requests | `nfl/raw/{season}/{game_id}.json` | 1999 to 2026 |
| `nfl_raw_03_box_scores.py` | Team and player box scores for finished games from api.nfl.com | `nfl/box_scores/{season}/{game_id}.json` | 1999 to 2026 |
| `nfl_espn_01_summary_scrape.py` | ESPN's game summary, and its play list with the players in each play | `nfl/espn/raw/{season}/{event_id}.json.gz`, `nfl/espn/plays/{season}/{event_id}.json.gz` | 1999 to 2026 |
| `nfl_espn_02_crosswalk.py` | Matches ESPN games and teams to the api.nfl.com ones | `nfl/espn/crosswalk/games.json`, `teams.json` | 1999 to 2026 |
| `nfl_espn_03_alt_players.py` | Matches ESPN players to CBS, Fox and Yahoo player ids | `nfl/espn/crosswalk/players_{provider}.json` | See the file |

- `game_id` is the nflverse one, `{season}_{week:02d}_{away}_{home}`: `2024_01_BAL_KC`. Preseason files, saved from
  2026 on, read `2026_PRE3_WAS_BAL`.
- Postseason weeks carry on from the regular season: 19 to 22 from 2021 on, 18 to 21 before that.
- Relocated teams keep the code of the time: the Rams are `STL` before 2016.
- Seasons are the starting year: 2025 is the 2025-26 season, with its January and February games.

## **Usage**

### **Read a game without cloning**

The tree is several gigabytes, so fetch the files you need instead of cloning it:

```python
import requests

url = (
    "https://raw.githubusercontent.com/sportsdataverse/nfl-raw/main/"
    "nfl/raw/2024/2024_01_BAL_KC.json"
)
game = requests.get(url, timeout=30).json()
```

ESPN files are gzipped:

```python
import gzip
import json

import requests

url = (
    "https://raw.githubusercontent.com/sportsdataverse/nfl-raw/main/"
    "nfl/espn/raw/2002/220905019.json.gz"
)
summary = json.loads(gzip.decompress(requests.get(url, timeout=30).content))
```

### **Run the capture**

```sh
uv sync                                          # once
bash scripts/daily_nfl_scraper.sh                # current season, both sources
bash scripts/daily_nfl_scraper.sh -s 2025 -e 2025 -t "REG POST"
bash scripts/espn_nfl_backfill.sh -s 1999 -e 2024  # past ESPN seasons, newest first, skipping saved games
```

`daily_nfl_scraper.sh` commits and **pushes**. `espn_nfl_backfill.sh` commits each season and leaves the push to you;
without `-e` it starts from the current season.
To run one stage without touching git, leave out `--commit`:

```sh
.venv/bin/python python/nfl_raw_01_scrape.py -s 2024 -e 2024
.venv/bin/python python/nfl_raw_03_box_scores.py -s 2024 -e 2024
.venv/bin/python python/nfl_espn_01_summary_scrape.py -s 2024 -e 2024
```

| Setting | Default | What it does |
|---|---|---|
| `--delay` on `nfl_raw_01_scrape.py` | `2.0` | Seconds to rest between requests |
| `NFL_BOX_SCORE_DELAY` | `0.5` | Seconds after each box score request |
| `ESPN_RATE_SLEEP` | `0.25` | Seconds per ESPN request, for each worker |
| `ESPN_RATE_RETRIES` | `3` | Tries per ESPN request |

### **What is fetched again**

- The daily run passes `--no-resume`. Without it, `nfl_raw_01_scrape.py` reuses the cached file of a week in
  progress and misses results that came in since.
- `--skip-existing` skips a whole season once its folder has files, even if some games are missing. Use it only for past
  seasons that you have checked are complete, never for the current one.
- Box scores and ESPN games that are already saved are skipped, except an ESPN game saved after kickoff but before it
  was final, which is fetched again. `--rescrape` on `nfl_raw_03_box_scores.py`
  fetches box scores again.

## **Repository layout**

<!-- BEGIN GENERATED: layout -->

```
nfl-raw/
├── docs/   # explainers, model reports and dataset docs
├── logs/   # per-run logs (gitignored where large)
├── nfl/
│   ├── box_scores/
│   ├── espn/
│   └── raw/
├── python/   # Python pipeline stages, numbered in build order
│   ├── nfl_espn_scrape/
│   ├── nfl_raw_scrape/
│   ├── nfl_espn_01_summary_scrape.py
│   ├── nfl_espn_02_crosswalk.py
│   ├── nfl_espn_03_alt_players.py
│   ├── nfl_raw_01_scrape.py
│   ├── nfl_raw_02_extract.py
│   └── nfl_raw_03_box_scores.py
├── scripts/   # bash drivers (the daily/weekly entry points)
│   ├── _venv.sh
│   ├── cron_alt_fill.sh
│   ├── daily_nfl_scraper.sh
│   └── espn_nfl_backfill.sh
├── tests/   # test suite
│   ├── __init__.py
│   ├── test_box_scores.py
│   ├── test_espn_fetcher.py
│   └── test_fetcher.py
└── tools/   # repo-local helper scripts
    └── hooks/
```

<!-- END GENERATED: layout -->

## **Reports & explainers**

- [docs/model-reporting.md](docs/model-reporting.md): how the models were reported while they were trained here. Training
  has since moved to `nfl-data`.
- [docs/raw-to-data-migration-playbook.md](docs/raw-to-data-migration-playbook.md): the plan that move followed.

<!-- BEGIN GENERATED: reports -->

| Report | What it is | Last updated |
|---|---|---|
| _none yet_ | — | — |

<!-- END GENERATED: reports -->

## **Automation & status**

`scrape_nfl_raw.yml` runs `scripts/daily_nfl_scraper.sh` every day from August to February at 11:45 UTC for the
current season, and by hand for any range. The releases below are some of those built from these files by `nfl-data`.

<!-- BEGIN GENERATED: status -->

| workflow | schedule | last run |
|---|---|---|
| [![orphan_scripts.yml](https://github.com/sportsdataverse/nfl-raw/actions/workflows/orphan_scripts.yml/badge.svg)](https://github.com/sportsdataverse/nfl-raw/actions/workflows/orphan_scripts.yml) | on push / PR / dispatch | 2026-12-11 |
| [![scrape_nfl_raw.yml](https://github.com/sportsdataverse/nfl-raw/actions/workflows/scrape_nfl_raw.yml/badge.svg)](https://github.com/sportsdataverse/nfl-raw/actions/workflows/scrape_nfl_raw.yml) | daily 11:45 UTC in Aug; daily 11:45 UTC in Sep-Dec; daily 11:45 UTC in Jan-Feb | 2026-12-24 |
| [![tests.yml](https://github.com/sportsdataverse/nfl-raw/actions/workflows/tests.yml/badge.svg)](https://github.com/sportsdataverse/nfl-raw/actions/workflows/tests.yml) | on push / PR / dispatch | 2026-12-22 |

| release tag | assets | size | last publish |
|---|---:|---:|---|
| [`nfl_model_pbp`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_model_pbp) | 173 | 2,619.5 MB | 2026-12-24 |
| [`nfl_ratings_weekly`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_ratings_weekly) | 32 | 1.3 MB | 2026-12-22 |
| [`espn_nfl_pbp`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_nfl_pbp) | 26 | 417.0 MB | 2026-12-24 |

<!-- END GENERATED: status -->

## **Consumers**

[`nfl-data`](https://github.com/sportsdataverse/nfl-data) reads this tree and publishes the releases.

Related repositories:

- [nfl-data (builds, models and publishes)](https://github.com/sportsdataverse/nfl-data)
- [nfl-ngs-raw (raw Next Gen Stats files)](https://github.com/sportsdataverse/nfl-ngs-raw)
- [sportsdataverse-data (holds the release files)](https://github.com/sportsdataverse/sportsdataverse-data)
- [sportsdataverse-py (Python package that loads them)](https://github.com/sportsdataverse/sportsdataverse-py)

## **Stage inventory**

Every numbered stage in `python/`:

- `python/nfl_raw_01_scrape.py`
- `python/nfl_raw_02_extract.py`
- `python/nfl_raw_03_box_scores.py`
- `python/nfl_espn_01_summary_scrape.py`
- `python/nfl_espn_02_crosswalk.py`
- `python/nfl_espn_03_alt_players.py`

## **Maintainer setup**

```sh
uv sync --dev
uv run pytest -q                 # offline
uv run ruff check python tests
(for f in scripts/*.sh; do bash -n "$f" || exit 1; done)
```

- `nfl_espn_03_alt_players.py` works from parsed provider files that are not in this repository, so it runs only
  on the maintainers' server.
- The capture code for api.nfl.com comes from `sportsdataverse-py`. Fix a change in the API there.

## **The SportsDataverse**

`nfl-raw` is part of the [SportsDataverse](https://sportsdataverse.org/), a set of
open-source packages for sports data. It holds the raw game files behind the `nfl_*` and `espn_nfl_*` releases.

| Package | Sport / Scope |
|---|---|
| [**cfbfastR**](https://cfbfastR.sportsdataverse.org/) | College football |
| [**hoopR**](https://hoopR.sportsdataverse.org/) | Men's basketball (NBA and NCAA) |
| [**wehoop**](https://wehoop.sportsdataverse.org/) | Women's basketball (WNBA and NCAA) |
| [**fastRhockey**](https://fastRhockey.sportsdataverse.org/) | Hockey (NHL and PWHL) |
| [**baseballr**](https://billpetti.github.io/baseballr/) | Baseball (MLB, MiLB, NCAA) |
| [**softballR**](https://github.com/sportsdataverse/softballR) | College softball |
| [**oddsapiR**](https://oddsapiR.sportsdataverse.org/) | Sports betting odds |
| [**recruitR**](https://recruitR.sportsdataverse.org/) | College football recruiting |
| [**usfootballR**](https://usfootballR.sportsdataverse.org/) | US soccer |
| [**cfbseedR**](https://cfbseedR.sportsdataverse.org/) · [**cfb4th**](https://cfb4th.sportsdataverse.org/) | CFB playoff simulation · fourth-down decisions |
| [**cfbplotR**](https://cfbplotR.sportsdataverse.org/) · [**sdvplotR**](https://sdvplotR.sportsdataverse.org/) · [**sportyR**](https://sportyR.sportsdataverse.org/) | Logos, colors, tables · playing surfaces |
| [**sportsdataverse-R**](https://r.sportsdataverse.org/) | Umbrella R metapackage |
| [**sportsdataverse-py**](https://py.sportsdataverse.org/) · [**sportsdataverse.js**](https://js.sportsdataverse.org/) | Python and Node.js |

See the full ecosystem at [sportsdataverse.org](https://sportsdataverse.org/).

## **Follow the [SportsDataverse](https://x.com/SportsDataverse) on X and star this repo**

[![X Follow](https://img.shields.io/twitter/follow/SportsDataverse?color=blue&label=%40SportsDataverse&logo=x&style=for-the-badge)](https://x.com/SportsDataverse)

[![GitHub stars](https://img.shields.io/github/stars/sportsdataverse/nfl-raw.svg?color=eee&logo=github&style=for-the-badge&label=Star%20nfl--raw&maxAge=2592000)](https://github.com/sportsdataverse/nfl-raw)

## **Our Authors**

- [Saiem Gilani](https://x.com/saiemgilani)
  <a href="https://x.com/saiemgilani" target="blank"><img src="https://img.shields.io/twitter/follow/saiemgilani?color=blue&label=%40saiemgilani&logo=x&style=for-the-badge" alt="@saiemgilani" /></a>
  <a href="https://github.com/saiemgilani" target="blank"><img src="https://img.shields.io/github/followers/saiemgilani?color=eee&logo=Github&style=for-the-badge" alt="@saiemgilani" /></a>

## **Citations**

To cite this data in publications, please use:

```bibtex
@misc{nfl_raw,
  author = {Gilani, Saiem},
  title = {nfl-raw: raw NFL game JSON for the SportsDataverse},
  url = {https://github.com/sportsdataverse/nfl-raw},
  year = {2026}
}
```

## **License**

The data in this repository and its releases is licensed under the [Creative Commons Attribution 4.0 International license (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/); see [LICENSE](LICENSE). You may share and adapt SportsDataverse's part of it for any purpose, including commercially, as long as you give credit. Suggested credit: "Data: SportsDataverse (sportsdataverse.org), CC BY 4.0."

The license covers SportsDataverse's rights in the data: how it was collected, cleaned, joined and modeled. It doesn't grant rights a source holds itself, such as league or team names and logos or a provider's own terms, and it doesn't cover betting lines or odds that appear in the data.

How this applies to private research, commercial use and upstream providers' terms: see [DATA-USE.md](https://github.com/sportsdataverse/sportsdataverse-data/blob/main/DATA-USE.md).

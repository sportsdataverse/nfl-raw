# nfl-raw

Committed per-game raw library of NFL Shield-API (`api.nfl.com`) game-detail
JSON, 1999–2026 (28 seasons, 7,598 games).

This repo is a **pure scraper**. Its sibling [`nfl-data`](https://github.com/sportsdataverse/nfl-data)
owns all reshaping, modeling and publishing — modeling was removed here in the
SP3 decommission.

```mermaid
  graph LR;
    A[api.nfl.com Shield]-->B[nfl-raw];
    B-->C[nfl-data];
    C-->D1[nfl_model_pbp];
    C-->D2[nfl_model_artifacts];
    C-->D3[nfl_4th_down_models];
    C-->D4[nfl_espn_qbr];
    C-->D5[nfl_ratings_weekly];
    C-->D6[nfl_rosters];
    C-->D7[nfl_players];
    C-->D8[nfl_player_stats];
    C-->D9[nfl_team_stats];
```

## nflverse workflow diagram

```mermaid
flowchart TB;
    subgraph A[nfl-raw];
        direction TB;
        A1[nfl_raw_01_scrape.py driver]-->A2[raw_fetcher.build_raw_library];
        A2-->A3[weekly cache season/TYPE/wkNN.json];
        A3-->A4[raw_fetcher.extract_library_to_games];
        A4-->A5[nfl/raw/season/nflverse_game_id.json];
        A6[nfl_raw_02_extract.py offline re-extract]-.->A4;
    end;

    subgraph B[nfl-data];
        direction TB;
        B1[nfl_data_ingest]-->B2[native_pbp];
        B2-->B3[model_training];
        B3-->B4[nfl_model_publish];
    end;

    subgraph C[sportsdataverse Releases];
        direction TB;
        C1[nfl_model_pbp];
        C2[nfl_model_artifacts];
        C3[nfl_4th_down_models];
        C4[nfl_espn_qbr];
        C5[nfl_ratings_weekly];
        C6[nfl_rosters];
        C7[nfl_players];
        C8[nfl_player_stats];
        C9[nfl_team_stats];
    end;

    A-->B;
    B-->C;
```

## Repository layout

<!-- BEGIN GENERATED: layout -->

```
nfl-raw/
├── data/   # committed datasets
│   └── raw/
├── dev/   # working notes, not part of the pipeline
├── docs/   # explainers, model reports and dataset docs
├── logs/   # per-run logs (gitignored where large)
├── models/   # model artifacts, cards and the registry
├── nfl/
│   └── raw/
├── nfl_raw_pipeline.egg-info/
├── python/   # Python pipeline stages, numbered in build order
│   ├── nfl_raw_scrape/
│   ├── nfl_raw_01_scrape.py
│   └── nfl_raw_02_extract.py
├── scripts/   # bash drivers (the daily/weekly entry points)
│   ├── _venv.sh
│   └── daily_nfl_scraper.sh
├── tests/   # test suite
│   ├── __init__.py
│   └── test_fetcher.py
└── tools/   # repo-local helper scripts
    └── hooks/
```

<!-- END GENERATED: layout -->

**Two stages, not one.** `build_raw_library` writes a weekly cache at
`{season}/{REG,POST}/wk{NN}.json`; `extract_library_to_games` then explodes that
into the committed per-game files. `nfl_raw_02_extract.py` re-runs only the second
stage, which is what you want after changing game-id or relocation logic.

**ESPN feed (`nfl/espn/`).** The Shield files above cannot feed ESPN-shaped
consumers (`sportsdataverse.nfl.NFLPlayProcess`, Game on Paper, the
`espn_nfl_*` processed-game releases), so `python/nfl_espn_01_summary_scrape.py`
captures ESPN's per-event game summary into `nfl/espn/raw/{season}/{event_id}.json.gz`
and the core play participants into `nfl/espn/plays/{season}/{event_id}.json.gz`
(2002 onward, regular season + postseason, one commit per season, resumable;
`bash scripts/espn_nfl_backfill.sh`). `python/nfl_espn_02_crosswalk.py` ties the two
libraries together in `nfl/espn/crosswalk/games.json` (ESPN event id <-> nflverse
`game_id` / Shield game uuid) and `teams.json` (ESPN team id <-> Shield team uuid /
nflverse code, with the seasons each pairing held). Read the gzipped payloads with
`python.nfl_espn_scrape.espn_fetcher.read_json`. The daily driver
(`scripts/daily_nfl_scraper.sh`, Aug-Feb) refreshes both feeds for the current
season, preseason through the Super Bowl; a captured ESPN game is skipped once its
summary is final and re-captured while it is in progress.

Filenames are **nflverse `game_id`s** — `{season}_{week:02d}_{away}_{home}`, e.g.
`1999_01_ARI_PHI.json` — produced by `raw_fetcher.nflverse_game_id()`. Two details
a consumer must not re-derive naively: postseason weeks continue past the regular
season (19-22 for 2021+, 18-21 for 1999-2020), and team abbreviations carry
season-aware relocation fixups (`LA` -> `STL` for the pre-2016 Rams). Resolve ids
from the schedule or that helper rather than formatting them by hand.

## How consumers should read this repo

**Fetch individual game JSON over HTTP. Do not clone or check this repo out on
CI.** The raw tree is ~3 GB of JSON today and grows every week; a runner that clones it is a
timeout waiting to happen.

```text
https://raw.githubusercontent.com/sportsdataverse/nfl-raw/main/nfl/raw/{season}/{nflverse_game_id}.json
```

Use a read-through cache keyed by filename so re-runs refetch nothing, validate
cached JSON before trusting it (a half-written entry from an interrupted run is
otherwise indistinguishable from a good one), and fail soft per game so one
missing file never aborts a season.
`cfbfastR-cfb-data`'s `cfb_data_ingest/fetch.py::fetch_final` is the reference
implementation of that shape.

## Setup

```sh
uv sync                # creates .venv, installs deps + dev group
uv run pytest          # tests/test_fetcher.py — monkeypatched, offline
```

Depends on [`sportsdataverse`](https://github.com/sportsdataverse/sportsdataverse-py)
(`sdv-py`, the `.nfl` submodule) for the authenticated Shield wrappers.

## Reports & explainers

<!-- BEGIN GENERATED: reports -->

| Report | What it is | Last updated |
|---|---|---|
| [NFL Track 6 — model reporting, figures & metrics](docs/model-reporting.md) | explainer | 2026-06-16 |
| [`-raw` → `-data` Migration Playbook (CFB reference → NFL target)](docs/raw-to-data-migration-playbook.md) | explainer | 2026-06-17 |

<!-- END GENERATED: reports -->

## Automation & status

The daily scrape runs on `scrape_nfl_raw.yml` (in-season cron); `nfl-data`
drives its own build cadence. This repo publishes **no releases of its own** (the raw library is the committed tree); the release tags below are
produced by `nfl-data` on `sportsdataverse-data`.

<!-- BEGIN GENERATED: status -->

| workflow | schedule | last run |
|---|---|---|
| [![scrape_nfl_raw.yml](https://github.com/sportsdataverse/nfl-raw/actions/workflows/scrape_nfl_raw.yml/badge.svg)](https://github.com/sportsdataverse/nfl-raw/actions/workflows/scrape_nfl_raw.yml) | daily 11:45 UTC in Aug; daily 11:45 UTC in Sep-Dec; daily 11:45 UTC in Jan-Feb | 2026-08-31 |
| [![tests.yml](https://github.com/sportsdataverse/nfl-raw/actions/workflows/tests.yml/badge.svg)](https://github.com/sportsdataverse/nfl-raw/actions/workflows/tests.yml) | on push / PR / dispatch | never run |

| release tag | assets | size | last publish |
|---|---:|---:|---|
| [`nfl_model_pbp`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_model_pbp) | 27 | 168.7 MB | 2026-06-30 |
| [`nfl_model_artifacts`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_model_artifacts) | 11 | 50.8 MB | 2026-06-24 |
| [`nfl_4th_down_models`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_4th_down_models) | 2 | 66.9 MB | 2026-06-24 |
| [`nfl_espn_qbr`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_espn_qbr) | 2 | 0.4 MB | 2026-06-23 |
| [`nfl_ratings_weekly`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_ratings_weekly) | 27 | 0.8 MB | 2026-08-07 |
| [`nfl_rosters`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_rosters) | 24 | 5.1 MB | 2026-07-12 |
| [`nfl_players`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_players) | 1 | 0.4 MB | 2026-06-18 |
| [`nfl_player_stats`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_player_stats) | 1 | 4.2 MB | 2026-06-23 |
| [`nfl_team_stats`](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nfl_team_stats) | 1 | 0.9 MB | 2026-06-23 |

<!-- END GENERATED: status -->

## Related repositories

- [nfl-data](https://github.com/sportsdataverse/nfl-data) — reshaping, modeling, publishing (source: this repo)
- [nflfastR](https://github.com/nflverse/nflfastR) — the R lineage this pipeline parallels
- [sportsdataverse-py](https://github.com/sportsdataverse/sportsdataverse-py) — the `nfl` submodule and Shield wrappers

Part of the [SportsDataverse](https://sportsdataverse.org/).

## Consumers

The packages that read what this repo produces:

- **Python:** [`sportsdataverse.nfl (native pbp reconstruction)`](https://github.com/sportsdataverse/sportsdataverse-py) — docs at <https://py.sportsdataverse.org>
- consumed by [nfl-data](https://github.com/sportsdataverse/nfl-data) over HTTP

## Stage inventory

Every numbered pipeline stage in `python/` (auto-listed; run subsets with the `scripts/*.sh` drivers by number or name):

- `python/nfl_raw_01_scrape.py`
- `python/nfl_raw_02_extract.py`

## License

The data in this repository and its releases is licensed under the [Creative Commons Attribution 4.0 International license (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/); see [LICENSE](LICENSE). You may share and adapt SportsDataverse's part of it for any purpose, including commercially, as long as you give credit. Suggested credit: "Data: SportsDataverse (sportsdataverse.org), CC BY 4.0."

The license covers SportsDataverse's rights in the data: how it was collected, cleaned, joined and modeled. It doesn't grant rights a source holds itself, such as league or team names and logos or a provider's own terms, and it doesn't cover betting lines or odds that appear in the data.

How this applies to private research, commercial use and upstream providers' terms: see [DATA-USE.md](https://github.com/sportsdataverse/sportsdataverse-data/blob/main/DATA-USE.md).

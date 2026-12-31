"""Paired rows from the captured 2022 ESPN summaries and Fox game rosters."""

import json
from pathlib import Path

import polars as pl
from sportsdataverse._crosswalk_alt import PLAYERS_SCHEMA

from python.nfl_espn_03_alt_players import resolve_namesakes


def test_jets_namesakes_do_not_depend_on_input_order():
    data = json.loads((Path(__file__).parent / "fixtures/jets_2022.json").read_text())
    espn = pl.DataFrame(data["espn"]).cast({"espn_team_id": pl.Int32})
    fox = pl.DataFrame(data["fox"])
    matches = {
        "teams": pl.DataFrame(data["teams"]).cast({"espn_team_id": pl.Int32}),
        "games": pl.DataFrame(data["games"]),
        "players": pl.DataFrame(schema=PLAYERS_SCHEMA),
    }
    for rows in [espn, espn.reverse()]:
        out = resolve_namesakes(rows, {"game_rosters": fox}, matches)
        assert dict(out.select("espn_athlete_id", "player_id").iter_rows()) == {
            "4240657": "22276",
            "4240456": "22338",
        }
        matches["players"] = out

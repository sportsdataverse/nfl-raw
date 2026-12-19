# NFL historical coverage

These are immutable supplemental inputs for nfl-data. The scheduled scraper
continues to write the usual summaries and slim participant lists. Never
replace a missing play feed with a list of drives or a final score.

## 2014 week 16, Philadelphia at Washington

The [site summary](https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event=400554366)
reports no play-by-play. All 22 individual ESPN drive links returned 404
on December 19, 2026. Keep both original files intact.

- `2014/400554366.json.gz` contains the complete [ESPN Core page](https://sports.core.api.espn.com/v2/sports/football/leagues/nfl/events/400554366/competitions/400554366/plays?limit=1000&page=1)
  captured that day. The gzip payload decompresses to the original response.
  The 189 ordered play IDs and sequence numbers match the slim file. All
  participant IDs, roles and order agree. Core also supplies a position for
  23 Zach Ertz appearances where the slim archive has no position.
- `2014/400554366.drives.json` records the source URLs, SHA-256 digests of the
  uncompressed response and [official gamebook](https://www.nflgsis.com/2014/Reg/16/56396/Gamebook.pdf),
  and facts from the ball possession and drive chart in game order. The drive
  number is the suffix of the Core drive ID. Team IDs 21 and 28 are PHI and
  Washington. The start is measured from Washington's goal line. Drive 11
  has no scrimmage spot. Its zero follows the ESPN convention for a kickoff
  fumbled before a snap. Gain plus signed penalty yards gives net movement
  toward the opposing goal. Duration is minutes and seconds.

Verify each source digest before reusing these inputs. Compare all nine
scoring plays against the archived summary and all 22 drives against the
gamebook. The two teams held possession for 32:04 and 27:56. The drive
chart includes a four-yard loss on Washington's aborted snap on drive 15.
Use the chart for field position and the official team box for net offense.
They measure different things. The downstream reader pins both captures.

## 2005 week 2, Giants at New Orleans

`2005_02_NYG_NO` maps to event 250919018. On December 19, 2026 the
[summary](https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event=250919018)
had no drives, [Core plays](https://sports.core.api.espn.com/v2/sports/football/leagues/nfl/events/250919018/competitions/250919018/plays?limit=1000&page=1)
was empty and every one of the [22 drive links](https://sports.core.api.espn.com/v2/sports/football/leagues/nfl/events/250919018/competitions/250919018/drives?limit=1000&page=1)
returned an empty play list. Preserve box scores and native NFL coverage.
Existing GSIS text repair needs ESPN play rows. Leave this game out of
ESPN play-derived outputs until a verified play-level source is available.

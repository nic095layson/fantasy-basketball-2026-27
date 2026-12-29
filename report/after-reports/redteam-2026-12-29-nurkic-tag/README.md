# Season sweep and title odds with Jusuf Nurkic's tag moved to injury risk (2026-12-29, for Monday 2027-01-04)

**Why it exists.** The simulator counted Jusuf Nurkic (ROOKS FTW, seat 2) as never playing, on an October tag that said
"recovery". The owner's pick of 2026-12-29 (D-NK-1) moves him to the injury-risk group with one row in `data/tag_overrides.csv`.
This is Monday's full set: the active-spot settings of deck pull request 148 and that one row. It replaces
`../redteam-2026-12-28-active-slots/` as the headline; that folder keeps the settings alone.

| Input | Value |
|---|---|
| rosters, schedule | the 2026-12-28 morning's, with week 9 counted; byte for byte `../redteam-2026-12-28-active-slots/` |
| season lines | that folder's file with one cell changed, Nurkic's note, written by `season_lines.py` from the override |
| engine | deck 8a69c60 (pull request 148), 0.89 / 0.78 / 0.64 |
| title odds | 10,000 seasons x 16 seeds (2026-2041), sampling error 0.1; 8 seeds where a row says so, sampling error 0.1 to 0.2 |
| sweep | 6,000 seasons x 2 seeds, sampling error 0.54; baseline within 3 SE of its 10,000-season reference on both seeds |

**From the live page to Monday's set** (`title_ab.json`; owner's team, title / reach the final):

| Step | Title | Final |
|---|---|---|
| Live settings, October tag | 20.9% | 36.3% |
| New settings, October tag | 16.8% | 31.0% |
| **New settings and the tag (Monday's set)** | **15.3%** | **29.0%** |
| (the tag alone, on the live settings) | 19.4% | 34.4% |

**The lead is thin.** Title share by team; the last three columns are one setting moved, 8 seeds each:

| Team | Monday's set | Minor knock 0.82 | Minor knock 0.48 | No shared shock |
|---|---|---|---|---|
| Owner | **15.3** | 18.4 | 12.6 | 15.3 |
| Cade n em | 14.7 | 14.1 | 15.0 | 14.8 |
| ROOKS FTW | 14.2 (5.4 before the tag) | 13.9 | 14.6 | 18.7 |
| Podz | 13.1 | 12.8 | 13.6 | 15.5 |
| Owner's rank | 1 | 1 | 4 | 3 |

**Is 5.4% to 14.2% believable for one player?** On the same seeds, ROOKS lose about as much when any other regular is counted as
never playing: Nikola Vucevic 14.5 to 5.4, Anthony Black 3.5, Cameron Boozer 3.2. The simulator gives an absent player's spot to
nobody, so the old tag had ROOKS one man short for every week it simulates (wrong since his return on 2026-11-27).

**What else moves the owner's title share** (`sweep.json`, points; one setting moved, the rest held):

| Constant | Size | Shifts |
|---|---|---|
| minor knock (not in the sweep; `title_ab.json`, same seeds) | FRAGILE | +3.1 at 0.82 / -2.8 at 0.48 |
| `weekly_availability` | SENSITIVE | +1.5 (risk at its 95% low 0.73) / -1.0 (risk at its 95% high 0.83) / -0.2 (healthy 0.87) / +0.5 (healthy 0.91) |
| `PCT_MIX_INFL` | ROBUST | +0.7 (binomial floor only) / -0.9 (1.30) |
| `TEAM_WEEK_SHOCK` | ROBUST for the owner | -0.3 (no shared shock) / -0.2 (the old 0.06) / +0.1 (0.13) |
| `GAMES_PER_WEEK`, `BENCH_WEIGHT` | ROBUST | +0.3 at most |

Headline: 15.3 +/- 0.1 (sampling), 12.6 to 18.4 over the bands above.

`TEAM_WEEK_SHOCK` read +1.6 / -0.6 without the tag, so the change was checked on 8 seeds of 10,000 (`shared_shock`): with no
shared shock the owner moves by +1.3 +/- 0.2 without the tag and -0.1 +/- 0.2 with it. It is real. Less chance in a week helps the
strongest teams, and with the tag that is ROOKS: +4.4.

A share is comparable with another only on the same settings (`RULES.md` rule 12): the page will drop by about five and a half
points on 2027-01-05 without anything happening to the owner's team.

Made by the main session, 2026-12-29, session model A:
`python3 scripts/redteam/sweep.py --season league_state.json pool_season.csv --real-schedule league_schedule.json --out sweep.json`
(run from the kit, the three files here) and `../redteam-2026-12-28-mild64/title_ab.py <checkout> 10000 <seed> [patch]`.

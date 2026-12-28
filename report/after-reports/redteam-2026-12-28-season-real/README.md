# Season sweep on the new settings, with week 9 counted (2026-12-28)

**Why it exists.** The Monday sweep (`redteam-2026-12-28-season/`, on season/daily) ran at 12:47Z on the old availability
settings. Deck #147 (b61863f) and kit #337 (871d246) merged the same day at 20:49Z and 20:51Z, so the brief and the page would
label its error ranges STALE until the sweep of 2027-01-04. The owner's rule for that case is "Flag it and re-sweep"
(2026-11-17).

**The folder name.** `sweep_record.latest` prefers `-season-real` when two records carry the same date. Both use the
real schedule.

| Input | Value |
|---|---|
| rosters, season lines | the Monday sweep's own files, byte for byte |
| schedule | rebuilt by `league_pairings.py`, so week 9 counts (9 weeks played; the Monday file has 8, see `OPEN.md` D-MT-1) |
| engine | deck f261e37, engine files last changed 8fac0ed (the same as main b61863f) |
| runs | 6,000 seasons x seeds 2026 and 2027, MC SE 0.54; baseline within 3 SE of its 10,000-season reference on both seeds |

**What moves the owner's title share** (`sweep.json`, points):

| Constant | Size | Shifts |
|---|---|---|
| `TEAM_WEEK_SHOCK` | FRAGILE | +3.2 (no shared shock) / +1.7 (the old 0.06) / -0.6 (0.13) |
| `weekly_availability` | SENSITIVE | 0.0 (healthy 0.80) / -0.1 (healthy 0.70) / -1.6 (risk 0.65) / +1.5 (risk 0.53) |
| `PCT_MIX_INFL` | SENSITIVE | +1.1 (binomial floor only) / -0.7 (1.30) |
| `GAMES_PER_WEEK`, `BENCH_WEIGHT` | ROBUST | under 1 |

**The settings change itself, like for like** (`title_ab_week9.json`, 10,000 seasons x 16 seeds, MC SE 0.1):

| Healthy / risk / minor knock | Title | Reach the final |
|---|---|---|
| 0.75 / 0.59 / 0.64 (live from 2026-12-28) | **20.9%** | **36.3%** |
| 0.80 / 0.65 / 0.79 (before) | 22.5% | 38.2% |
| 0.75 / 0.59 / 0.75 (the owner's 12-15 pick) | 23.3% | 39.1% |
| 0.75 / 0.59 / 0.53 (as far below 0.64 as 0.75 is above) | 18.4% | 33.4% |

TEAM_WEEK_SHOCK is FRAGILE: +3.2 (no shock) / +1.7 (the old 0.06) / -0.6 (0.13); headline 20.9 ± 0.1 (MC) within that
band. The minor-knock setting alone moves the title by +2.5 / -2.5, also a FRAGILE size, all of it through Kyrie Irving.
The daily brief uses seeds 2026 and 2027 only, which read 20.1% and 20.3% here.

Made by the main session, 2026-12-28, session model A:
`python3 scripts/redteam/sweep.py --season data/league_state.json data/season/pool_season.csv --real-schedule data/league_schedule.json --out <this folder>/sweep.json`

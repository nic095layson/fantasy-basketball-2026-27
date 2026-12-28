# How much of a pickup's promised gain came true (2026-12-22)

**About half.** The week card's best swap each day, at +0.10 or more, promised +0.49 categories a week and delivered +0.23: 0.47 of the promise. That is the basis for `PICKUP_DELIVERED = 0.5` in `scripts/week_matchup.py`, the owner's card of 2026-12-22 ("Fix it now (Recommended)").

| Way of choosing pickups | Promised a week | Delivered (95% range) | Share delivered | Share, any one week left out |
|---|---|---|---|---|
| The best swap each day at +0.10 or more (the printed line's rule) | +0.49 | +0.23 (+0.07 to +0.40) | 0.47 | 0.38 to 0.56 |
| The best swap each day at +0.05 or more | +0.54 | +0.26 (+0.08 to +0.44) | 0.49 | 0.38 to 0.56 |
| The best swap each day at +0.15 or more | +0.45 | +0.22 (+0.06 to +0.38) | 0.48 | 0.41 to 0.57 |
| One pickup, made Monday | +0.40 | +0.13 (+0.01 to +0.25) | 0.33 | 0.22 to 0.38 |
| Two pickups, planned Monday | +0.53 | +0.24 (+0.09 to +0.40) | 0.46 | 0.36 to 0.51 |
| Three pickups, planned Monday | +0.65 | +0.33 (+0.22 to +0.43) | 0.50 | 0.46 to 0.55 |
| Four pickups, planned Monday | +0.72 | +0.35 (+0.25 to +0.45) | 0.48 | 0.45 to 0.53 |
| Four pickups, plan remade each day | +0.72 | +0.39 (+0.28 to +0.51) | 0.55 | 0.50 to 0.60 |

**Method.** Every team, each week, with only what was known that morning (rosters, Yahoo's available list, statuses, that week's season lines). Each swap scored on the real box scores and real daily lineups, as categories won against each of the other 11 teams' real final totals. Promised = the week card's own formulas (season lines, games left, availability, the ten-slot daily lineup, the chance of each category) run for every team from Monday's projected totals; the printed card also moves with each day's results. Left out: week 1 (Yahoo's available list was first saved on its second day), week 7 (a two-week matchup) and week 9 (unfinished).

**Check on the printed figures.** On the swaps the card actually printed for the owner's team (47 mornings, weeks 3 to 8), the best swap promised +0.30 and delivered +0.18 (-0.31 to +0.89). That agrees in direction and is too noisy to settle the share alone.

**Limits.** Six weeks, so each range rests on six results. One pickup made on a Monday delivered a third of its promise, not half. The likely figure is display only: no ranking, forecast or graded record reads it.

**Files.** `record.json` holds every rule by week. The scripts are as run, with scratch paths: `build.py` and `build8.py` (week inputs), `plan7.py` (the replay), `plan_ci6.py` (the summary), `realized.py` (the owner's own card). Weeks 3 to 6 were run with the version before weeks 2 and 8 were added; week 4 run with both gives identical results. The records they read are on `season/daily`.

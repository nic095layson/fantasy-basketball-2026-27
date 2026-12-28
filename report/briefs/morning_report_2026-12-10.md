# Morning report — 2026-12-10

**MORNING: PASS — 2026-12-10: 24 steps; brief report/briefs/brief_2026-12-10.md; record report/briefs/morning_2026-12-10.json**

| Item | Result |
|---|---|
| T0 | 2026-12-10T12:40:53Z |
| Step-4 path | `--since` (listed by morning.py); Flaim complete |
| Repos | kit already attached; deck repo pulled, already up to date; branch reset to origin and merged origin/main, already up to date; no stash |
| Flaim | tools present; league 478.l.36464; 12 / 12 rosters, matchups, available list (100) and standings returned; no retries |
| Dated get_roster (team "11", as_of 2026-12-09) | returned data |
| FantasyBot | outlook only (1 / 1); roster calls not needed |
| Manager log | frozen (owner 2026-12-07); morning.py's built-in step HALTed, **expected (frozen)** |

## Step lines

- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-10.json; 5 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kris Murray (SNOWTIME WHITE WALKERS, BN), Charles Bassey (Podz save the league, C), Caleb Martin (Podz save the league, IL), Ousmane Dieng (MISSI ELLIOTT, SF), Matisse Thybulle (John's Cool Team, SG)
- WEEK MATCHUP: PASS — 2026-12-10: week 7 vs ROOKS FTW; to date from Yahoo (rebuild differs on 1 stat(s)); to date 10 day(s), 0 missing; projected 7-2-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-10.json
- Live matchup: week 7, games left 18 mine / 19 ROOKS FTW.
- BOX PULL: PASS — 2026-12-09: 0 games, 0 player lines, 0 in the pool, 0 unpooled; single-source (ESPN only); written data/actuals/2026-12-09.json
- TAG OUTCOMES: PASS — 2026-12-09: 34 flagged player(s) 33 no game, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-10: 343 players, 306 with games; ratio >= 1.10 for 11, <= 0.90 for 23; 37 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- TITLE WATCH: PASS — 2026-12-10: title 21.0% (was 19.6% on 2026-12-09), +1.4 against a band of ±0.8: MOVED.

## League moves (2026-12-09 → 2026-12-10)

Only IL slot moves; no adds or drops:

| Team | To IL | Off IL |
|---|---|---|
| SNOWTIME WHITE WALKERS | Luka Doncic | Lauri Markkanen |
| Booker T Floppers | Damian Lillard | Dejounte Murray |
| Scottie's Thotties | Paul Reed | Norman Powell |

The Lendeborg + Bridges + White for Mobley + Bane offer still does not appear on either roster.

## Brief

- **Lineup:** PG Irving, SG Gillespie, G Haliburton, SF Durant, PF **PJ Washington (Q, check before lock)**, F Collins, C Ware, Util Bridges, Util Lendeborg. No game today: White, Spencer, Queta, Jerome.
- **Title:** 21.0% ± 0.6 (2 runs × 10,000 seasons). Structural band (sweep of 2026-12-07): no FRAGILE constant; weekly_availability is SENSITIVE, −0.2 / +0.2 / −1.9 / +1.2. Playoffs 99.8%.
- **IL-return scenario:** if every team's IL players return on ESPN's dates, your title share is about 16.7% (vs 21.0%). Here ROOM_RULE_ON is FRAGILE (−6.2), so this is a scenario range, not a forecast.
- **Waiver pairs:**
  - Champagnie for Gillespie: +0.035 categories/week, title +0.7. That is inside the sampling error.
  - Caruso for Queta: +0.030 categories/week, title +1.2. Caruso is now a free agent.
  - The scan cannot rank the two. Both drops get a HOLD? flag: Gillespie has started his last 2 games, Queta his last 18.
- **Status line:** Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (ESPN return 2027-03-02), Cason Wallace (2027-03-02), Tobias Harris (2026-12-11; out since 2026-12-03 or earlier, not a short absence), Justin Champagnie (2027-02-25), Bradley Beal (2026-12-31), Dean Wade (2026-12-12; not a short absence), Luguentz Dort (2026-12-17; out since 2026-12-08, not a short absence).
- **Roster note:** Yahoo no longer tags McDaniels, but he still sits in an IL slot. The kit lists him as "no ESPN date". Kawhi's earliest return is 2026-12-22.
- **Season-line movers:** 309 lines moved by 0.25+ (53 box-score records; no games were played on 12-09).
- **Unpooled with games:** 167 league-wide. The 5 rostered ones have auto rows and are simulated.

## Deck

Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe (version 136). Read back: the built file (817,333 bytes) is inside the live page. 7 tabs (Today, Trade Analyzer, Free Agents, Board, Draft Check, Week, League), 0 page errors.

## Failed or open

- Nothing fatal failed.
- The manager-log HALT is expected (frozen).
- 12-09 had no NBA games, so the box pull is single-source with 0 games.

## Decision for David

1. **No waiver move; check Washington before lock (Recommended).** Both pairs are within sampling error of each other, one is inside the noise, and the pending trade would reshape the roster anyway.
2. **Add Caruso, drop Queta.** This is the larger title read (+1.2), and Caruso is now a free agent. It uses one of 4 weekly adds.
3. **Activate McDaniels from IL.** Yahoo has cleared his tag, but activating him needs an active-roster drop first. Hold this until the trade resolves.

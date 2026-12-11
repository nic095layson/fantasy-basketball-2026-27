# Morning report — 2026-12-09

**MORNING: PASS — 2026-12-09: 24 steps; brief report/briefs/brief_2026-12-09.md; record report/briefs/morning_2026-12-09.json**

| Item | Result |
|---|---|
| T0 | 2026-12-09T12:40:44Z |
| Step-4 path | `--since` (morning.py lists it); Flaim complete |
| Repos | kit already attached (origin nic095layson/fantasy-basketball-2026-27); deck repo pulled, already up to date |
| Branch | season/daily reset to origin, merged origin/main: already up to date; tree clean, no stash |
| Flaim | tools present; league 478.l.36464; 12 / 12 rosters; matchups, available list (100) and standings returned |
| Dated get_roster (team "11", as_of 2026-12-08) | **failed: `YAHOO_TIMEOUT: Request timed out`**; not a retryable code under the stored rule, so no retry |
| FantasyBot | tools present; outlook only (1 / 1 call); 13 roster calls not needed (Flaim complete) |

## Step lines

- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-09.json; 5 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kris Murray (SNOWTIME WHITE WALKERS, SG), Charles Bassey (Podz save the league, C), Caleb Martin (Podz save the league, IL), Ousmane Dieng (MISSI ELLIOTT, SF), Matisse Thybulle (John's Cool Team, SG)
- WEEK MATCHUP: PASS — 2026-12-09: week 7 vs ROOKS FTW; to date from Yahoo (rebuild differs on 1 stat(s)); to date 9 day(s), 0 missing; projected 6-3-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-09.json
- Live matchup (data/news/matchup_live_2026-12-09.json): week 7, games left 19 mine / 19 ROOKS FTW.
- TAG OUTCOMES: PASS — 2026-12-08: 32 flagged player(s) 27 no game, 1 played, 3 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-09: 343 players, 306 with games; ratio >= 1.10 for 11, <= 0.90 for 23; 37 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- LINEUP LOG: PASS — 2026-12-08: agreed; ledger 33 days, 3 pairs, start followed 1/3, night kit 0 / against 1. Note: the row for 2026-12-08 carries `lineup_record: false`, because the dated call timed out, so the owner's locked lineup for that day is not on record.
- TITLE WATCH: PASS — 2026-12-09: title 19.6% (was 18.5% on 2026-12-08), +1.1 against a band of ±0.8: MOVED. 4 kit merge(s): #316, #317, #318, #319. 1 team(s) changed rosters: SNOWTIME WHITE WALKERS: added Kris Murray, dropped Alex Caruso.
- Manager log: frozen (owner 2026-12-07). morning.py's built-in step HALTed, **expected (frozen)**: "MANAGER LOG: HALT — 0 of 12 locked lineups for 2026-12-08 in the pins; day not logged".

## League moves (2026-12-08 → 2026-12-09)

- SNOWTIME WHITE WALKERS: added Kris Murray, dropped Alex Caruso.
- The pending Lendeborg + Bridges + White for Mobley + Bane offer does not appear on either roster yet.

## Brief

- **Lineup:** none of your 13 actives has a game today (2026-12-09).
- **Title:** 19.6% ± 0.6 (2 runs × 10,000 seasons). Structural band (sweep of 2026-12-07): no FRAGILE constant; weekly_availability is SENSITIVE, −0.2 / +0.2 / −1.9 / +1.2. Playoffs 99.7%.
- **Top waiver pair:** add Julian Champagnie (SAS), drop Neemias Queta. +0.035 categories/week; title 21.1% (+1.4). The noise is ±0.8. Caruso for Queta reads +1.2 (on waivers until 2026-12-10), and the scan cannot rank the two.
- **Hold check:** Queta has started his last 18 games: HOLD?
- **Status line:** Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (ESPN return 2027-03-02), Cason Wallace (2027-03-02), Tobias Harris (2026-12-11; out since 2026-12-02 or earlier, so not a short absence), Justin Champagnie (2027-02-25), Bradley Beal (2026-12-31), Dean Wade (2026-12-10; out since 2026-12-02 or earlier), Luguentz Dort (2026-12-17).
- **Season-line movers:** 309 lines moved by 0.25+ (SEASON LINES step; 52 box-score records). The first listed are Jaylen Wells (FG% .434 → .459, TO 1.0 → 0.7) and Keldon Johnson (PTS 12.4 → 9.6).
- **Unpooled with games:** 167 league-wide. The 5 rostered ones now have auto rows and are simulated: Kris Murray (21 g), Charles Bassey (20), Caleb Martin (15), Ousmane Dieng (14), Matisse Thybulle (23).

## Deck

Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe (version 134). Read back: the built file (812,906 bytes) is inside the live page byte for byte. The page has 7 tabs: Today, Trade Analyzer, Free Agents, Board, Draft Check, Week, League (render 0 page errors).

## Failed or open

- The dated roster call (team 11, 2026-12-08) failed with YAHOO_TIMEOUT. The 12-08 start/sit row has no locked-lineup record.
- The manager-log HALT is expected (frozen).

## Decision for David

1. **No waiver move today (Recommended).** The +1.4 for Champagnie over Queta is only just above the ±0.8 noise. Queta has started 18 straight. If the trade goes through and Kawhi and McDaniels both return, Queta is the drop anyway.
2. **Add Champagnie, drop Queta now.** This takes the kit's top pair while it is free. It uses one of 4 weekly adds and gives up Queta's one game left this week.
3. **Wait for Caruso (waivers clear 2026-12-10), drop Queta.** +1.2 title, the same as Champagnie within the noise.

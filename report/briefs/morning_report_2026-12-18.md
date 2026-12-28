# Morning report — 2026-12-18

MORNING: PASS — 2026-12-18: 23 steps; brief report/briefs/brief_2026-12-18.md; record report/briefs/morning_2026-12-18.json

- T0 2026-12-18T12:41:02Z. Step 4 path: `--since` (morning.py lists it).
- Repos: kit already attached; deck repo pulled (`--ff-only`), not shallow. Branch reset to origin/season/daily, then origin/main merged in cleanly (brings #335 and #340). No stash.
- Flaim: tools present; league 478.l.36464 found. 12 of 12 roster calls returned data, called one at a time. Matchups, the 100-player available list, league info and standings all returned. The dated team-11 roster (as_of 2026-12-17) returned. No retries.
- FantasyBot: tools present. get_matchup_outlook returned (1 call). Roster calls not needed: Flaim was complete and scripts/flaim_live.py exists.
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-18.json; 3 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Charles Bassey (Podz save the league, C), Danny Wolf (MAXEYDRIVERBMYSHRINK4THEHR, PF), Matisse Thybulle (John's Cool Team, SG)
- MATCHUP LIVE: PASS — week 8, games left 17 mine / 20 John's Cool Team; wrote data/news/matchup_live_2026-12-18.json. This is the first live run since the #341 reader fix.
- WEEK MATCHUP: PASS — 2026-12-18: week 8 vs John's Cool Team; to date from Yahoo (rebuild differs on 11 stat(s)); to date 4 day(s), 0 missing; projected 4-5-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-18.json
- League moves (data/news/league_moves_2026-12-18.json):
  - Looking Cool Joker!: added T.J. McConnell, dropped Jaxson Hayes.
  - Scottie's Thotties: added Kelly Oubre Jr., dropped Ja'Kobe Walter; Scottie Barnes to IL; Paul Reed off IL.
- Transactions: 1 NBA trade naming 3 rostered players (DEN–LAC, 2026-12-17): Aaron Gordon (John's Cool Team, your opponent), Derrick Jones Jr. (Booker T Floppers), Rui Hachimura (Looking Cool Joker!).
- BOX PULL: PASS — 2026-12-17: 3 games, 76 player lines; two outlets, 76 matched, 0 disputed.
- TAG OUTCOMES: PASS — 2026-12-17: 34 flagged player(s) 25 no game, 1 played, 7 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-18: 341 players, 307 with games; ratio >= 1.10 for 10, <= 0.90 for 22; 36 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- STATUS GATE: PASS — status_2026-12-18.json: 41 flagged row(s), each tiered with a dated receipt
- Season lines: 312 lines moved by 0.25+ (full list in report/season/board_2026-12-18.md). Auto rows for 3 rostered unpooled players (Bassey 24g, Wolf 21g, Thybulle 26g). 173 unpooled players with games league-wide.
- Manager log: frozen (owner 2026-12-07).
- Deck: v152 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Built bytes found in the live page. 7 tabs (render check in SEASON DECK).
- WROTE: 43 path(s).
- Brief lineup: PG Cam Spencer, SG Derrick White, G Kevin Durant, SF Jaden McDaniels, PF John Collins, F Miles Bridges, C Neemias Queta, C Kel'el Ware, Util Yaxel Lendeborg. Collin Gillespie is Out but plays tonight; Yahoo as pulled has him in the G slot. No game today for Irving, Haliburton and Washington.
- Title: 25.7% ± 0.6 (was 25.3%; the +0.4 change is inside the ±0.9 band).
  - Structural bands, from the sweep of 2026-12-14: TEAM_WEEK_SHOCK is FRAGILE, +5.3 / +3.2 / −0.6. weekly_availability is FRAGILE, −0.3 / +0.2 / −2.3.
  - IL-return scenario: ≈23.0%.
- Top waiver pair (the only positive one of 520): add Alex Caruso (OKC), drop Neemias Queta. +0.007 cats/week; title 26.0% (+0.3), inside sampling error. Caruso is O today (Yahoo); ESPN's earliest return is 2026-12-20. The brief's hold check flags Queta "HOLD?" (21 straight starts).
- Waiver status line: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (Out, espn, ESPN's earliest return 2027-03-02), Cason Wallace (O, yahoo, ESPN's earliest return 2027-03-02), Justin Champagnie (Out, espn, ESPN's earliest return 2027-02-25), Bradley Beal (Out, espn, ESPN's earliest return 2026-12-31), Joan Beringer (O, yahoo, ESPN's earliest return 2026-12-25; out since 2026-12-17, so not a short absence).
- Trade offer (Lendeborg, Bridges, White for Mobley, Bane): still not on the rosters.
- Failures: none. Stash: none.

## Decisions for David

Waiver:
1. **Hold Queta; no add today (Recommended).** The only positive pair is inside sampling error, Caruso is Out today, and the brief flags Queta as a hold.
2. Add Caruso for Queta anyway. +0.3 points, inside noise, and he can't play before 12-20.

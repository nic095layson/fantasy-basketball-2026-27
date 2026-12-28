# Morning report — 2026-12-20 (Sunday)

**MORNING: PASS — 2026-12-20: 24 steps; brief report/briefs/brief_2026-12-20.md; record report/briefs/morning_2026-12-20.json**

- T0 2026-12-20T12:40:43Z. Step 4 ran `morning.py --since 2026-12-20T12:40:43Z` (`--help` lists `--since`).
- Repos: kit already attached (origin github.com/nic095layson/fantasy-basketball-2026-27); deck repo pulled, already full history. Branch reset to origin/season/daily, origin/main merged ("Already up to date"). No stash.
- Flaim: tools present; league ANTI MARTIN MARTIN CLUB is 478.l.36464. 12 of 12 roster calls returned data, one at a time, no retries. Matchups, free agents (100) and standings returned. Dated team-11 roster for 2026-12-19 returned. Flaim complete.
- FantasyBot: tools present; get_matchup_outlook returned data (1 call; roster calls not needed).
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-20.json; 2 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Charles Bassey (Podz save the league, C), Matisse Thybulle (John's Cool Team, BN)
- WEEK MATCHUP: PASS — 2026-12-20: week 8 vs John's Cool Team; to date from Yahoo (rebuild differs on 12 stat(s)); to date 6 day(s), 0 missing; projected 3-6-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-20.json
- League moves (data/news/league_moves_2026-12-20.json):
  - Cade n em: added Jake LaRavia, dropped Ajay Mitchell.
  - Looking Cool Joker!: added Santi Aldama, dropped Pelle Larsson.
  - MAXEYDRIVERBMYSHRINK4THEHR: added PJ Washington, dropped Danny Wolf.
  - SNOWTIME WHITE WALKERS: Luka Doncic to IL; Jrue Holiday off IL.
- MATCHUP LIVE: PASS — week 8, games left 7 mine / 8 John's Cool Team; wrote data/news/matchup_live_2026-12-20.json
- TAG OUTCOMES: PASS — 2026-12-19: 43 flagged player(s) 27 no game, 4 played, 10 sat, 2 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-20: 340 players, 306 with games; ratio >= 1.10 for 12, <= 0.90 for 21; 35 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- Sunday, next week forecasts: WEEKLY PREVIEW: PASS — week 9 (report/previews/week_09.md: vs Cade n em, P(win) 28.0% ± 0.6, structural band 18.9% to 29.9%).
- Manager log: frozen (owner 2026-12-07).
- Deck: v156 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Built bytes found in the live page; the builder reports 7 tabs, 0 page errors.
- WROTE: 53 path(s).
- Title: 21.0% ± 0.6 (was 19.4% on 12-19; +1.6 against a ±0.8 band, MOVED). TITLE WATCH names the 4 teams' roster moves above as the changes. Structural bands from the 12-14 sweep: TEAM_WEEK_SHOCK is FRAGILE: +5.3 / +3.2 / −0.6; weekly_availability is FRAGILE: −0.3 / +0.2 / −2.3 / +2.2. If IL players return on ESPN's dates ≈23.9% (scenario, not a forecast).
- Brief lineup (daily-fill rule): PG Cam Spencer, SG Derrick White, G Kevin Durant, SF Yaxel Lendeborg, PF John Collins, F Miles Bridges, C Neemias Queta (Q, check before lock), C Kel'el Ware. No game today: Kyrie Irving, Jaden McDaniels.
  - Yahoo's current lineup has Collin Gillespie (O) at SG and Tobias Harris (O) at Util. Of the healthy players who have a game today, every one is already starting, so there is no healthy bench player to swap in.
- Top waiver pair: add Alex Caruso (OKC), drop Tobias Harris: +0.030 cats/week; title 21.8% (+0.8) against a ±0.8 noise band. O today (yahoo), ESPN's earliest return 2026-12-22, check before claiming.
- Waiver scan status: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (Out, espn, ESPN's earliest return 2027-03-02), Cason Wallace (O, yahoo, ESPN's earliest return 2027-03-02), Ajay Mitchell (O, yahoo, ESPN's earliest return 2027-10-01), Justin Champagnie (Out, espn, ESPN's earliest return 2027-02-25), Bradley Beal (Out, espn, ESPN's earliest return 2026-12-31), Joan Beringer (O, yahoo, ESPN's earliest return 2026-12-25; out since 2026-12-17, so not a short absence).
- Season lines movers (data/season/season_lines_2026-12-20.json): 312 at threshold 0.25. Rostered players with games but no pool line: Charles Bassey and Matisse Thybulle (LEAGUE LIVE). The file lists 174 unpooled players with games league-wide.
- Failures: none.

## Decisions for David

1. Waiver, Alex Caruso for Tobias Harris (+0.8, at the edge of the ±0.8 noise band; Caruso is O until about 12-22):
   - (Recommended) Hold, then recheck Monday once Caruso's status clears.
   - Add Caruso for Harris now. Harris is Out today, so this costs nothing this week.
2. Title-drop trace (carried from 12-19). Today's +1.6 partly reverses yesterday's −6.3:
   - (Recommended) Ask MAIN for a short trace that splits the 12-19 −6.3 between the #334 method change and the roster moves.
   - Take it as is.

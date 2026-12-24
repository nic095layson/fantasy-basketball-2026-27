# Morning report — 2026-12-15

MORNING: PASS — 2026-12-15: 23 steps; brief report/briefs/brief_2026-12-15.md; record report/briefs/morning_2026-12-15.json

- T0 2026-12-15T12:40:57Z. Step 4 path: `--since` (morning.py lists it).
- Repos: kit already attached (origin github.com/nic095layson/fantasy-basketball-2026-27); deck repo pulled, already up to date. Branch reset to origin/season/daily and merged origin/main (new main commits, incl. PR #332 and scripts/redteam/avail_consistency.py), no conflict. No stash.
- Flaim: tools present; league 478.l.36464 found. 12 of 12 roster calls returned data, each called on its own, one at a time; matchups, the 100-player available list, league info and standings returned. Dated team-11 roster (as_of 2026-12-14) returned, called on its own. No retries. Not a Monday: no last-week matchups call.
- FantasyBot: tools present; get_matchup_outlook returned (1 call). Roster calls not needed (Flaim complete).
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-15.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Charles Bassey (Podz save the league, C), Ja'Kobi Gillespie (MAXEYDRIVERBMYSHRINK4THEHR, PG), Danny Wolf (MAXEYDRIVERBMYSHRINK4THEHR, PF), Matisse Thybulle (John's Cool Team, SG)
- WEEK MATCHUP: PASS — 2026-12-15: week 8 vs John's Cool Team; to date from Yahoo (rebuild differs on 2 stat(s)); to date 1 day(s), 0 missing; projected 8-1-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-15.json
- League moves (data/news/league_moves_2026-12-15.json):
  - SNOWTIME WHITE WALKERS: added Kingston Flemings, dropped Jamal Shead; to IL Luka Doncic, RJ Barrett; off IL Dylan Harper, Jrue Holiday.
  - Looking Cool Joker!: Payton Pritchard to IL; Jaren Jackson Jr. off IL.
  - ANONG NANGIANNIS?!: Terrence Shannon Jr off IL.
  - MAXEYDRIVERBMYSHRINK4THEHR: added Goga Bitadze, Ja'Kobi Gillespie; dropped Ousmane Dieng, Tobias Harris.
  - John's Cool Team: Jayson Tatum to IL; Jalen Green off IL.
- MATCHUP LIVE: PASS — week 8, games left 30 mine / 36 John's Cool Team; wrote data/news/matchup_live_2026-12-15.json
- TAG OUTCOMES: PASS — 2026-12-14: 38 flagged player(s) 8 no game, 8 played, 21 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-15: 342 players, 307 with games; ratio >= 1.10 for 10, <= 0.90 for 23; 37 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- Manager log: frozen (owner 2026-12-07).
- Deck: published v146 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; built bytes found in the live page; seven tabs present (Today, Trade Analyzer, Free Agents, Board, Draft Check, Week, League).
- WROTE: 45 path(s).
- Brief lineup: no game today for any of your 13 active players (the brief prints no lineup). Yahoo shows Queta at C today, with Ware and McDaniels on the bench; the dated 12-14 roster shows Queta benched, as David chose last night.
- Title: 27.1% ± 0.6 (was 22.6%, +4.5 against a ±0.8 band: MOVED). TEAM_WEEK_SHOCK is FRAGILE: +5.3 / +3.2 / −0.6; weekly_availability is FRAGILE: −2.3 / +2.2 (sweep of 2026-12-14). IL-return scenario ≈21.5%; ROOM_RULE_ON is FRAGILE: −8.0.
- Top waiver pair: add Alex Caruso (OKC), drop Neemias Queta: +0.052 cats/week; title 28.4% (+1.4), against a ±0.9 sampling band. Second: Tobias Harris for Queta, +0.000, title −0.6 [no title gain], on waivers until 2026-12-16.
- Waiver status line: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (Out, espn, ESPN's earliest return 2027-03-02), Cason Wallace (O, yahoo, ESPN's earliest return 2027-03-02), Justin Champagnie (Out, espn, ESPN's earliest return 2027-02-25), Bradley Beal (Out, espn, ESPN's earliest return 2026-12-31), Dean Wade (O, yahoo, ESPN's earliest return 2026-12-17; out since 2026-12-08 or earlier, so not a short absence).
- Season lines: 312 lines moved by 0.25+ (full list in report/season/board_2026-12-15.md); auto rows for 4 rostered unpooled players (Bassey 23g, Ja'Kobi Gillespie 6g, Wolf 20g, Thybulle 25g); 171 unpooled players with games league-wide.
- Failures: none. Stash: none.

## Decision for David

1. **Add Caruso, drop Queta (Recommended).** +1.4 title points, just outside the ±0.9 sampling band; the pick now holds with Queta active.
2. Wait a day: Tobias Harris clears waivers 12-16, but the scan shows no title gain for him.
3. Hold Queta; no add this week.

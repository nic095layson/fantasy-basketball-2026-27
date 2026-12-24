# Morning report — 2026-12-16

MORNING: PASS — 2026-12-16: 23 steps; brief report/briefs/brief_2026-12-16.md; record report/briefs/morning_2026-12-16.json

- T0 2026-12-16T12:40:56Z. Step 4 path: `--since` (morning.py lists it).
- Repos: kit attached; deck repo pulled, already not shallow (step 1c unshallow: nothing to do). Branch reset to origin/season/daily; merge of origin/main already up to date. No stash.
- ESPN showed the 2026-12-15 games final before any pull.
- Flaim: 12 of 12 roster calls returned data, each called on its own, one at a time; matchups, the 100-player available list, league info and standings returned. Dated team-11 roster (as_of 2026-12-15) returned, called on its own. No retries. Not a Monday: no last-week matchups call.
- FantasyBot: get_matchup_outlook returned (1 call). Roster calls not needed (Flaim complete).
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-16.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Charles Bassey (Podz save the league, C), Danny Wolf (MAXEYDRIVERBMYSHRINK4THEHR, PF), Ja'Kobi Gillespie (MAXEYDRIVERBMYSHRINK4THEHR, BN), Matisse Thybulle (John's Cool Team, SG)
- MATCHUP LIVE: PASS — week 8, games left 28 mine / 33 John's Cool Team; wrote data/news/matchup_live_2026-12-16.json
- WEEK MATCHUP: PASS — 2026-12-16: week 8 vs John's Cool Team; to date from Yahoo (rebuild differs on 2 stat(s)); to date 2 day(s), 0 missing; projected 8-1-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-16.json
- BOX PULL: PASS — 2026-12-15: 2 games, 51 player lines; two outlets: 50 matched, 1 player with 1 disputed cell (ESPN's value kept).
- TAG OUTCOMES: PASS — 2026-12-15: 39 flagged player(s) 33 no game, 1 played, 4 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- LINEUP LOG: PASS — 2026-12-15: agreed; ledger 40 days, 4 pairs, start followed 2/4, night kit 0 / against 2
- STATUS GATE: PASS — status_2026-12-16.json: 38 flagged row(s), each tiered with a dated receipt
- League moves (data/news/league_moves_2026-12-16.json):
  - SNOWTIME WHITE WALKERS: Jrue Holiday to IL; Luka Doncic off IL.
  - Looking Cool Joker!: Jaime Jaquez Jr. to IL; Payton Pritchard off IL.
  - ANONG NANGIANNIS?!: added Sam Merrill; Terrence Shannon Jr to IL.
  - Podz save the league: added Klay Thompson, dropped Reed Sheppard.
- MINUTES LINE: PASS — 2026-12-16: 342 players, 308 with games; ratio >= 1.10 for 10, <= 0.90 for 23; 37 unscaled (no preseason mpg).
- Season lines: 312 lines moved by 0.25+; auto rows for 4 rostered unpooled players (Bassey 23g, Wolf 20g, Ja'Kobi Gillespie 7g, Thybulle 25g); 171 unpooled players with games; 1 tag override.
- Manager log: frozen (owner 2026-12-07).
- Deck: published v148 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; built bytes found in the live page. Method line now reads "deck engine ecb60cb" (was "not readable" before the deck repo was unshallowed).
- WROTE: 43 path(s).
- Brief lineup: PG White (D, check before lock), SG Durant, G Spencer, SF Lendeborg, PF Bridges, F McDaniels, C Collins, C Ware, Util Haliburton (Q), Util Irving (Q); bench Washington (D), Queta. Collin Gillespie is O today.
- Title: 24.8% ± 0.6 (was 27.1%, −2.3 against a ±0.9 band: MOVED). TEAM_WEEK_SHOCK is FRAGILE: +5.3 / +3.2 / −0.6; weekly_availability is FRAGILE: −0.3 / +0.2 / −2.3 / +2.2 (sweep of 2026-12-14). IL-return scenario ≈24.7%; ROOM_RULE_ON is FRAGILE: +4.8.
- Top waiver pair: add Alex Caruso (OKC), drop Neemias Queta: +0.054 cats/week; title 26.4% (+1.6), outside the ±0.85 sampling band. Second: Tobias Harris for Queta, +0.018, title 25.1% (+0.4) [inside sampling error]. This scan uses last night's out/doubtful tags (Gillespie O, White and Washington D).
- Waiver status line: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (Out, espn, ESPN's earliest return 2027-03-02), Cason Wallace (O, yahoo, ESPN's earliest return 2027-03-02), Justin Champagnie (Out, espn, ESPN's earliest return 2027-02-25), Bradley Beal (Out, espn, ESPN's earliest return 2026-12-31), Dean Wade (O, yahoo, ESPN's earliest return 2026-12-17; out since 2026-12-09 or earlier, so not a short absence).
- Trade offer (Lendeborg, Bridges, White for Mobley, Bane): still not on the rosters.
- Failures: none. Stash: none.

## Decision for David

1. **Add Caruso, drop Queta (Recommended).** +1.6 title points, outside the sampling band; also the top pair on 2026-12-15.
2. Add Tobias Harris for Queta instead: +0.4, inside sampling error, so no real gain over holding.
3. Hold Queta; no add this week.

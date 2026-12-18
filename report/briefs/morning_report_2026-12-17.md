# Morning report — 2026-12-17

MORNING: PASS — 2026-12-17: 23 steps; brief report/briefs/brief_2026-12-17.md; record report/briefs/morning_2026-12-17.json

- T0 2026-12-17T12:40:54Z. Step 4 path: `--since` (morning.py lists it).
- Repos: kit already attached; deck repo pulled, already up to date and not shallow. Branch reset to origin/season/daily; merge of origin/main already up to date. No stash.
- Flaim: tools present; league 478.l.36464 found. 12 of 12 roster calls returned data, each called on its own, one at a time; matchups, the 100-player available list, league info and standings returned. Dated team-11 roster (as_of 2026-12-16) returned, called on its own. No retries. Not a Monday: no last-week matchups call.
- FantasyBot: tools present; get_matchup_outlook returned (1 call), but as a prose sentence, not the structured record the kit reads (the 2026-12-16 pin, data/source/fantasybot/outlook_2026-12-16.json, was structured). Roster calls not needed (Flaim complete).
- **MATCHUP LIVE: HALT — no get_matchup_outlook response in the transcript; no record written** (non-fatal; morning.py lists it as FAIL (non-fatal)). Cause, as far as checked: the outlook's response format changed, so the parser found no record. Nothing in the engine was changed. The deck notes "absent: matchup_live".
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-17.json; 3 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Charles Bassey (Podz save the league, C), Danny Wolf (MAXEYDRIVERBMYSHRINK4THEHR, PF), Matisse Thybulle (John's Cool Team, SG)
- WEEK MATCHUP: PASS — 2026-12-17: week 8 vs John's Cool Team; to date from Yahoo (rebuild differs on 11 stat(s)); to date 3 day(s), 0 missing; projected 5-4-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-17.json
- Games left: no matchup_live record today. The pinned Flaim pull's matchup shows gamesRemaining 19 for you, 24 for John's Cool Team (Yahoo's figure, not the kit's).
- League moves (data/news/league_moves_2026-12-17.json):
  - SNOWTIME WHITE WALKERS: dropped Kelly Oubre Jr.; RJ Barrett off IL.
  - Cade n em: Cade Cunningham to IL; Jalen Duren off IL.
  - MAXEYDRIVERBMYSHRINK4THEHR: added Keaton Wagler, dropped Ja'Kobi Gillespie.
  - John's Cool Team: Bones Hyland to IL; Jayson Tatum off IL.
- BOX PULL: PASS — 2026-12-16: 13 games, 339 player lines; two outlets: 337 matched, 2 players with 2 disputed cells (ESPN's value kept).
- TAG OUTCOMES: PASS — 2026-12-16: 38 flagged player(s) 5 no game, 10 played, 22 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-17: 341 players, 307 with games; ratio >= 1.10 for 10, <= 0.90 for 22; 36 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- STATUS GATE: PASS — status_2026-12-17.json: 34 flagged row(s), each tiered with a dated receipt
- Season lines: 312 lines moved by 0.25+ (full list in report/season/board_2026-12-17.md); auto rows for 3 rostered unpooled players (Bassey 24g, Wolf 21g, Thybulle 26g); 173 unpooled players with games league-wide.
- Manager log: frozen (owner 2026-12-07).
- Deck: published v150 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; built bytes found in the live page; 7 tabs (render check in SEASON DECK).
- WROTE: 41 path(s).
- Brief lineup: only two of your players have a game today: PG Kyrie Irving (Q, check before lock), SG Tyrese Haliburton (Q, check before lock). PJ Washington (O) also plays and is not in the brief's lineup. Yahoo as pulled has Washington in the PF slot.
- Title: 25.3% ± 0.6 (was 24.8%, +0.6 against a ±0.8 band: within). TEAM_WEEK_SHOCK is FRAGILE: +5.3 / +3.2 / −0.6; weekly_availability is FRAGILE: −0.3 / +0.2 / −2.3 / +2.2 (sweep of 2026-12-14). IL-return scenario ≈23.2%; ROOM_RULE_ON is FRAGILE: +5.5.
- Waiver pairs (both inside sampling error): add Kelly Oubre Jr. (IND), drop Queta: +0.020 cats/week, title 25.5% (+0.2), on waivers until 2026-12-18; add Alex Caruso (OKC), drop Queta: +0.006, title 25.8% (+0.4), Q today. Caruso was +1.6 yesterday; today neither pair clears the sampling band.
- Waiver status line: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (Out, espn, ESPN's earliest return 2027-03-02), Cason Wallace (O, yahoo, ESPN's earliest return 2027-03-02), Justin Champagnie (Out, espn, ESPN's earliest return 2027-02-25), Bradley Beal (Out, espn, ESPN's earliest return 2026-12-31), Joan Beringer (O, yahoo, ESPN's earliest return 2026-12-25).
- Trade offer (Lendeborg, Bridges, White for Mobley, Bane): still not on the rosters.
- Failures: matchup live (non-fatal, above). Stash: none.

## Decisions for David

Waiver:
1. **Hold Queta; no add today (Recommended).** Neither pair clears the sampling band, and the brief flags Queta as a HOLD (21 straight starts).
2. Add Caruso for Queta anyway. +0.4 points, inside sampling error, and he is questionable today.
3. Wait for Oubre to clear waivers on 12-18 and recheck tomorrow's scan.

Matchup-live parser (the kit reads FantasyBot's outlook as structured data; today it came back as prose):
1. **Leave it and watch tomorrow's run (Recommended).** It is non-fatal, and the Yahoo pull still gives the week view.
2. Ask for a fix to scripts/matchup_live.py so it handles the new format. That is an engine change and needs your go.

## Correction (added 2026-12-17, owner request)

The FantasyBot line above is wrong on one point. The outlook did return its structured record, but as an object at `mcpMeta.structuredContent`; only the text shown was prose. `matchup_live.py` read only JSON text, so it missed a record that was there (Runner after-report 2026-12-17, PR #340, finding F6). The reader was fixed on main in PR #341 (commit 9189765, merged 2026-12-17T18:02Z), and season/daily carries it from the 2026-12-17 afternoon merge. The 12-17 matchup_live record was not re-run and stays absent.

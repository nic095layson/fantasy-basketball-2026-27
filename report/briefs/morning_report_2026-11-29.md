# Morning run 2026-11-29

**MORNING: PASS — 2026-11-29: 25 steps; brief report/briefs/brief_2026-11-29.md; record report/briefs/morning_2026-11-29.json**

- **Schedule:** T0 2026-11-29T12:41:55Z. Path: `morning.py --since <T0>` (`--help` lists `--since`). Sunday: next-week forecasts ran; no sweep, no scoreboard intake.
- **Repos:** kit already attached (origin github.com/nic095layson/fantasy-basketball-2026-27); deck repo pulled. season/daily at e538e4f, merge of origin/main "Already up to date". Tree clean, no stash.
- **Flaim:** tools present; league 478.l.36464.
  - Returned: 12 of 12 rosters (one call at a time), matchups for week 6, 100 available players, standings, 12 of 12 dated lineups for 2026-11-28, transactions (99 rows).
  - Flaim again could not interpret 1 Yahoo entry. No errors, no retries.
- **FantasyBot:** tools present; outlook only (1 call; Flaim was complete).

## Step lines

- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-11-29.json; 5 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Christian Anderson Jr. (Thompson Telepathy, UTIL), Charles Bassey (Podz save the league, C), Caleb Martin (Podz save the league, IL), Kenrich Williams (ROOKS FTW, BN), Matisse Thybulle (John's Cool Team, SG)
- MATCHUP LIVE: PASS — week 6, games left 9 mine / 5 Booker T Floppers
- BOX PULL: PASS — 2026-11-28: 5 games, 125 player lines, 87 in the pool, 38 unpooled; two outlets: 120 matched, 5 cells differ, 0 ESPN-only, 0 bref-only
- MANAGER LOG (in morning.py and run again after it): PASS — 2026-11-28: 12 lineups, 0 start(s) lost league-wide; outside IL, team played but no box line: Anthony Black, Anthony Davis, Chet Holmgren, Jaime Jaquez Jr., Jaylen Brown, Joel Embiid, Josh Giddey, Norman Powell, Tyler Herro; 231 moves on record (the in-run line added 2; the rerun found 0 new); Flaim could not read 1 row
- TAG OUTCOMES: PASS — 2026-11-28: 34 flagged player(s) 20 no game, 2 played, 11 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-11-29: 343 players, 303 with games; ratio >= 1.10 for 6, <= 0.90 for 24; 38 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- SEASON LINES: PASS — 306 lines moved by 0.25+; 5 auto rows (Christian Anderson Jr. 17g, Charles Bassey 17g, Caleb Martin 15g, Kenrich Williams 20g, Matisse Thybulle 19g); 162 unpooled players with games; 1 tag override
- STATUS GATE: PASS — status_2026-11-29.json: 43 flagged rows
- NEXT WEEK FORECASTS: WEEKLY PREVIEW: PASS — week 7
- DECISION LOG: PASS — R-2026-11-29-01 add_drop Julian Champagnie for PJ Washington; moves: nothing new
- TITLE WATCH: PASS — title 19.7% (was 19.0%), +0.7 against a band of ±0.8: within the band
- WEEK MATCHUP: PASS — week 6 vs Booker T Floppers; to date from Yahoo (rebuild differs on 1 stat(s)); 6 days, 0 missing; projected 7-2-0
- DECISION CARD: PASS — 3 pairs; order changes between the worlds; top pair holds in 4 of 4
- LEAGUE TABLE: PASS — power #1 ROOKS FTW (0.566), you #3 (0.551); Yahoo W-L-T matches the kit's finished weeks for 12 teams
- SEASON DECK: PASS — report/season/deck_2026-11-29.html (7 panes, 317 board rows, 43 status rows; render: 7 tabs, 0 page errors)

## League moves (league_moves_2026-11-29.json, since the 11-28 morning state)

- **Podz save the league** — added Caleb Martin, dropped Klay Thompson.
- **Thompson Telepathy** — added Christian Anderson Jr. (no drop).

## Brief

- **Week 6 (Yahoo, final day):** you lead Booker T Floppers 5-4 after 6 days (yesterday 7-1-1); games left 9 / 5. Standings 27-18-0, 3rd.
- **Lineup today (daily-fill rule):** PG Jerome, SG Gillespie, G Spencer, SF McDaniels, PF Collins, F Bridges, C Queta, Util Lendeborg, Util White. No game: Washington, Durant, Ware, Irving (O).
- **Waiver scan:** 5 of 520 pairs positive; top 3 checked in the simulator (±0.8 sampling error):
  - Add **Julian Champagnie** (SAS), drop PJ Washington: +0.047 cats/week; title 20.9% (+1.2). Champagnie is now a free agent (Yahoo; yesterday he was on waivers).
  - Add Kevin Porter Jr., drop Washington: +0.012; title 19.8% (+0.1), inside sampling error. He is Q today.
  - Add Ryan Rollins, drop Washington: +0.003; title 19.8% (+0.1), inside sampling error.
  - Decision card: Champagnie holds in 4 of 4 availability variants (+0.7 to +1.2). In the IL-return world the gain is +0.2, inside the noise.
- **Waiver scan status:** "Status from Yahoo and ESPN. Set aside as Out: Jalen Williams, Cason Wallace, Tobias Harris, Maxime Raynaud, Justin Champagnie" (receipts in the brief).
- **Title:** 19.7% ± 0.6 (2 runs × 10,000 seasons). Playoffs 99.5%.
  - Structural band (sweep of 2026-11-23, 6 days old): no FRAGILE constant in the headline; weekly_availability SENSITIVE −1.1 / +0.5 (healthy), −1.5 / +1.2 (risk).
  - If IL players return on ESPN's dates: ≈23.7% (scenario, not a forecast; ± 0.55). **ROOM_RULE_ON is FRAGILE in that scenario: +4.7 with the rule off.**
- **Season-line movers:** 306 (data/season/season_lines_2026-11-29.json). **Unpooled with games:** 162.

## Deck

- Read before publishing: the live page was Version 114 (1795907724-1701), this session's 11-28 afternoon publish.
- Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe as Version 115 (1795956484-0a60).
- The 777,621 built bytes are contained in the 778,167-byte live page. It renders 7 tabs (Today, Trade Analyzer, Free Agents, Board, Draft Check, Week, League) with 0 page errors.
- **WROTE:** 56 path(s) (morning.py).

## Decision for David

Champagnie can now be added straight away; there is no waiver wait. His team (SAS) plays today vs BOS, and a same-day add counts if made before tip. Week 6 ends today with 1 of 4 adds used; week 7 starts with fresh adds Monday. FAAB is not needed for a free agent.
1. **Add Champagnie, drop PJ Washington (Recommended)** — +1.2 title points, clear of the ±0.8 noise. It holds in 4 of 4 availability variants. Washington has no game left this week.
2. **Hold** — the gain is about 0 (+0.2) if the injured players return on ESPN's dates, and that scenario rests on a FRAGILE room rule.

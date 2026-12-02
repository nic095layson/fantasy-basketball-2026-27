# Morning run 2026-12-02

**MORNING: PASS — 2026-12-02: 24 steps; brief report/briefs/brief_2026-12-02.md; record report/briefs/morning_2026-12-02.json**

- **Schedule:** T0 2026-12-02T12:41:45Z. Path: `morning.py --since <T0>`. Wednesday: no sweep, no scoreboard intake.
- **Repos:** the kit was already attached and the deck repo was pulled. season/daily was at a5ee626; the merge of origin/main said "Already up to date". Tree clean, no stash.
- **Session note:** the session context was compacted after the repo step and before the Flaim reads. The governors were reloaded before the scripted run and before this report. No owner objections were open.
- **Flaim:** tools present; league 478.l.36464. Everything returned with no errors and no retries:
  - 12 of 12 rosters, one call at a time;
  - matchups for week 7;
  - 100 available players;
  - standings;
  - 12 of 12 dated lineups for 2026-12-01;
  - transactions (99 rows; Flaim could not read 1 Yahoo entry).
- **FantasyBot:** tools present; outlook only (1 call, because Flaim was complete).

## Step lines

- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-02.json; 5 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kris Murray (SNOWTIME WHITE WALKERS, UTIL), Charles Bassey (Podz save the league, C), Caleb Martin (Podz save the league, IL), Ousmane Dieng (MISSI ELLIOTT, SF), Matisse Thybulle (John's Cool Team, IL)
- MATCHUP LIVE: PASS — week 7, games left 38 mine / 39 ROOKS FTW
- BOX PULL: PASS — 2026-12-01: 8 games, 199 player lines, 149 in the pool, 50 unpooled; **single-source (ESPN only)**. The Basketball-Reference index for 12-01 returned 0 games at 12:44Z, so today's box scores had no second-outlet cross-check.
- MANAGER LOG: PASS — 2026-12-01: 12 lineups, 0 starts lost league-wide; 11 new moves, 244 on record. The stored-prompt rerun after it found 0 new. Flaim could not read 1 row.
- TAG OUTCOMES: PASS — 2026-12-01: 41 flagged players: 17 no game, 6 played, 16 sat, 2 unresolved
- LINEUP LOG: PASS — 2026-12-01: agreed
- SEASON LINES: PASS — 307 lines moved by 0.25+; 5 auto rows; 162 unpooled players with games; 1 tag override
- MINUTES LINE / THREES LINE / SEASON BOARD: PASS
- STATUS GATE: PASS — status_2026-12-02.json: 34 flagged rows, each tiered with a dated receipt
- TRANSACTIONS: PASS — 1 feed item (Utah signed Cam Thomas, waived Tony Bradley; neither is rostered)
- LEAGUE PAIRINGS / IL RETURN: PASS
- DECISION LOG: PASS R-2026-12-02-01 add_drop Julian Champagnie for PJ Washington; moves: nothing new
- TITLE WATCH: PASS — title 17.3% (was 17.6% on 2026-12-01), −0.3 against a band of ±0.7: within the band
- WEEK MATCHUP: PASS — week 7 vs ROOKS FTW; to date from Yahoo, 2 days; projected 7-2-0. **The box-score rebuild differs from Yahoo on 11 stats** (10 of them on the ROOKS FTW side, e.g. points 101 on Yahoo vs 118 rebuilt). The card uses Yahoo's numbers. The cause was not checked.
- DECISION CARD: PASS — 3 pairs; same order in both worlds; top pair holds in 4 of 4
- LEAGUE TABLE: PASS — power #1 SNOWTIME WHITE WALKERS (0.587), you #3 (0.547); Yahoo W-L-T matches the kit's finished weeks for 12 teams
- FORM BOARD: PASS
- SEASON DECK: PASS — report/season/deck_2026-12-02.html (7 panes, 317 board rows, 34 status rows; render: 7 tabs, 0 page errors)

## League moves (brief, rosters 12-01 to 12-02)

- **Scottie's Thotties** — added Paul Reed ($26 FAAB), dropped Nic Claxton.
- **Cade n em** — added Klay Thompson, dropped Sidy Cissoko.
- **Looking Cool Joker!** — added Jaylen Wells, dropped Naji Marshall; Chet Holmgren to IL.
- **SNOWTIME WHITE WALKERS** — added Kris Murray, dropped Alex Caruso (on waivers until 12-03).
- **MISSI ELLIOTT** — added Ousmane Dieng, dropped De'Anthony Melton; Yves Missi to IL, Duncan Robinson off IL.
- **ANONG NANGIANNIS?!** — added Scoot Henderson.
- **Podz save the league** — Stephon Castle to IL, Aday Mara off IL.
- **John's Cool Team** — Matisse Thybulle to IL, Aaron Gordon off IL.
- **David's roster:** unchanged.
  - **Tyrese Haliburton is listed O on Yahoo again** (yesterday afternoon he had no flag). He is still in an IL slot, and the status file tiers him out (receipt: pull_2026-12-02.json).
  - ESPN's earliest return for him is 2026-12-02 (today).

## Brief

- **Week 7 vs ROOKS FTW (11-30 to 12-13):** Yahoo has you up 6-3 after 2 days. The kit projects 7-2-0 (expected 5.6 categories; 82% to win 5+). Games left: 38 mine, 39 ROOKS FTW. The NBA Cup flag from 11-30 still stands: undated knockout games are not counted.
- **Lineup today (daily-fill rule):** PG Gillespie, SG Spencer, G White, SF McDaniels, PF Collins, F Bridges, C Queta, C Ware, Util Jerome, Util Irving.
  - Bench (has a game, no open slot): Washington.
  - No game: Durant, Lendeborg.
- **Waiver scan:** 9 of 520 pairs positive. The top 3 were checked in the simulator (±0.7 sampling error):
  - Add **Julian Champagnie** (SAS), drop PJ Washington: +0.065 cats/week; title 18.7% (+1.4). He is Q on Yahoo today.
  - Add Alex Caruso (OKC), drop Washington: +0.052; title 18.3% (+1.0). He is on waivers until 2026-12-03.
  - Add Kevin Porter Jr. (MIL), drop Washington: +0.024; title 17.5% (+0.1), inside sampling error.
  - Decision card: Champagnie holds in 4 of 4 variants. This week: +0.45 expected categories; the chance of winning 5+ categories goes from 82% to 92%.
- **Title:** 17.3% ± 0.5 (2 runs × 10,000 seasons). Playoffs 99.8%.
  - Structural band (sweep of 2026-11-30, 2 days old): no FRAGILE constant in the headline. TEAM_WEEK_SHOCK is SENSITIVE: +1.7 / +0.5 / −0.3.
  - If IL players return on ESPN's dates: ≈19.8% (a scenario, not a forecast; ± 0.52). **ROOM_RULE_ON is FRAGILE there: +3.9 with the rule off.**
- **Adds this week:** 0 of 4 used.

## Deck

- Read before publishing: the live page was Version 120 (1796166933-3784), this session's 12-01 afternoon publish.
- Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe as Version 121 (1796215679-7de3).
- The 808,533 built bytes are contained in the 809,079-byte live page, which renders 7 tabs with 0 page errors.
- **WROTE:** 46 paths (morning.py).

## Decision for David

Yahoo lists Haliburton as O again, so yesterday's activation question is on hold until Yahoo clears him. The waiver picture is stronger than yesterday: Champagnie for Washington is +1.4 title points against ±0.7, and it holds in 4 of 4 variants. Both moves still use Washington's spot.

1. **Add Champagnie, drop Washington now (Recommended).** This is the largest gain on today's run, and it uses 1 of 4 fresh adds. Champagnie is Q today, so check his status before the add. When Haliburton clears, another player would need to make room (Gillespie, Queta or Collins by board value).
2. **Hold Washington for the Haliburton drop.** Keep the spot until Yahoo clears Haliburton, then drop Washington, as yesterday's recommendation said.
3. **Wait for the afternoon check.** See this evening's injury news on both Haliburton and Champagnie before you use an add.

Also open: the week-matchup rebuild disagrees with Yahoo on 11 stats, and the box scores were single-source today. Neither changed a step result.

# Morning run 2026-11-30

**MORNING: PASS — 2026-11-30: 28 steps; brief report/briefs/brief_2026-11-30.md; record report/briefs/morning_2026-11-30.json**

- **Schedule:** T0 2026-11-30T12:42:27Z. Path: `morning.py --since <T0>`. Monday: season sweep ran; scoreboard intake for week 6 ran.
- **Repos:** the kit was already attached; the deck repo was pulled. season/daily was at 3e84b70; the merge of origin/main said "Already up to date". Tree clean, no stash.
- **Session note:** the session context was compacted during the Flaim reads. The governors were reloaded before the scripted run and the report. No owner objections were open.
- **Flaim:** tools present; league 478.l.36464.
  - Returned: 12 of 12 rosters (one call at a time), matchups for week 7 and week 6 (finals), 100 available players, standings, 12 of 12 dated lineups for 2026-11-29, and transactions (99 rows).
  - Flaim again could not read 1 Yahoo entry. No errors, no retries.
- **FantasyBot:** tools present; outlook only (1 call, because Flaim was complete).

## Step lines

- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-11-30.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Christian Anderson Jr. (Thompson Telepathy, UTIL), Charles Bassey (Podz save the league, C), Caleb Martin (Podz save the league, IL), Matisse Thybulle (John's Cool Team, SG)
- MATCHUP LIVE: PASS — week 7, games left 51 mine / 47 ROOKS FTW
- BOX PULL: PASS — 2026-11-29: 10 games, 256 player lines, 180 in the pool, 76 unpooled; two outlets: 256 matched, 0 cells differ, 0 ESPN-only, 0 bref-only
- MANAGER LOG: PASS — 2026-11-29: 12 lineups, 0 start(s) lost league-wide; outside IL, team played but no box line (inactive or unmatched name): Cade Cunningham, Damian Lillard, Evan Mobley, Josh Hart, LaMelo Ball, Zach Edey, Zion Williamson; 233 moves on record. The in-run line added 2 moves; the rerun after it found 0 new. Flaim could not read 1 row.
- TAG OUTCOMES: PASS — 2026-11-29: 43 flagged player(s) 15 no game, 7 played, 19 sat, 2 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-11-30: 342 players, 302 with games; ratio >= 1.10 for 7, <= 0.90 for 25; 37 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- SEASON SWEEP: SWEEP: 6,000 seasons x seeds [2026, 2027] on deck 4fcd92b; MC SE 0.54; baseline within 3 SE of the 10k reference: {'2026': True, '2027': True}
- SEASON LINES: PASS — 306 lines moved by 0.25+; 4 auto rows (Christian Anderson Jr. 17g, Charles Bassey 18g, Caleb Martin 15g, Matisse Thybulle 20g); 163 unpooled players with games; 1 tag override
- STATUS GATE: PASS — status_2026-11-30.json: 34 flagged rows
- DECISION LOG: PASS R-2026-11-30-01 add_drop Julian Champagnie for PJ Washington; moves: nothing new
- TITLE WATCH: PASS — title 17.1% (was 19.7% on 2026-11-29), -2.7 against a band of ±0.8: **MOVED**
- WEEK MATCHUP: PASS — week 7 vs ROOKS FTW; to date from Yahoo (rebuild agrees); to date 0 day(s), 0 missing; projected 3-6-0
- DECISION CARD: PASS — 3 pair(s); order changes between the worlds; top pair holds in 3 of 4
- LEAGUE TABLE: PASS — week 7; weeks 1-6 finished; power #1 SNOWTIME WHITE WALKERS (0.598), you #5 (0.537); Yahoo W-L-T matches the kit's finished weeks for 12 teams
- SEASON DECK: PASS — report/season/deck_2026-11-30.html (7 panes, 317 board rows, 34 status rows; render: 7 tabs, 0 page errors)
- SCOREBOARD INTAKE: PASS — week 6: 6 matchups, 12 team lines; you 6-3-0 vs Booker T Floppers (won FG%, PTS, REB, AST, ST, BLK); team_weeks.csv updated; … accuracy week 6: 238 players, points 12.87 projected / 12.01 actual; 6 league matchup(s) scored (Brier 0.297); fit through week 6, weeks [1, 2, 3, 4, 5, 6], 72 team-weeks; shock 0.1232 ± 0.0111, level-relative 0.1119 (live 0.11); level (actual/model) 1.101; in-week factor F 2.09 (df 11, 60); availability 0.00: 0.09 ± 0.02 (n 159), 0.65: 0.56 ± 0.02 (n 658), 0.79: 0.85 ± 0.06 (n 39), 0.80: 0.76 ± 0.01 (n 5544); board comparison mild 1.11 ± 0.08 vs deck 0.85 / sim 0.9875 / kit 0.8249, risk 0.73 ± 0.03 vs deck 0.78 / sim 0.8125 / kit 0.9036; proposal; proposes only

## League moves (league_moves_2026-11-30.json, since the 11-29 morning state)

- **ANONG NANGIANNIS?!** — dropped Reed Sheppard (on waivers until 2026-12-01); OG Anunoby came off IL.
- **ROOKS FTW** (this week's opponent) — added Ryan Rollins, dropped Kenrich Williams.

## Brief

- **Week 6 final (Yahoo):** you beat Booker T Floppers 6-3-0. Standings 33-21-0, 2nd.
- **Week 7 is a 14-day matchup (11-30 to 12-13) vs ROOKS FTW**, the kit projects 3-6-0. Yahoo games remaining: 54 for you, 35 for ROOKS FTW.
  - **Flag (not fixed):** the kit's week card and season schedule count only dated games, 36 per side. No game is dated 12-04 to 12-11, the NBA Cup knockout window. `build_schedule.py` records 2 undated games per team in that window, but no script in `scripts/` reads them (grep for "knockout": no hits). So this week's projection leaves out about 2 games per player on both sides.
- **Lineup today (daily-fill rule):** PG White, SG Irving, G Durant, PF Washington, F Collins, C Queta, C Ware. No game today: Jerome, Gillespie, Bridges, Spencer, McDaniels, Lendeborg. Irving has no injury flag today.
- **Waiver scan:** 5 of 520 pairs positive; the top 3 were checked in the simulator (±0.7 sampling error):
  - Add **Julian Champagnie** (SAS, free agent), drop PJ Washington: +0.034 cats/week; title 17.3% (+0.2), inside sampling error.
  - Add Kevin Porter Jr., drop Washington: title −0.5, no gain. He is O today; ESPN's earliest return is 2026-12-02.
  - Add Isaiah Joe, drop Washington: title −0.8, no gain.
  - Decision card: Champagnie holds in 3 of 4 availability variants (−0.17 to +0.96). In the IL-return world the gain is about 0 (−0.05).
  - This week's card for Champagnie for Washington (dated games only): +0.46 expected categories; the chance of winning 5+ categories goes from 19% to 34%.
- **Waiver scan status:** "Status from Yahoo and ESPN. Set aside as Out: Jalen Williams, Cason Wallace, Tobias Harris, Maxime Raynaud, Justin Champagnie, Bradley Beal" (receipts in the brief).
- **Title:** 17.1% ± 0.5 (2 runs × 10,000 seasons). Playoffs 98.8%.
  - **Moved −2.7 from yesterday, outside the ±0.8 band.** Several things changed together:
    - week 6 is now final;
    - week 7 opened against ROOKS FTW;
    - two rival rosters changed (above);
    - 306 season lines moved;
    - today's sweep was made.
  - No attribution was computed, so the cause is not isolated.
  - Structural band (sweep made today, deck 4fcd92b): no FRAGILE constant in the headline. The largest band is TEAM_WEEK_SHOCK, SENSITIVE: +1.7 (no shared games shock) / +0.5 (old 0.06) / −0.3 (fit + 2 SE).
  - If IL players return on ESPN's dates: ≈21.2% (scenario, not a forecast; ± 0.52). **ROOM_RULE_ON is FRAGILE in that scenario: +4.0 with the rule off.**
- **Season-line movers:** 306 (data/season/season_lines_2026-11-30.json). **Unpooled with games:** 163.
- **Adds this week:** 0 of 4 used.

## Deck

- Read before publishing: the live page was Version 116 (1795994171-893d), this session's 11-29 afternoon publish.
- Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe as Version 117 (1796042909-8147).
- The 783,670 built bytes are contained in the 784,216-byte live page. It renders 7 tabs (Today, Trade Analyzer, Free Agents, Board, Draft Check, Week, League) with 0 page errors.
- **WROTE:** 57 path(s) (morning.py).

## Decision for David

Week 7 opened today and all 4 adds are fresh. Champagnie is a free agent, so no waiver wait applies. His title gain (+0.2) is inside the noise. The case for him is this week: about +0.5 categories, on a card that counts dated games only.

1. **Add Champagnie, drop PJ Washington (Recommended)** — this matches your streaming-for-games rule. It uses 1 of 4 fresh adds and leaves the weekend add open. The title effect is neutral (+0.2 ± 0.7), and it holds in 3 of 4 variants.
2. **Hold** — the title gain is inside the noise, and it is about 0 if the injured players return on ESPN's dates (a scenario that rests on a FRAGILE room rule).
3. **Wait for the afternoon check** — see this evening's injury news before you use an add.

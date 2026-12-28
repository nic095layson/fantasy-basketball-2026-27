# Morning run 2026-12-01

**MORNING: PASS — 2026-12-01: 24 steps; brief report/briefs/brief_2026-12-01.md; record report/briefs/morning_2026-12-01.json**

- **Schedule:** T0 2026-12-01T12:42:08Z. Path: `morning.py --since <T0>`. Tuesday: no sweep, no forecasts, no scoreboard intake.
- **Repos:** kit already attached; deck repo pulled. season/daily at 08457e7, merge of origin/main "Already up to date". Tree clean, no stash.
- **Flaim:** tools present; league 478.l.36464.
  - Returned: get_user_session, get_league_info, and rosters for teams 1–8.
  - The roster call for team 9 (ROOKS FTW) failed with `YAHOO_TIMEOUT: Request timed out`. That error is not on the retry list (it is not YAHOO_AUTH_UNAVAILABLE, not YAHOO_TRANSIENT_ERROR, and not marked retryable). Per the prompt, Flaim calling stopped there.
  - **Not made:** rosters 10–12, matchups, free agents, standings, the 12 dated lineups for 2026-11-30, and transactions. Flaim is not complete.
- **FantasyBot:** tools present; all 14 calls returned data:
  - the outlook;
  - get_my_roster;
  - get_league_team with no arguments, plus once for each of the 11 rivals.

## Step lines

- LEAGUE LIVE: PASS — rosters from FantasyBot, pinned data/source/fantasybot/pull_2026-12-01.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Sidy Cissoko (Cade n em, BN), Caleb Martin (Podz save the league, IL), Charles Bassey (Podz save the league, BN), Matisse Thybulle (John's Cool Team, BN)
- MATCHUP LIVE: PASS — week 7, games left 45 mine / 41 ROOKS FTW
- BOX PULL: PASS — 2026-11-30: 7 games, 184 player lines, 124 in the pool, 60 unpooled; two outlets: 175 matched, 9 cells differ, 0 ESPN-only, 0 bref-only
- TAG OUTCOMES: PASS — 2026-11-30: 34 flagged player(s) 22 no game, 3 played, 8 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-01: 342 players, 303 with games; ratio >= 1.10 for 6, <= 0.90 for 21; 37 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- SEASON LINES: PASS — 306 lines moved by 0.25+; 4 auto rows (Sidy Cissoko 20g, Caleb Martin 15g, Charles Bassey 18g, Matisse Thybulle 21g); 162 unpooled players with games; 1 tag override
- STATUS GATE: PASS — status_2026-12-01.json: 41 flagged rows
- MANAGER LOG: HALT — 0 of 12 locked lineups for 2026-11-30 in the pins; day not logged, profile stands at 38 day(s); no get_transactions response in the transcript; 233 move(s) on record. (Non-fatal: the dated lineups and transactions were not pulled after the Flaim stop.)
- DECISION LOG: PASS R-2026-12-01-01 add_drop Julian Champagnie for PJ Washington; moves: nothing new
- TITLE WATCH: PASS — title 17.6% (was 17.1% on 2026-11-30), +0.6 against a band of ±0.7: within the band
- WEEK MATCHUP: PASS — week 7 vs ROOKS FTW; to date rebuilt (no Yahoo pull file (pull_2026-12-01.json)); to date 1 day(s), 0 missing; projected 5-4-0
- DECISION CARD: PASS — 3 pairs; order changes between the worlds; top pair holds in 4 of 4
- LEAGUE TABLE: PASS — power #1 SNOWTIME WHITE WALKERS (0.584), you #2 (0.584); standings pull_2026-11-30.json (yesterday's; today's standings not pulled); Yahoo W-L-T matches the kit's finished weeks for 12 teams
- SEASON DECK: PASS — report/season/deck_2026-12-01.html (7 panes, 317 board rows, 41 status rows; render: 7 tabs, 0 page errors); absent: yahoo_pull

## League moves (league_moves_2026-12-01.json, since the 11-30 morning state)

- **Looking Cool Joker!** — dropped Brandon Williams; Ja Morant off IL.
- **Cade n em** — added Sidy Cissoko, dropped Quentin Grimes.
- **Thompson Telepathy** — added Isaiah Joe, dropped Christian Anderson Jr.; Myles Turner to IL, LeBron James off IL.
- **MISSI ELLIOTT** — added De'Anthony Melton, dropped Paul Reed.
- **John's Cool Team** — added Precious Achiuwa; Aaron Gordon to IL.
- **ANONG NANGIANNIS?!** — Trey Murphy III to IL.
- David's roster: unchanged (Haliburton and Leonard on IL).

## Brief

- **Week 7 vs ROOKS FTW (days 11-30 to 12-13):** projected 5-4-0. The to-date column is rebuilt from box scores; no Yahoo week totals today. Games left: 45 mine, 41 ROOKS FTW.
- **Lineup today (daily-fill rule):** PG Gillespie, SG Spencer, G Jerome, SF Durant, PF Lendeborg, F Bridges, Util McDaniels. No game: Queta, Ware, White, Irving, Washington, Collins.
- **Waiver scan:** 10 of 520 pairs positive; the top 3 were checked in the simulator (±0.8 sampling error):
  - Add **Julian Champagnie** (SAS), drop PJ Washington: +0.060 cats/week; title 18.8% (+1.2).
  - Add Paul Reed (DET), drop Washington: +0.051; title 18.1% (+0.5), inside sampling error. He is Day-To-Day (ESPN).
  - Add Kevin Porter Jr. (MIL), drop Washington: +0.015; title 17.3% (−0.3), no gain. He is Day-To-Day (ESPN).
  - Decision card: Champagnie holds in 4 of 4 availability variants.
- **Waiver scan status:** "Status from ESPN (Yahoo's available list not read today). Set aside as Out: Jalen Williams, Cason Wallace, Tobias Harris, Maxime Raynaud, Justin Champagnie, Bradley Beal" (receipts in the brief).
- **Title:** 17.6% ± 0.5 (2 runs × 10,000 seasons). Playoffs 99.6%.
  - Structural band (sweep of 2026-11-30, 1 day old): no FRAGILE constant in the headline. TEAM_WEEK_SHOCK is SENSITIVE: +1.7 / +0.5 / −0.3.
  - If IL players return on ESPN's dates: ≈22.1% (scenario, not a forecast; ± 0.53). **ROOM_RULE_ON is FRAGILE there: +4.0 with the rule off.**
- **Season-line movers:** 306 (data/season/season_lines_2026-12-01.json). **Unpooled with games:** 162.

## Deck

- Read before publishing: the live page was Version 118 (1796080530-e8a6), this session's 11-30 afternoon publish.
- Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe as Version 119 (1796129147-5ed1).
- The 841,431 built bytes are contained in the 841,977-byte live page, which renders 7 tabs with 0 page errors.
- **WROTE:** 44 path(s) (morning.py).

## Decision for David

The Haliburton question from last night is still open: who to drop when Yahoo lets you activate him. The waiver picture also moved: Champagnie for Washington is back above the noise (+1.2 against ±0.8) on today's run. Last night's owner-composed simulation found that dropping Washington to activate Haliburton is worth about +10 title points. Both moves need Washington's roster spot.

1. **Drop Washington to activate Haliburton once Yahoo clears him (Recommended)** — the largest gain on record. Until then Haliburton can stay on IL.
2. **Add Champagnie for Washington now** — +1.2 title points today. When Haliburton returns, another player (Gillespie, Queta or Collins by board value) would make room.
3. **Hold** — wait for Haliburton's Yahoo status to clear before using any add (4 of 4 left this week).

Also: today's Flaim pull stopped on a Yahoo timeout. The dated lineups, transactions, matchups, free agents and standings for today are missing from the records, and the afternoon check will re-pull rosters.

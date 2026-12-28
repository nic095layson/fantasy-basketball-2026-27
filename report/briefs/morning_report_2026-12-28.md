# Morning report 2026-12-28

**MORNING: PASS — 2026-12-28: 28 steps; brief report/briefs/brief_2026-12-28.md; record report/briefs/morning_2026-12-28.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-28T12:41:02Z · `morning.py --since` |
| Repos | Kit present; deck repo present, up to date, not shallow; no stash; main merged in (up to date) |
| Flaim | 12 of 12 rosters, matchups (week 10), last week's matchups (week 9, final), free agents (100), standings and the dated team-11 roster for 2026-12-27 all returned; no retries |
| FantasyBot | Outlook only (1 call) |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-28.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kenrich Williams (ANONG NANGIANNIS?!, BN), Matisse Thybulle (Cade n em, BN), Morez Johnson Jr. (Thompson Telepathy, BN), Charles Bassey (Podz save the league, C) |
| WEEK MATCHUP | PASS — week 10 vs Scottie’s Thotties; to date from Yahoo (rebuild agrees); to date 0 day(s), 0 missing; projected 7-2-0; best pickup: add Reed Sheppard (HOU), drop Yaxel Lendeborg, after tonight's games; stream, this week only (-0.13 categories a week if kept); promises +0.18 categories this week, about +0.09 likely; 3 of 4 pickups left |
| Matchup live | Games left 39 mine / 31 Scottie’s Thotties |
| TAG OUTCOMES | PASS — 2026-12-27: 44 flagged player(s) 5 no game, 6 played, 31 sat, 2 unresolved |
| MINUTES LINE | PASS — 2026-12-28: 381 players, 341 with games; ratio >= 1.10 for 20, <= 0.90 for 18; 70 unscaled (no preseason mpg) |
| Season sweep (Monday) | SWEEP: 6,000 seasons x seeds [2026, 2027] on deck 4fcd92b; MC SE 0.54; baseline within 3 SE of the 10k reference: {'2026': True, '2027': True} |
| SCOREBOARD INTAKE | PASS — week 9: 6 matchups, 12 team lines; you 4-5-0 vs Cade n em (won FG%, FT%, BLK, TO); team_weeks.csv updated (full line, with the accuracy and fit parts, below) |
| Box scores 12-27 | 12 games, 305 lines, two outlets, 2 disputed cells (ESPN's value kept) |
| Manager log | Frozen (owner 2026-12-07) |
| Deck | Updated to v172 (version 1798462000-3daa) at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Spot check: the live build stamp (12:46:06Z) matches the built file. A full byte check isn't possible because the live page isn't saved to disk. Render: 7 tabs, 0 page errors |
| WROTE | 57 paths |

**Week 9 final: 4-5 loss to Cade n em** (won FG%, FT%, BLK, TO; REB lost 192–198). Standings: you are 2nd at 47-34-0, behind Snowtime (48-31-2).

**Scoreboard intake, accuracy and fit (proposals only, as printed):** accuracy week 9: 236 players, points 12.88 projected / 12.31 actual; 6 league matchup(s) scored (Brier 0.237); fit through week 9, weeks [1, 2, 3, 4, 5, 6, 7, 8, 9], 108 team-weeks; shock 0.1229 ± 0.0105, level-relative 0.1098 (live 0.11); level (actual/model) 1.119; in-week factor F 2.60 (df 11, 96); availability 0.00: 0.15 ± 0.02 (n 254), 0.65: 0.60 ± 0.02 (n 1050), 0.79: 0.61 ± 0.06 (n 62), 0.80: 0.74 ± 0.00 (n 8968); board comparison mild 0.82 ± 0.08 vs deck 0.85 / sim 0.9875 / kit 0.8249, risk 0.80 ± 0.02 vs deck 0.78 / sim 0.8125 / kit 0.9036; proposal; proposes only.

**League moves (2026-12-27 am → 2026-12-28 am):**
- You: +Jakob Poeltl, −John Collins (Collins O, on waivers until 12-30).
- Joker: +Tobias Harris, −Jaime Jaquez Jr.; Garland to IL.
- Snowtime: Kuminga to IL, Jabari Smith Jr. off IL.

**Brief**
- **Week 10 vs Scottie's Thotties: 93.9% for 5+ of 9** (6.29 expected categories; projected 7-2). Weak spots: FG% 36% and TO 15%. You have 39 games left to their 31.
- **Lineup fix tonight:** start **Jakob Poeltl** (TOR vs NOP) in place of **Ty Jerome** (O, no game) in a Util slot. The kit's fill is PG Gillespie, SG White, SF McDaniels, PF Queen, F Bridges, C Queta, C Poeltl, Util Lendeborg. Spencer, Ware, Jerome, Kyrie and Durant have no game today.
- **Top waiver pair (season):** add John Collins back, drop Derik Queen: +0.038 cats/week; title 23.8% (+0.5, inside sampling error). He is O, on waivers until 12-30, and you dropped him today. The return-on-time world gives +0.0 (Collins leaves when Haliburton returns). Holds in 4 of 4 availability settings (+0.3 to +1.0).
- **Waiver scan status.** Status from Yahoo and ESPN. Set aside as Out: Jalen Williams, Ajay Mitchell (OFS), Cason Wallace, De'Anthony Melton, Justin Champagnie, Bradley Beal, Jaime Jaquez Jr., Dillon Brooks, Aaron Wiggins, Goga Bitadze (OFS).
- **Title.** 23.3% ± 0.6, up from 22.6% (+0.7, within the ±0.8 band). If IL players return on ESPN's dates, ≈25.7% (scenario, not a forecast). Playoffs 99.8%. Bands from today's sweep (rosters of 12-28, deck 4fcd92b):
  - TEAM_WEEK_SHOCK is FRAGILE: +4.8 (no shared games shock) / +2.5 (shock at the old 0.06) / −1.7 (shock at the fit + 2 SE, 0.13).
  - weekly_availability is FRAGILE: −0.6 / −0.4 / −3.4 (risk at the old 0.75) / +1.5 (risk at the unfloored fit).
  - ROOM_RULE_ON is SENSITIVE: +1.7 (rule off), on the return-world figure.
- **Movers and unpooled.** 313 lines moved (season_lines_2026-12-28.json); 145 unpooled players with games, 4 of them rostered (the four above).

**Decisions for David** (options, recommended first)
1. **Tonight's lineup:**
   1. (Recommended) Move Poeltl into Jerome's Util slot (+0.15 expected categories tonight).
   2. Leave it: Jerome has no game, so the slot stays empty.
2. **The stream (Reed Sheppard for Lendeborg after tonight):** +0.18 promised, about +0.09 likely; −0.13 a week if kept.
   1. (Recommended) Hold. The week is already at 93.9%, and playbook §3 keeps the last add for Saturday/Sunday.
   2. Make the stream after tonight's games.
3. **Re-claiming Collins for Queen (waivers until 12-30):**
   1. (Recommended) Hold. The season gain (+0.5) is inside sampling error, it is +0.0 if Haliburton returns on time, and Collins is out.
   2. Put in a claim for 12-30 and check his status first.

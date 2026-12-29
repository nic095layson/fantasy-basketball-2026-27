# Morning report 2026-12-29

**MORNING: PASS — 2026-12-29: 24 steps; brief report/briefs/brief_2026-12-29.md; record report/briefs/morning_2026-12-29.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-29T12:41:19Z · `morning.py --since` |
| Repos | Kit present; deck repo present, up to date, not shallow; no stash; main merged in (up to date) |
| Flaim | 12 of 12 rosters, matchups, free agents (100), standings and the dated team-11 roster for 2026-12-28 all returned; no retries |
| FantasyBot | Outlook only (1 call) |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-29.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kenrich Williams (ANONG NANGIANNIS?!, C), Matisse Thybulle (Cade n em, UTIL), Morez Johnson Jr. (Thompson Telepathy, PF), Charles Bassey (Podz save the league, C) |
| WEEK MATCHUP | PASS — week 10 vs Scottie’s Thotties; to date from Yahoo (rebuild agrees); to date 1 day(s), 0 missing; projected 6-3-0; best pickup: add Reed Sheppard (HOU), drop Yaxel Lendeborg, today before tip; stream, this week only (-0.12 categories a week if kept); promises +0.30 categories this week, about +0.15 likely; 3 of 4 pickups left |
| Matchup live | Games left 31 mine / 32 Scottie’s Thotties |
| TAG OUTCOMES | PASS — 2026-12-28: 43 flagged player(s) 34 no game, 9 sat |
| MINUTES LINE | PASS — 2026-12-29: 383 players, 344 with games; ratio >= 1.10 for 21, <= 0.90 for 18; 72 unscaled (no preseason mpg) |
| Box scores 12-28 | 4 games, 104 lines, two outlets, 4 disputed cells (ESPN's value kept) |
| Manager log | Frozen (owner 2026-12-07) |
| Deck | Updated to v174 (version 1798548418-f5e7) at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Spot check: the live build stamp (12:46:25Z) matches the built file. A full byte check isn't possible because the live page isn't saved to disk. Render: 7 tabs, 0 page errors |
| WROTE | 48 paths |

**League moves (2026-12-28 → 2026-12-29):**
- Snowtime: +Jordan Goodwin, −Zaccharie Risacher.
- Joker: +Gui Santos, −Alex Caruso (Caruso on waivers until 12-30).
- Booker T: Keegan Murray to IL, Damian Lillard off IL.
- No move by you. Team 10 is now named BRAYDEN BULALO (a rename only).

**Title figure moved by a method change, not the league.** TITLE WATCH: title 20.1% (was 23.3%), −3.2 against a band of ±0.8: MOVED. The weekly_availability constant changed from healthy 0.80 / mild 0.79 / risk 0.65 to 0.75 / 0.64 / 0.59 (kit merges #337, #360, #361). The walk splits the move as −1.9 engine, −1.3 rosters and results, −0.1 lines. Yesterday's 23.3% and today's 20.1% are not on the same method.

**Brief**
- **Week 10 vs Scottie's Thotties, day 1: 6-2-1 on Yahoo.** The kit projects 6-3 (5.82 expected categories, 85.3% for 5+). Weak spots: ST 43%, FG% 43%, TO 25%. Games left: 31 mine, 32 theirs.
- **Tonight's lineup (kit daily-fill):** PG Spencer, SG Durant, C Ware. All three are already in active slots on Yahoo. Kyrie (O) and Jerome (O) are active but have no value tonight, and no bench player has a game, so no swap helps.
- **Top waiver pair (season):** add Alex Caruso, drop Derik Queen: +0.041 cats/week; title 20.2% (+0.1, inside sampling error). On waivers until 12-30. Return-on-time world −0.1 (Caruso leaves when Haliburton returns). This week +1.3 points for 5+ (+0.12 categories). Holds in 4 of 4 availability settings (+0.0 to +0.8).
  - Collins back for Queen: +0.040; title +0.5, inside sampling error. Q today, waivers until 12-30, dropped by you 12-28. This week +1.2 points.
- **Waiver scan status.** Status from Yahoo and ESPN. Set aside as Out: Jalen Williams, Ajay Mitchell (OFS), Cason Wallace, De'Anthony Melton, Justin Champagnie, Bradley Beal, Jaime Jaquez Jr., Dillon Brooks, Aaron Wiggins, Joan Beringer, Goga Bitadze (OFS).
- **Title.** 20.1% ± 0.6 (new method; see above). If IL players return on ESPN's dates, ≈22.3% (scenario, not a forecast). Playoffs 99.8%.
  - Band from the brief (sweep of 2026-12-28, deck f261e37): TEAM_WEEK_SHOCK is FRAGILE: +3.2 / +1.7 / −0.6.
  - ROOM_RULE_ON is FRAGILE: +3.4 (rule off), on the return-world figure.
  - **Caveat:** the brief's sweep ran on deck f261e37, before today's weekly_availability change (engine now 8fac0ed). Today's brief prints no weekly_availability band. The Monday sweep re-measures the bands (I did not check whether any sweep has run on the new constants). Treat the bands as from the old configuration.
- **Movers and unpooled.** 313 lines moved (season_lines_2026-12-29.json); 143 unpooled players with games, 4 of them rostered (the four above).

**Decisions for David** (options, recommended first)
1. **Queen's spot (claims clear 12-30):**
   1. (Recommended) Hold for now. Both pairs (Caruso, Collins) are inside sampling error for the season. Each is about +0.1 category this week, and both leave when Haliburton returns.
   2. Claim Caruso for Queen on waivers (week +0.12 categories; season +0.1).
   3. Re-claim Collins for Queen (season +0.5; Q today, check his status first).
2. **The stream (Reed Sheppard for Lendeborg, today before tip):** +0.30 promised, about +0.15 likely; −0.12 a week if kept.
   1. (Recommended) Hold. The week is at 85.3%, and playbook §3 saves the last add for the weekend.
   2. Make the stream today.
3. **The method change:** the title figure fell 3.2 points because of a constant change merged into main (#337), not because of the league.
   1. (Recommended) Read the title figure on the new method from today on; the Monday sweep will re-measure the bands.
   2. Ask for a fresh sweep now, on the new constants (a request to main, not this run).

# Morning report 2026-12-25

**MORNING: PASS — 2026-12-25: 24 steps; brief report/briefs/brief_2026-12-25.md; record report/briefs/morning_2026-12-25.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-25T12:40:55Z · `morning.py --since` |
| Repos | Kit present; deck repo present, up to date, not shallow; no stash; main merged in (up to date) |
| Flaim | 12 of 12 rosters, matchups, free agents (100), standings and the dated team-11 roster for 2026-12-24 all returned; no retries |
| FantasyBot | Outlook only (1 call) |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-25.json; 3 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kenrich Williams (ANONG NANGIANNIS?!, C), Morez Johnson Jr. (Thompson Telepathy, F), Charles Bassey (Podz save the league, C) |
| WEEK MATCHUP | PASS — week 9 vs Cade n em; to date from Yahoo (rebuild differs on 7 stat(s)); to date 4 day(s), 0 missing; projected 3-6-0; best pickup: add Robert Williams III (POR), drop Neemias Queta, after tonight's games; stream, this week only (-0.12 categories a week if kept); promises +0.32 categories this week, about +0.16 likely; 3 of 4 pickups left |
| Matchup live | Games left 13 mine / 19 Cade n em (Yahoo's scoreboard: 14 / 19) |
| TAG OUTCOMES | PASS — 2026-12-24: 39 flagged player(s) 37 no game, 2 unresolved |
| MINUTES LINE | PASS — 2026-12-25: 379 players, 324 with games; ratio >= 1.10 for 17, <= 0.90 for 23; 68 unscaled (no preseason mpg) |
| Box scores 12-24 | 0 games (Christmas Eve), single source (ESPN only) |
| Manager log | Frozen (owner 2026-12-07) |
| Deck | Updated to v166 (version 1798202734-0816) at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Spot check: the live build stamp (12:45:00Z) matches the built file. A full byte check isn't possible because the live page isn't saved to disk. Render: 7 tabs, 0 page errors |
| WROTE | 41 paths |

**League moves (2026-12-24 → 2026-12-25):**
- John's Cool Team: −Matisse Thybulle (on waivers until 12-26); Bones Hyland off IL.
- Snowtime: +Kris Dunn.
- No move by you.

**Brief**
- **Tonight's lineup (kit daily-fill):** PG White, SF Lendeborg, F McDaniels, C Queta. All four are already in active slots on Yahoo, so no lineup change is needed. Your other nine players have no game today.
- **Week 9 state:** unchanged since 12-23, because there were no games on 12-24. 4-4-1 on Yahoo; the kit projects 3-6 (3.28 expected categories, 4.5% for 5+). Projected wins: FT% (94%), BLK (78%), TO (>99%); FG% is the closest of the rest (41%).
- **Games-left gap:** the week card records no gap today (yesterday it was 16 vs 11). Yahoo's scoreboard shows 14 games left for you, matchup live 13. I didn't trace why it closed.
- **Caruso recheck:** he is off the O tag on Yahoo today, and the brief no longer flags him. Caruso for Derik Queen:
  - +0.036 cats/week; title 24.5% (+0.9 against noise of 0.83), just past the noise line.
  - In the IL-return world it is +0.1, and the decision card says the order changes between the two worlds.
  - This week −0.03 categories (Queen has 1 game left, on 12-26).
  - The top pair holds in 3 of 4 weekly_availability settings (−0.1 to +0.5).
- **Title.** 23.6% ± 0.6, down from 24.9% (−1.3, outside the ±0.8 band). The changed rosters were Snowtime (+Dunn) and John's (−Thybulle, Hyland off IL). If IL players return on ESPN's dates, ≈24.8%. Playoffs 99.9%. Bands from the 2026-12-21 sweep (4 days old):
  - TEAM_WEEK_SHOCK is FRAGILE: +4.9 / +3.2 / −1.6.
  - weekly_availability is FRAGILE: −0.1 / +0.0 / −3.2 / +2.0.
- **Waiver scan status.** Status comes from Yahoo and ESPN. Set aside as Out:
  - Jalen Williams
  - Ajay Mitchell (OFS)
  - Cason Wallace
  - Justin Champagnie
  - Bradley Beal
  - Dillon Brooks
  - Aaron Wiggins
  - Joan Beringer
  - Goga Bitadze (OFS)
- **Movers and unpooled.** 313 lines moved (season_lines_2026-12-25.json); 146 unpooled players with games, 3 of them rostered (the three above).

**Decisions for David** (options, recommended first)
1. **Streaming pickup:** the card's pair today is Robert Williams III for **Neemias Queta**, after Queta's game tonight. Queta has no games after tonight, so the drop costs nothing this week. The likely gain is +0.16 categories (+0.32 promised). Keeping Williams over Queta costs 0.12 categories a week.
   1. (Recommended) Make the stream after tonight's games, but drop **Gillespie** (O, 1 game left), not Queta. The playbook (§3, 11-23 lesson) values Queta above his rank because rebounds are this roster's weak spot. Today's card did not price the Gillespie drop; yesterday's priced it at +0.12 likely.
   2. Follow the card: drop Queta for Williams after tonight.
   3. Hold, and keep 3 adds for the weekend.
2. **Caruso for Derik Queen:**
   1. (Recommended) Claim him after Queen's 12-26 game. He is off the O tag, the season gain (+0.9) just clears the noise, and claiming after Queen plays should avoid most of this week's −0.03 (an inference, not priced by the card). This uses 1 of the 3 adds left.
   2. Hold another day, because in the IL-return world the gain is only +0.1.

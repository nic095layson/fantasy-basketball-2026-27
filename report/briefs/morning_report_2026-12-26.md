# Morning report 2026-12-26

**MORNING: PASS — 2026-12-26: 24 steps; brief report/briefs/brief_2026-12-26.md; record report/briefs/morning_2026-12-26.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-26T12:41:00Z · `morning.py --since` |
| Repos | Kit present; deck repo present, up to date, not shallow; no stash; main merged in (up to date) |
| Flaim | 12 of 12 rosters, matchups, free agents (100), standings and the dated team-11 roster for 2026-12-25 all returned; no retries |
| FantasyBot | Outlook only (1 call) |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-26.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kenrich Williams (ANONG NANGIANNIS?!, BN), Matisse Thybulle (Cade n em, BN), Morez Johnson Jr. (Thompson Telepathy, F), Charles Bassey (Podz save the league, C) |
| WEEK MATCHUP | PASS — week 9 vs Cade n em; to date from Yahoo (rebuild differs on 10 stat(s)); to date 5 day(s), 0 missing; projected 4-5-0; best pickup: add Robert Williams III (POR), drop Neemias Queta, today before tip; stream, this week only (-0.13 categories a week if kept); promises +0.39 categories this week, about +0.20 likely; 3 of 4 pickups left |
| Matchup live | Games left 10 mine / 15 Cade n em (Yahoo's scoreboard: 10 / 15) |
| TAG OUTCOMES | PASS — 2026-12-25: 43 flagged player(s) 30 no game, 2 played, 9 sat, 2 unresolved |
| MINUTES LINE | PASS — 2026-12-26: 379 players, 327 with games; ratio >= 1.10 for 17, <= 0.90 for 21; 68 unscaled (no preseason mpg) |
| Box scores 12-25 | 5 games, 135 lines, two outlets, 0 disputed cells |
| Manager log | Frozen (owner 2026-12-07) |
| Deck | Updated to v168 (version 1798289134-8043) at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Spot check: the live build stamp (12:45:00Z) matches the built file. A full byte check isn't possible because the live page isn't saved to disk. Render: 7 tabs, 0 page errors |
| WROTE | 46 paths |

**League moves (2026-12-25 → 2026-12-26):**
- Cade n em: +Matisse Thybulle, −Jake LaRavia; Diabate to IL, Caleb Wilson off IL.
- Joker: +Alex Caruso, −Jakob Poeltl (Poeltl on waivers until 12-27).
- ANONG: Shannon Jr. to IL, Murphy III off IL.
- John's: +Julian Strawther, Hyland to IL.
- No move by you: the Williams stream wasn't made, and you have 3 adds left.

**Brief**
- **Week 9 after Christmas: 5-4 on Yahoo.** You lead FG%, FT%, REB, BLK and TO. The kit projects 4-5 (4.00 expected categories, 18.6% for 5+):

  | Cat | Me now → final | Cade n em now → final | p(win) |
  |---|---|---|---|
  | FG% | .476 → .483 | .447 → .457 | 86% |
  | FT% | .807 → .813 | .747 → .756 | 94% |
  | 3PTM | 36 → 52 | 46 → 75 | <1% |
  | PTS | 320 → 473 | 352 → 613 | 0% |
  | **REB** | **141 → 201** | **119 → 212** | **22%** |
  | AST | 74 → 107 | 81 → 139 | <1% |
  | ST | 23 → 32 | 24 → 43 | 2% |
  | BLK | 17 → 24 | 9 → 18 | 96% |
  | TO | 40 → 59 | 61 → 93 | >99% |

  **Rebounds decide the week.** You lead now, but Cade n em has 15 games left to your 10.
- **Tonight's lineup (kit daily-fill):** PG Spencer, PF Queen, F Collins, Util Bridges. All four are already in active slots on Yahoo. Kyrie (O), Gillespie (O) and Jerome (O) are also in active slots and play tonight; with no healthy bench player who has a game, moving them changes nothing.
- **Top waiver pair:**
  - Add Jakob Poeltl (TOR), drop Derik Queen: +0.031 cats/week; title 24.1% (+0.9). Poeltl is O today and on waivers until 12-27.
  - Tobias Harris for Queen: +0.031; title +0.5, inside sampling error. This week +0.16 categories; −0.4 if IL players return.
  - The scan can't rank the two (+0.5 to +0.9). The top pair holds in 4 of 4 weekly_availability settings.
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
- **Title.** 23.2% ± 0.6, down from 23.6% (−0.4, within the ±0.8 band). If IL players return on ESPN's dates, ≈24.7%. Playoffs 99.8%. Bands from the 2026-12-21 sweep (5 days old):
  - TEAM_WEEK_SHOCK is FRAGILE: +4.9 / +3.2 / −1.6.
  - weekly_availability is FRAGILE: −0.1 / +0.0 / −3.2 / +2.0.
- **Movers and unpooled.** 314 lines moved (season_lines_2026-12-26.json); 146 unpooled players with games, 4 of them rostered (the four above).

**Decisions for David** (options, recommended first)
1. **Rebound stream today, before tip (the week turns on REB at 22%):** the card's pair is Robert Williams III for Neemias Queta. Queta has no games left this week, so the drop costs nothing now. The likely gain is +0.20 categories (+0.39 promised). Keeping Williams over Queta costs 0.13 a week.
   1. (Recommended) Add Williams and drop **Gillespie** (O tonight, his last game). The playbook (§3, 11-23 lesson) values Queta above his rank because rebounds are this roster's weak spot. Today's card did not price the Gillespie drop.
   2. Follow the card: Williams for Queta.
   3. Hold.
2. **Tobias Harris back for Derik Queen:** this week +0.16 categories; season +0.5, inside sampling error; −0.4 in the IL-return world.
   1. (Recommended) Hold. The season gain is noise, and Queen plays tonight.
   2. Re-add Harris for Queen for the week bump. This uses a second add, leaving 1.

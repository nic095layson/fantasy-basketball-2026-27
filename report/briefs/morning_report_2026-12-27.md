# Morning report 2026-12-27

**MORNING: PASS — 2026-12-27: 25 steps; brief report/briefs/brief_2026-12-27.md; record report/briefs/morning_2026-12-27.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-27T12:41:14Z · `morning.py --since` |
| Repos | Kit present; deck repo present, up to date, not shallow; no stash; main merged in (up to date) |
| Flaim | 12 of 12 rosters, matchups, free agents (100), standings and the dated team-11 roster for 2026-12-26 all returned; no retries |
| FantasyBot | Outlook only (1 call) |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-27.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kenrich Williams (ANONG NANGIANNIS?!, BN), Matisse Thybulle (Cade n em, BN), Morez Johnson Jr. (Thompson Telepathy, BN), Charles Bassey (Podz save the league, C) |
| WEEK MATCHUP | PASS — week 9 vs Cade n em; to date from Yahoo (rebuild differs on 10 stat(s)); to date 6 day(s), 0 missing; projected 4-5-0; best pickup: nothing at +0.10 categories or more this week (closest: add Robert Williams III (POR), drop Derik Queen, +0.06); 3 of 4 pickups left |
| Matchup live | Games left 5 mine / 9 Cade n em (Yahoo's scoreboard: 6 / 9) |
| TAG OUTCOMES | PASS — 2026-12-26: 41 flagged player(s) 13 no game, 3 played, 23 sat, 2 unresolved |
| Box scores 12-26 | 8 games, 202 lines, two outlets, 3 disputed cells (ESPN's value kept) |
| Next week forecasts (Sunday) | WEEKLY PREVIEW: PASS — week 10 (report/previews/week_10.md) |
| Manager log | Frozen (owner 2026-12-07) |
| Deck | Updated to v170 (version 1798375827-a980) at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Spot check: the live build stamp (12:49:34Z) matches the built file. A full byte check isn't possible because the live page isn't saved to disk. Render: 7 tabs, 0 page errors |
| WROTE | 57 paths |

**League moves (2026-12-26 am → 2026-12-27 am):**
- Snowtime: +Ryan Kalkbrenner, −Kris Dunn (already in the 12-26 afternoon check; Dunn on waivers until 12-28).
- No move by you: Queen, Gillespie and Queta are all still on the roster, and you have 3 adds left this week.
- Jakob Poeltl has cleared waivers: he is a plain free agent today (no claim, no FAAB).

**Brief**
- **Week 9, last day: 4-5 on Yahoo.** REB flipped overnight (158 to Cade n em's 164). The kit projects 4-5 (3.92 expected categories, 3.8% for 5+):

  | Cat | Me now → final | Cade n em now → final | p(win) |
  |---|---|---|---|
  | FG% | .479 → .483 | .457 → .458 | 92% |
  | FT% | .803 → .809 | .736 → .747 | 99% |
  | 3PTM | 45 → 53 | 60 → 80 | 0% |
  | PTS | 378 → 461 | 471 → 635 | 0% |
  | REB | 158 → 187 | 164 → 215 | 1% |
  | AST | 96 → 115 | 108 → 145 | <1% |
  | ST | 28 → 33 | 29 → 41 | 4% |
  | BLK | 18 → 22 | 12 → 16 | 97% |
  | TO | 43 → 53 | 75 → 94 | >99% |

  **The week is very likely a 4-5 loss.** Cade n em has 9 games left to your 5, and nothing on the free-agent list moves a category by +0.10 today.
- **Tonight's lineup:** the kit fills PG Spencer, SG Durant, SF Lendeborg, PF Collins (Q), F McDaniels, C Ware (Q). All six are already in active slots on Yahoo. Jerome (O) is active and plays tonight; Kyrie, Queen and Bridges are active with no game. No bench player (Gillespie, White, Queta) has a game, so no swap changes anything.
- **Top waiver pair (season):**
  - Add Jakob Poeltl (TOR), drop Derik Queen: +0.049 cats/week; title 23.3% (+0.8 never-return world, +0.1 return-on-time world). Holds in 4 of 4 weekly_availability settings (+0.7 to +1.4).
  - Tobias Harris for Queen: +0.047; title +0.7 never-return, **−1.0 return-on-time**.
  - Both are inside sampling error (±0.8): the scan can't rank them on the headline. **The order changes between the two worlds.**
  - This week: +0.00 categories for either (TOR and NOP don't play today; Harris's one game moves nothing).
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
- **Title.** 22.6% ± 0.6, down from 23.2% (−0.6, within the ±0.8 band). If IL players return on ESPN's dates, ≈25.1% (scenario, not a forecast). Playoffs 99.8%. Bands from the 2026-12-21 sweep (6 days old):
  - TEAM_WEEK_SHOCK is FRAGILE: +4.9 / +3.2 / −1.6.
  - weekly_availability is FRAGILE: −0.1 / +0.0 / −3.2 / +2.0.
  - ROOM_RULE_ON is SENSITIVE: +1.5 (rule off), on the return-world figure.
- **Week 10 (Sunday forecast), vs Scottie's Thotties, 12-28 to 01-03:** 78.1% to win ± 0.6 (seeds 77.8 / 78.4); 5.67 expected categories. Structural band 72.0% to 86.4% across the declared-band constants (low: risk at the old 0.75; high: no shared games shock). Weak spots: FG% 34% and TO 26%. Kyrie (3 games), Jerome (1) and Hartenstein (4) are counted from ESPN's return dates; Q and D aren't applied.
- **Movers and unpooled.** 314 lines moved (season_lines_2026-12-27.json); 144 unpooled players with games, 4 of them rostered (the four above).

**Decisions for David** (options, recommended first)
1. **Queen's spot (the season pair):** Poeltl is a free agent today, and this week's 3 unused adds expire tonight; week 10's adds reset Monday.
   1. (Recommended) Add Poeltl and drop Queen today. It costs nothing this week (Queen has no game left), needs no claim or FAAB, and spends an add that would otherwise expire. It is the only pair that stays positive in both worlds and all 4 availability settings. The gain itself (+0.8) is inside sampling error.
   2. Add Harris for Queen instead: about equal if IL players never return, −1.0 if they return on time.
   3. Hold Queen. No season cost the scan can measure, but Poeltl could be claimed by someone else first.
2. **Week 9 today:** no stream moves a category by +0.10 (closest: Robert Williams III for Queen, +0.06).
   1. (Recommended) No stream. Keep the add for the Poeltl move above.
   2. Stream Williams for Gillespie (no game left) for the +0.06. Rebounds trail by 6 now and by about 28 at the projected finish.

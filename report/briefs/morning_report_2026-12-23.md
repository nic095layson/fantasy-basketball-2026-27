# Morning report 2026-12-23

**MORNING: PASS — 2026-12-23: 24 steps; brief report/briefs/brief_2026-12-23.md; record report/briefs/morning_2026-12-23.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-23T12:41:00Z · `morning.py --since` |
| Repos | Kit present; deck repo present, up to date, not shallow; no stash; main merged in (up to date) |
| Flaim | 12 of 12 rosters, matchups, free agents (100), standings and the dated team-11 roster for 2026-12-22 all returned; no retries |
| FantasyBot | Outlook only (1 call) |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-23.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kenrich Williams (ANONG NANGIANNIS?!, BN), Morez Johnson Jr. (Thompson Telepathy, PF), Charles Bassey (Podz save the league, C), Matisse Thybulle (John's Cool Team, F) |
| WEEK MATCHUP | PASS — week 9 vs Cade n em; to date from Yahoo (rebuild differs on 7 stat(s)); to date 2 day(s), 0 missing; projected 4-5-0; best pickup: add Egor Demin (BKN), drop Neemias Queta, today before tip; stream, this week only (-0.10 categories a week if kept); promises +0.21 categories this week, about +0.11 likely; 4 of 4 pickups left |
| Matchup live | Games left 23 mine / 26 Cade n em |
| TAG OUTCOMES | PASS — 2026-12-22: 42 flagged player(s) 30 no game, 9 sat, 3 unresolved |
| MINUTES LINE | PASS — 2026-12-23: 354 players, 311 with games; ratio >= 1.10 for 13, <= 0.90 for 23; 46 unscaled (no preseason mpg) |
| Manager log | Frozen (owner 2026-12-07) |
| Deck | Updated to v162 (version 1798029946-8614) at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; spot check: the live build stamp (12:45:26Z) matches the built file; render 7 tabs, 0 page errors |
| WROTE | 46 paths |

**League moves (2026-12-22 → 2026-12-23):**
- Anong: +Kenrich Williams, −Shamet; Murphy III to IL, Shannon Jr off IL.
- Joker: +Stirtz, +Huerter; −Derik Queen, −Tre Jones.
- Snowtime: +Risacher; −Flemings, −Vucevic; Holiday off IL.
- Thompson: +Morez Johnson Jr., −Jerami Grant.

**Brief**
- **Lineup (kit daily-fill).** PG Spencer, SG White, G Durant, SF Lendeborg, PF Harris, F Collins, C Queta (P, check before lock), C Ware, Util Bridges, Util McDaniels. Yahoo has Gillespie (O) at SG and Durant on the bench, so the kit's lineup moves Durant and White in.
- **Top waiver pair.** Add Alex Caruso, drop Tobias Harris: +0.026 cats/week; title 21.3% (+0.8 against noise of 0.79). The brief no longer labels it "inside sampling error". Caruso is still O, with ESPN's earliest return today.
- **Waiver scan status.** Status comes from Yahoo and ESPN. Set aside as Out:
  - Jalen Williams
  - Ajay Mitchell (OFS)
  - Cason Wallace
  - Justin Champagnie
  - Bradley Beal
  - Aaron Wiggins
  - Joan Beringer
  - Goga Bitadze (OFS)
- **Title.** 20.5% ± 0.6, was 21.4% (−1.0, outside the ±0.8 band). The title-watch line flags a METHOD CHANGE: constants season_lines.AVAIL_GAMES, AVAIL_MIN and AVAIL_DAYS, and status_feed.MIN_ROSTER, were added by 9 kit merges (#350, #351, #352 among them). Part or all of the move is the method, not the league. If IL players return on ESPN's dates, ≈24.8%. Bands from the 2026-12-21 sweep:
  - TEAM_WEEK_SHOCK is FRAGILE: +4.9 / +3.2 / −1.6.
  - weekly_availability is FRAGILE: −0.1 / +0.0 / −3.2 / +2.0.

  The sweep predates the new constants.
- **Movers and unpooled.** 312 lines moved (season_lines_2026-12-23.json); 165 unpooled players with games, 4 of them rostered (the four above).

**Decisions for David** (options, recommended first)
1. **Tonight's lineup:**
   1. (Recommended) Set the kit's daily-fill lineup: Durant to G and White to SG, with Gillespie (O) out of SG.
   2. Leave Yahoo's lineup as it is.
2. **Streaming pickup (Demin for Queta, this week only):**
   1. (Recommended) Hold. The likely gain is +0.11 categories, and the brief's hold check marks Queta "HOLD?" (he started his last 21 games).
   2. Stream Demin before tip.
3. **Caruso-for-Harris:**
   1. (Recommended) Hold until Caruso is off the O tag, then re-check. The +0.8 sits right at the noise level, and part of today's move is a method change.
   2. Claim him now.

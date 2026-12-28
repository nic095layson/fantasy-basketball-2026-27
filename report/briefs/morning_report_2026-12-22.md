# Morning report 2026-12-22

**MORNING: PASS — 2026-12-22: 24 steps; brief report/briefs/brief_2026-12-22.md; record report/briefs/morning_2026-12-22.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-22T12:41:12Z · `morning.py --since` (the help lists it) |
| Repos | Kit already present (origin nic095layson/fantasy-basketball-2026-27); deck repo present, `pull --ff-only` up to date, not shallow; no stash |
| Flaim | Tools present: 12 of 12 rosters, matchups, free agents (100), standings and the dated team-11 roster for 2026-12-21 all returned; no retries; Flaim complete |
| FantasyBot | Matchup outlook only (1 call); roster calls not needed |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-22.json; 2 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Charles Bassey (Podz save the league, C), Matisse Thybulle (John's Cool Team, F) |
| WEEK MATCHUP | PASS — 2026-12-22: week 9 vs Cade n em; to date from Yahoo (rebuild differs on 7 stat(s)); to date 1 day(s), 0 missing; projected 3-6-0; pickups: no finished low-value player |
| Matchup live | Games left 25 mine / 28 Cade n em (data/news/matchup_live_2026-12-22.json) |
| TAG OUTCOMES | PASS — 2026-12-21: 42 flagged player(s) 18 no game, 7 played, 16 sat, 1 unresolved |
| MINUTES LINE | PASS — 2026-12-22: 340 players, 306 with games; ratio >= 1.10 for 12, <= 0.90 for 23; 35 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines) |
| Manager log | Frozen (owner 2026-12-07) |
| Deck | Updated to v159 → v160 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; the built bytes were found in the live page (True); render 7 tabs, 0 page errors |
| WROTE | 49 paths |

**League moves (state 2026-12-20 → 2026-12-22, from the brief):**
- Anong: +M. Robinson, −Grimes.
- Cade n em: +Grimes, −A. Wiggins.
- John's: Hyland to IL, Gordon off IL.
- Joker: +Achiuwa, −Aldama.
- Maxey: +Claxton, −Bitadze.
- Rooks: +Ja'Kobe Walter, −D. Green; Peterson to IL, Boozer off IL.
- Snowtime: +Vucevic; J. Smith Jr. and Holiday to IL; Doncic off IL.
- Thompson: +J. Grant, −Porter Jr.

**Brief**
- **Lineup.** Only SF Lendeborg and PF Collins play today; the other ten have no game. Kyrie Irving (O, DAL @ GSW) is in Yahoo's PG slot. No healthy guard with a game is on the roster, so moving him changes nothing tonight.
- **Top waiver pair.** Add Alex Caruso (OKC), drop Tobias Harris: +0.025 cats/week; title 22.2% (+0.8), inside sampling error (±0.8). Caruso is O today, with ESPN's earliest return 2026-12-23.
- **Waiver scan status.** Status comes from Yahoo and ESPN. Set aside as Out:
  - Jalen Williams
  - Ajay Mitchell (OFS)
  - Cason Wallace
  - Justin Champagnie
  - Bradley Beal
  - Joan Beringer
  - Aaron Wiggins
  - Goga Bitadze (OFS)

  OFS is now read as Out; yesterday's "unknown status code" is gone.
- **Title.** 21.4% ± 0.6 (2 × 10,000 seasons), was 21.9%. If IL players return on ESPN's dates, ≈25.8% (a scenario, not a forecast). Bands from the 2026-12-21 sweep:
  - TEAM_WEEK_SHOCK is FRAGILE: +4.9 / +3.2 / −1.6.
  - weekly_availability is FRAGILE: −0.1 / +0.0 / −3.2 / +2.0.
  - The IL-return room rule is FRAGILE, shift 2.0.

  The title-watch line flags a method change between runs (the status_feed.TIERS constant, #345 OFS).
- **Movers.** 311 lines moved by 0.25+ (season board report/season/board_2026-12-22.md).
- **Unpooled.** 176 players with games are unpooled; the 2 rostered ones (Bassey, Thybulle) now have auto rows.

**Decisions for David** (options, recommended first)
1. **Caruso-for-Harris:**
   1. (Recommended) Hold; the gain is inside sampling error and Caruso is still Out today.
   2. Claim him once he is cleared on 12-23.

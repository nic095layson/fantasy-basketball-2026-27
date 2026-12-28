# Morning report 2026-12-24

**MORNING: PASS — 2026-12-24: 24 steps; brief report/briefs/brief_2026-12-24.md; record report/briefs/morning_2026-12-24.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-24T12:41:02Z · `morning.py --since` |
| Repos | Kit present; deck repo present, up to date, not shallow; no stash; main merged in (up to date) |
| Flaim | 12 of 12 rosters, matchups, free agents (100), standings and the dated team-11 roster for 2026-12-23 all returned; no retries |
| FantasyBot | Outlook only (1 call) |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-24.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kenrich Williams (ANONG NANGIANNIS?!, C), Morez Johnson Jr. (Thompson Telepathy, F), Charles Bassey (Podz save the league, C), Matisse Thybulle (John's Cool Team, F) |
| WEEK MATCHUP | PASS — week 9 vs Cade n em; to date from Yahoo (rebuild differs on 7 stat(s)); to date 3 day(s), 0 missing; projected 3-6-0; best pickup: add Robert Williams III (POR), drop Collin Gillespie, after tonight's games; stream, this week only (-0.18 categories a week if kept); promises +0.24 categories this week, about +0.12 likely; 3 of 4 pickups left |
| Matchup live | Games left 13 mine / 19 Cade n em. Yahoo's scoreboard: 4-4-1 now, 11 games left mine / 19 theirs |
| TAG OUTCOMES | PASS — 2026-12-23: 45 flagged player(s) 10 played, 33 sat, 2 unresolved |
| MINUTES LINE | PASS — 2026-12-24: 379 players, 324 with games; ratio >= 1.10 for 17, <= 0.90 for 23; 68 unscaled (no preseason mpg) |
| Manager log | Frozen (owner 2026-12-07) |
| Deck | Updated to v164 (version 1798116446-38e0) at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Spot check: the live build stamp (12:46:59Z) matches the built file. A full byte check isn't possible because the live page isn't saved to disk. Render: 7 tabs, 0 page errors |
| WROTE | 47 paths |

**League moves (2026-12-23 → 2026-12-24):**
- Yours: +Derik Queen, −Tobias Harris (Harris is on waivers until 2026-12-26). This is add 1 of 4 this week.
- ROOKS: +Kingston Flemings, +Nikola Vucevic; −Dillon Brooks, −Ja'Kobe Walter.
- Snowtime: Luka Doncic to IL (ESPN's earliest return 2026-12-25).

**Brief**
- **No NBA games today (12-24).** No lineup decision tonight. Christmas Day games start the last three days (12-25 to 12-27).
- **Week 9 by category, from week_matchup's state** (to date → projected final, chance to win):

  | Cat | Me | Cade n em | p(win) |
  |---|---|---|---|
  | FG% | .443 → .464 | .458 → .470 | 41% |
  | FT% | .833 → .827 | .750 → .760 | 94% |
  | 3PTM | 30 → 56 | 39 → 76 | 1% |
  | PTS | 248 → 492 | 290 → 642 | <1% |
  | REB | 114 → 206 | 100 → 236 | 4% |
  | AST | 58 → 115 | 68 → 146 | <1% |
  | ST | 21 → 36 | 21 → 45 | 9% |
  | BLK | 13 → 25 | 8 → 21 | 78% |
  | TO | 34 → 63 | 51 → 93 | >99% |

  Expected categories 3.28; 5 or more 4.5%. The swing categories are FG% and BLK (held), then REB and ST.
- **Games-left gap (surprise):** the kit counts 16 started games left for you, Yahoo's scoreboard 11 (`lineup_gap` short 5). I did not resolve it. If Yahoo's 11 is right, my projected totals above are too high (an inference, not checked).
- **Caruso recheck (asked for on 12-23).** He is still O on Yahoo; ESPN's earliest return is 2026-12-25. Today's top waiver pair is Caruso for Derik Queen, because Harris is gone:
  - +0.035 cats/week; title 25.2% (+0.3), inside sampling error.
  - In the IL-return world it is −0.3.
  - The scan cannot rank it over Harris (−0.5 to +0.3).
  - The decision card's top pair holds in 3 of 4 weekly_availability settings.
- **Hold check:** Derik Queen hasn't played since the add, so there is nothing to judge yet.
- **Title.** 24.9% ± 0.6, up from 20.5% (+4.4, outside the ±0.8 band). Title watch lists three roster changes but doesn't split the move between them:
  - Doncic to IL on Snowtime;
  - ROOKS' four moves;
  - your Queen-for-Harris swap.

  If IL players return on ESPN's dates, ≈26.6%. Playoffs 99.9%. Bands from the 2026-12-21 sweep (3 days old):
  - TEAM_WEEK_SHOCK is FRAGILE: +4.9 / +3.2 / −1.6.
  - weekly_availability is FRAGILE: −0.1 / +0.0 / −3.2 / +2.0.
  - ROOM_RULE_ON is SENSITIVE: +1.9 (rule off).
- **Movers and unpooled.** 313 lines moved (season_lines_2026-12-24.json); 146 unpooled players with games, 4 of them rostered (the four above).

**Decisions for David** (options, recommended first)
1. **Streaming pickup (Robert Williams III for Collin Gillespie, this week only):**
   1. (Recommended) Add Williams before his first game on 12-25 and drop Gillespie. Gillespie is O with 1 game left, so the pickup costs nothing this week. The likely gain is +0.12 categories (+0.24 promised); the record doesn't split it by category. Playbook §3: adds are "streaming for games, mostly", and the pickup still leaves 2 adds for the weekend. The cost: the card prices keeping Williams over Gillespie at −0.18 categories a week, so it is a this-week-only stream.
   2. Hold the add. Gillespie stays (−1.61 per game on the board) and 3 adds stay open for the weekend.
2. **Caruso (for Derik Queen):**
   1. (Recommended) Don't claim yet. +0.3 is inside sampling error, it turns negative if IL players return, and he is still O. Re-check on 12-25 once he is off the tag.
   2. Claim him now for Queen.
3. **Games-left gap (16 in the kit vs 11 on Yahoo):**
   1. (Recommended) Have a session with the owner present trace it in week_matchup's games count before the next stream decision rests on it.
   2. Leave it. The pickup decision above doesn't rest on it, but the projected totals do.

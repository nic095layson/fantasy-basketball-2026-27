# The week card counts the undated NBA Cup games (2026-12-02)

Pull window: 2026-12-02 → 2026-12-02 (no pull: kit main 0f8bc0d, the records branch season/daily at a5ee626c and its 2026-12-02 morning records, read only).

**Owner's request, verbatim (2026-12-02).** Card pick "Fix Cup-games count now (Recommended)", after the confidence report named the week card's missing NBA Cup games as a defect.

**Method up front.** Stated to the owner before the change: red-first tests, then the change in the week card's remaining-games step only. The count is read from the schedule's own per-week file (`report/schedule/games-per-week-2026-27.csv`, column `undated_knockout`: 2 per team), inside the knockout window 2026-12-04 to 2026-12-11.

**Verdict. The week card now counts each team's two undated Cup games. On the 2026-12-02 records the week-7 card moves from 7-2 to 4-5: 21 and 23 remaining starts become 41 and 43, the chance of 5+ categories goes from 82% to 59%, expected categories from 5.63 to 4.82.**

Runner impact: code-only (the morning and afternoon week card read the change; no step, record or prompt changes).

Pool rows touched: none

## 1. The rule

| Case | What the card adds |
|---|---|
| The whole window still ahead | 2 games per team, on the last remaining window days |
| Part of the window already played | the share still ahead, rounded (4 of 8 days left: 1 game) |
| Dated games appear in the window later | only the games still missing (no double count) |
| A day outside the window | nothing |

Tests (`scripts/test_week_matchup.py`, class `CupUndated`) written first: 5 errors before the change, 5 pass after; the week card's whole test file passes (271 tests).

## 2. The 2026-12-02 card, before and after

| | Before (the morning record) | After (this change, same inputs) |
|---|---|---|
| Projected | 7-2 | 4-5 |
| Expected categories | 5.63 | 4.82 |
| Chance of 5+ | 82% | 59% |
| Remaining starts, mine / opponent | 21 / 23 | 41 / 43 |

After, by category: FG% 0.77, FT% 0.78, 3PTM 0.49, PTS 0.76, REB 0.44, AST 0.53, ST 0.29, BLK 0.29, TO 0.46.

## 3. Bounds

- INFERENCE: placing every team's games on the same last window days lets the ten-slot daily fill bench a deep roster's extra players on those days; the real dates spread the games, so the counted starts are a little low for both sides.
- Out of scope by design: the season simulator's schedule (it also reads dated games only); the title share is not touched by this change.
- In scope and unverified: the opponent's IL returns inside the window rest on ESPN's dates.

## 4. Next steps (owner decisions)

1. Merge on the owner's word; the next morning run's card counts the Cup games.
2. Hold.

## 5. Provenance

Session of 2026-12-02 (session model B, continuing the Main session; branch `claude/cup-games-count`). Re-verify: `python3 -m unittest scripts.test_week_matchup.CupUndated`.

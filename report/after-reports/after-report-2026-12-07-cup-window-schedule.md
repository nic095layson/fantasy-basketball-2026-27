# The schedule now holds the NBA Cup window's dated games (2026-12-07)

Pull window: 2026-12-07 → 2026-12-07 (pull: Basketball-Reference's seven 2026-27 month pages, fetched live by `report/schedule/build_schedule.py` on 2026-12-07; kit main ee740e5; the records branch season/daily at 3ef0dbf9, read only).

**Owner's request, verbatim (2026-12-07).** Card pick "Cup-window schedule fix", on the week-8 build list ("Read the real games of 12-04 to 12-11 from ESPN's scoreboard into the schedule (week 7 only)").

**Method up front.** Stated to the owner before the change: a red-first test that every team has at least two dated games in 2026-12-04 to 2026-12-11, then a live rebuild of the schedule from Basketball-Reference (the builder's own source, not ESPN's scoreboard), keeping only the rows inside the window; any change outside it is flagged, not applied.

**Verdict. `games-2026-27.csv` gains the window's 30 dated games, two for every team (EVIDENCE: the rebuild, 30 rows on 12-04 to 12-10, per-team count 2 for all 30 teams). Every reader of the dated schedule (the brief's today column, games left, the week card) now sees them. The undated-games count of 2026-12-02 adds only missing games, so it now adds none (no double count).**

Runner impact: code-only (data only: the morning and afternoon runs read the schedule file; no step, record or prompt changes).

Pool rows touched: none

## 1. What changed

| File | Before | After |
|---|---|---|
| `report/schedule/games-2026-27.csv` | 0 games on 2026-12-04 to 2026-12-11 | 30 games (12-04: 2, 12-05: 2, 12-06: 7, 12-07: 4, 12-08: 2, 12-10: 13); notes "NBA Cup" or blank |
| `report/schedule/games-per-week-2026-27.csv` (re-bucketed, `--games`, no fetch) | w7 2 or 3, dated total 80 | w7 4 or 5, dated total 82; back-to-back totals +1 for the teams whose window game sits beside another; `undated_knockout` still 2 |
| `scripts/test_schedule.py` | — | class `CupWindowGames`: 1 test, failed before (every team short), passes after |

Full suite: 1,359 tests OK (2 skipped). The week card's tests (`test_week_matchup.py`) pass unchanged.

## 2. Flagged, not applied

The live rebuild also moved two games outside the window: IND at ATL and TOR at SAS from 2026-12-03 to 2026-12-02 (Basketball-Reference as fetched 2026-12-07). Both are in week 7 and already played; the Pacers' 12-02 game at Atlanta matches the reporting on Haliburton's return (12-01 at Cleveland, then Atlanta the next night). Left out of this change by the plan's rule; a one-line follow-up if the owner wants it.

## 3. Bounds

Out of scope by design: ESPN's scoreboard (the card's wording) was not used; Basketball-Reference is the schedule's existing source. No line, constant or simulation changed.

In scope and unverified: the 12-10 count of 13 games was not cross-checked against a second source (NOT-ATTEMPTED; not load-bearing for the per-team count of 2, which the NBA Cup FAQ also states).

## 4. Next steps (owner decisions)

1. Merge this pull request on your word.
2. Apply the two 12-02 date moves as a follow-up, or leave them (past games; they affect only the record of who played when).

## 5. Provenance

Session of 2026-12-07 (session model A, continuing the Main session; branch `claude/cup-window-schedule`). Re-verify: `python3 -m unittest scripts.test_schedule`; `awk -F, '$1>="2026-12-04" && $1<="2026-12-11"' report/schedule/games-2026-27.csv | wc -l` (expect 30).

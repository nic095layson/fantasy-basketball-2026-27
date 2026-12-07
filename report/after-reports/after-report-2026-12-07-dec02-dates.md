# Two played games move to their real date, 2026-12-02 (2026-12-07)

Pull window: 2026-12-07 → 2026-12-07 (no new pull; games of 2026-12-02 and 2026-12-03 read from the records branch season/daily at a984f128, read only — its box-score files data/actuals/2026-12-02.json and 2026-12-03.json, fetched 2026-12-03 and 2026-12-04 from ESPN and Basketball-Reference; kit main 61fd1eb0).

**Owner's request, verbatim (2026-12-07).** Card pick "Fix in a new PR (Recommended)" on the question "IND@ATL and TOR@SAS are dated 12-03 in the schedule but were played 12-02. Fix them?"

**Method up front.** Stated to the owner before the change: a test first that both games carry 2026-12-02 and not 2026-12-03 (fails before, passes after); the evidence is the day's box-score record, not a new fetch; games-per-week re-bucketed from the corrected file with build_schedule.py --games (no fetch).

**Verdict. IND at ATL and TOR at SAS now carry 2026-12-02 (EVIDENCE: data/actuals/2026-12-02.json on season/daily lists Basketball-Reference pages /boxscores/202612020ATL.html and /boxscores/202612020SAS.html, 11 ESPN events; data/actuals/2026-12-03.json lists only WAS@MIA, CLE@CHI, UTA@POR, which the schedule's 12-03 rows now match). Weekly game counts are unchanged (both days are in Yahoo week 7); back-to-back totals move by one for three teams.**

Runner impact: code-only (data only: the morning and afternoon runs read the schedule file; no step, record or prompt changes).

Pool rows touched: none

## 1. What changed

| File | Before | After |
|---|---|---|
| `report/schedule/games-2026-27.csv` | IND,ATL and TOR,SAS on 2026-12-03 | both on 2026-12-02 (12-02: 11 games, 12-03: 3), date order kept, CRLF endings kept |
| `report/schedule/games-per-week-2026-27.csv` (re-bucketed, `--games`, no fetch) | b2b_total IND 15, TOR 15, SAS 14 | IND 16, TOR 16, SAS 13; every weekly count and every other team unchanged |
| `scripts/test_schedule.py` | — | class `Dec02Dates`: 1 test, failed before, passes after |

## 2. Bounds

Out of scope by design: no other date in the schedule was audited against the box-score records; no line, constant or simulation changed.

In scope and unverified: none.

## 3. Next steps (owner decisions)

1. Merge this pull request on your word.

## 4. Provenance

Session of 2026-12-07 (session model A, Main session; branch `claude/dec02-dates`). Re-verify: `python3 -m unittest scripts.test_schedule.Dec02Dates`; `grep -c '^2026-12-02' report/schedule/games-2026-27.csv` (expect 11).

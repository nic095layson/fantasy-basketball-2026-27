# The decision scorecard counts distinct calls too (2026-12-07)

Pull window: 2026-12-07 → 2026-12-07 (no pull: kit main ee740e5, the records branch season/daily at 3ef0dbf9, its `report/decisions/grades.jsonl` read only).

**Owner's request, verbatim (2026-12-07).** Card pick "Count distinct calls (Recommended)", after the week-8 assessment found the brief repeated one call (add Bobby Portis) on six mornings and the scorecard counted each morning as a graded call.

**Method up front.** Stated to the owner before the change: red-first tests, then one more line in the scorecard's tally: one row per distinct call, graded by its latest final row. The per-day line and every recommendation row stay as they were. A call is the same add and the same drop (the card's figures, 14 calls, were counted that way; the card's wording said "distinct add", which would merge different drops: noted here, not a different count on today's ledger for Portis, who is 4 distinct calls by drop).

**Verdict. On today's ledger (19 graded rows) the distinct line reads 14 calls: KIT RIGHT 6, KIT WRONG 5, TOO CLOSE 3, beside the per-day 19: 8 / 7 / 4 (EVIDENCE: `distinct_line` run on `grades.jsonl` of season/daily 3ef0dbf9). The 6 Portis mornings become 4 distinct calls (four different drops), all KIT WRONG.**

Runner impact: code-only (the morning run's decision-grade step writes one more tally line; no step, record or prompt changes).

Pool rows touched: none

## 1. Tests

`scripts/test_decision_log.py`, class `DistinctCalls` (2): failed before the change, pass after. Full suite OK (2 skipped).

## 2. Bounds

Out of scope by design: the owner-versus-kit columns stay per row (the distinct line prints "-" there); a damper on a once-declined pick was offered and not picked.

## 3. Next steps (owner decisions)

1. Merge this pull request on your word; the next morning run writes the new line.

## 4. Provenance

Session of 2026-12-07 (session model A, continuing the Main session; branch `claude/scorecard-distinct`). Re-verify: `python3 -m unittest scripts.test_decision_log.DistinctCalls`.

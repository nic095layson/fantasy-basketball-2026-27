# A gate that fails any PR conflicting with the records branch (2026-12-10)

Pull window: 2026-12-10 → 2026-12-10 (no pull: kit main d7da4cb1, records branch season/daily at a7e497ee, read only).

**Owner's request (2026-12-10).** Card pick on the system robustness report's second decision: "Add gates.py check (Recommended)": a mechanical check, run with the gates, that a PR's head merges into `season/daily` with no conflict.

**Method up front.** Stated to the owner before the build: a new `scripts/records_merge_check.py` that fetches `origin/season/daily` and runs `git merge-tree --write-tree` against HEAD; PASS only on a clean merge; a conflict, a missing branch or a git error is a FAIL, never a skip; wired as a default gate on every `gates.py --report` run; red-first tests on throwaway repositories; landing on a Monday (RULES.md rule 12).

**Verdict. Every gated report now fails when its head would conflict with the records branch. Replayed on the real 12-07 incident (main after #311 at ee740e59 against season/daily's 12-07 morning commit 3ef0dbf9), the check reads `RECORDS MERGE: FAIL … in report/corrections-log.md` and exits 1; on tonight's main it reads PASS (EVIDENCE: the two runs below).**

Runner impact: none (the Runner does not run `gates.py`; its morning and afternoon steps are unchanged).

Pool rows touched: none

## 1. Why

`report/corrections-log.md`, row 2026-12-07: #311 appended rows to the corrections log while season/daily held its own row at the end of the same table. Every Runner merge of `origin/main` conflicted; the 12-07 afternoon check stopped at its merge step (no afternoon record, no deck refresh) and the 12-08 morning landed at 15:25Z instead of about 12:49Z. The row's rule ("run `git merge-tree` before merging") was written down; nothing enforced it. The robustness report of 2026-12-10 (finding F3) graded this HIGHLY RECOMMEND.

## 2. Tests and checks

- `scripts/test_records_merge_check.py` (new, 5 tests): a head touching other files passes; a head appending to the records table fails and names the file; a missing records branch fails rather than skips; the CLI exits 1 on a conflict and 0 when clean; `gates.default_gates()` carries the gate. Red before the change (`ModuleNotFoundError: records_merge_check`), green after.
- Known answer, the 12-07 incident: `records_merge_check.py --ref 3ef0dbf9 --no-fetch` in a worktree at ee740e59 → `RECORDS MERGE: FAIL — HEAD ee740e59 conflicts with 3ef0dbf9 in report/corrections-log.md`, exit 1.
- Tonight: `records_merge_check.py` on main d7da4cb1 → `RECORDS MERGE: PASS … origin/season/daily (a7e497ee)`.
- Full suite and gates: see the PR body.

## 3. Bounds

Out of scope by design: the Runner's prompts (they already stop on a merge conflict); OPEN.md.
In scope, a limit by construction: the check is a snapshot at gating time. season/daily moves every morning, so a PR gated days before its merge can pass here and still conflict later; the merge routine already re-gates on the merged tree before merging, which re-runs this check.

## 4. Next steps (owner decisions)

1. Merge this pull request on your word, on a Monday after the morning run (rule 12).

## 5. Provenance

Session of 2026-12-10 (session model A, continuing the Main session; branch `claude/new-session-koi1jp`). Re-verify: `python3 scripts/test_records_merge_check.py`; `python3 scripts/records_merge_check.py`.

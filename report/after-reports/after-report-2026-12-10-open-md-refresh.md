# OPEN.md: the validation findings the council chose to keep, listed (2026-12-10)

Pull window: 2026-12-10 → 2026-12-10 (no pull: kit main d1ec1397, read only).

**Owner's request (2026-12-10).** On the system-validation report's "other fixes" decision: "Have council convene and deliberate, proceed with their decision." The council (4–1) voted to refresh OPEN.md with the findings it chose not to build.

**Method up front.** Stated to the owner before the edit: add rows only; OPEN.md's own rule says an item leaves only by an owner decision or a settling record, so no existing row is closed or rewritten.

**Verdict. OPEN.md gains a "Kept, not acted on" section of six rows: V-F6 (data growth, re-measure at the All-Star break), V-F7 (main behind season/daily), V-F9 (`lineup_check.py` unused), V-F10 (two unread dated records), V-F11 (six disabled tasks) and V-OLD (the pre-season rows that need the owner's review) (EVIDENCE: `git diff OPEN.md` on this branch, 13 lines added, none removed).**

Runner impact: none (a document; nothing the Runner runs or reads changes).

Pool rows touched: none

## 1. Bounds

Out of scope by design: closing or re-dating any existing row (the owner's call, V-OLD); acting on any of the six items.

## 2. Next steps (owner decisions)

1. Merge this pull request on your word.
2. When convenient, review V-OLD: close, keep or re-date each pre-season row.

## 3. Provenance

Session of 2026-12-10 (session model A, continuing the Main session; branch `claude/open-md-refresh`). Re-verify: `git diff origin/main -- OPEN.md`.

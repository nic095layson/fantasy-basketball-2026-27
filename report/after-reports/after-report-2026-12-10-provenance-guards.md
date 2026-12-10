# Two provenance guards: the brief refuses preseason lines in season, the fingerprint refuses a shallow guess (2026-12-10)

Pull window: 2026-12-10 → 2026-12-10 (no pull: kit main d1ec1397, deck main 4fcd92b, read only).

**Owner's request (2026-12-10).** On the system-validation report's "other fixes" decision: "Have council convene and deliberate, proceed with their decision." The council (4–1) voted to build loud guards for F4 and F2 in one draft PR, refresh OPEN.md in another, and build nothing for F6, F7, F9, F10 or F11.

**Method up front.** Stated to the owner before the build: red-first tests, then the two guards, full suite and gates.

**Verdict. (F4) `daily_brief.py` run without SEASON_POOL while `data/season/pool_season.csv` exists now stops with `DAILY BRIEF: HALT` and names the fix, instead of quietly playing the preseason v69 lines; `--preseason-lines` runs it on them on purpose. (F2) `run_attacks.engine_commit` now answers "" (the brief prints "deck engine not readable") when the commit it would name is a shallow clone's boundary commit, instead of naming that commit as the last engine change (EVIDENCE: a one-commit clone of the deck reads '' and the full checkout reads ecb60cb, this session; `env -u SEASON_POOL python3 scripts/daily_brief.py --date 2026-12-10` printed the HALT line and exited 2).**

Runner impact: code-only (the morning run sets SEASON_POOL for the brief, so the brief runs as before; the Runner's deck clone is one commit deep, so its brief's method line will read "deck engine not readable" instead of the wrong 3551a15; no step, record or prompt changes).

Pool rows touched: none

## 1. Tests

`scripts/test_daily_brief.py` class `PreseasonGuard` (2) and `scripts/test_redteam_attacks.py` `EngineFingerprint.test_a_one_commit_clone_reads_unknown_not_its_oldest_commit` (1): three failed before the change, pass after. `python3 scripts/redteam/run_attacks.py --check` on the full deck checkout: PASS, 11 CURRENT, engine files last changed ecb60cb. Full suite: 1,367 tests OK (2 skipped).

## 2. Bounds

Out of scope by design: deepening the Runner's deck clone (it would make the fingerprint readable there; it changes the Runner's setup, so it is the owner's call and paste); `il_return.py`, which the morning run also gives SEASON_POOL, gets no guard here (F4 named the brief). Not built, on the council's verdict: F6 (data growth; re-measure at the All-Star break), F7 (main behind season/daily; a merge only the owner orders), F9/F10/F11 (unused script, unread files, disabled tasks; kept, listed in OPEN.md).

## 3. Next steps (owner decisions)

1. Merge this pull request on your word.
2. Optional: have the Runner clone the deck with full history so its method line names the engine (paste text on request).

## 4. Provenance

Session of 2026-12-10 (session model A, continuing the Main session; branch `claude/provenance-guards`). Re-verify: `python3 -m unittest scripts.test_daily_brief.PreseasonGuard scripts.test_redteam_attacks.EngineFingerprint`.

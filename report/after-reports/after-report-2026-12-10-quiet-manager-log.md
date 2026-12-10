# The frozen manager-log step leaves the morning run (2026-12-10)

Pull window: 2026-12-10 → 2026-12-10 (no pull: kit main d1ec1397, read only).

**Owner's request (2026-12-10).** Card pick on the system-validation report's decision D1: "Quiet step, then watch (Recommended)": stop `morning.py` running the frozen manager-log step, then turn the morning watchdog back on after the merge.

**Method up front.** Stated to the owner before the change: red-first tests, then remove the step from `morning.py` and the "manager-log day" requirement from `run_watch.py`, full suite and gates.

**Verdict. The morning sequence no longer runs `manager_log.py` (23 steps on a fetch run instead of 24), and the watchdog no longer requires `data/managers/day_<yesterday>.json`, so the daily false ALERT it raised since the 12-08 freeze goes away (EVIDENCE: `scripts/test_morning.py` ManagerLog and `scripts/test_run_watch.py` MissingDays, red before, green after).**

Runner impact: code-only (one morning step fewer: the manager-log step, non-fatal, which HALTed every morning since the owner froze `get_transactions` on 2026-12-08); no prompt or record changes. The moves on record (`data/managers/transactions.json`, last written 12-07) stand as they are; the daily brief and the deck keep reading them.

Pool rows touched: none

## 1. Tests

`scripts/test_morning.py`: the step-order list and indices lose "manager log"; the `--since` readers are now "league live" and "matchup live" only; class `ManagerLog` now asserts no manager-log step on fetch or no-fetch runs. `scripts/test_run_watch.py`: a morning with yesterday's box scores and no manager-log day reads PASS. Five failures before the change, none after. Full suite: 1,364 tests OK (2 skipped).

## 2. Bounds

Out of scope by design: `manager_log.py` itself and its records are kept (restoring the step means un-freezing the Runner's `get_transactions` call first, as the comment in `morning.py` says); the Runner's prompt line about labelling the manager-log HALT becomes moot, and changing it is the owner's paste, not this PR.

## 3. Next steps (owner decisions)

1. Merge this pull request on your word; the next morning run has 23 steps.
2. After the merge, the session turns the morning watchdog (scheduled task, disabled since 11-26 by the server for usage credits) back on, per your pick.

## 4. Provenance

Session of 2026-12-10 (session model A, continuing the Main session; branch `claude/morning-quiet-manager-log`). Re-verify: `python3 -m unittest scripts.test_morning scripts.test_run_watch`.

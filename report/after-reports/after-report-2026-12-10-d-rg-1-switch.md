# D-RG-1: the weekly forecast switches to each NBA team's real games (2026-12-10)

Pull window: 2026-12-10 → 2026-12-10 (no pull: kit main d1ec1397; the records branch season/daily read only for which weeks are recorded).

**Owner's request (2026-12-10).** Card pick on the system-validation report's forecast decision: "Switch now (Recommended)". The real-games league forecast replaces the flat one, built in its own PR.

**Method up front.** Stated to the owner before the build: red-first tests; the owner's weekly forecast (`weekly_preview.preview`) runs on real games and records its method, with the flat 3.5 forecast kept beside it as a shadow; both league ledgers keep recording; the accuracy card and the deck name real games as primary; landing day Monday 2026-12-14 (RULES.md rule 12: the change stops the weekly forecast using the registered constant GAMES_PER_WEEK).

**Verdict. The owner's weekly P(win) is made on each NBA team's real games in the week (row field `method: "real games"`), with the flat forecast in the row's `shadow`; the league ledgers are unchanged and still both written; the accuracy card's league columns read "real games, primary" then "flat 3.5, shadow", and the deck's note says the rule was met over weeks 3-6 and switched on the owner's word (EVIDENCE: `test_weekly_preview.ForecastSwitch` (3) and `test_accuracy_week.ForecastSwitchCard` (1), red before, green after; the D-RG-1 evidence is the 12-10 validation report's league Brier table: real games .191/.163/.144/.281 against flat .222/.217/.162/.297 in weeks 3-6).**

Runner impact: code-only (the morning "next week forecasts" step records the owner's row on real games once this lands, with one extra flat shadow simulation of the owner's matchup beside it (2 seeds × 10,000 weeks); no step, prompt or record file changes).

Pool rows touched: none

## 1. What it does to the numbers

The switch moves the forecast where the schedule is uneven. A check on kit main's data (rosters as of 2026-10-20, so not today's lineup): week 9 (2026-12-21 to 12-27) reads P(win) 0.299 on real games against 0.575 flat, because that roster has 41 player-games that week against the opponent's 47 (Durant's Houston and the Boston players play twice). Today's rosters will give a different figure; the direction of the effect is the point. The title share is not touched: the season simulator is a separate model and still runs on GAMES_PER_WEEK.

## 2. Tests

`scripts/test_weekly_preview.py` class `ForecastSwitch` (3: real games by default with a flat shadow; flat on request with no shadow; the two methods give different means) and `scripts/test_accuracy_week.py` class `ForecastSwitchCard` (1): four failed before the change, pass after. Two deck tests pinned the old plain-language sentence ("only on your OK") and were updated to the new one. Full suite: 1,368 tests OK (2 skipped).

## 3. Bounds

Out of scope by design: the season simulator and the title share (still flat GAMES_PER_WEEK); the structural band on the weekly preview runs on the primary method and skips the shadow (its GAMES_PER_WEEK variant was never in the band; the band moves weekly_availability and TEAM_WEEK_SHOCK). Weeks already recorded (1-8) are never rewritten; the owner's ledger mixes methods from the switch on, and each new row names its method.

## 4. Next steps (owner decisions)

1. Merge on your word. Landing day named: Monday 2026-12-14, after that morning's run. Merged then, week 9 (recorded that morning) stays flat and week 10 is the first on real games; merged before Monday's run, week 9 is the first.

## 5. Provenance

Session of 2026-12-10 (session model A, continuing the Main session; branch `claude/d-rg-1-switch`). Re-verify: `python3 -m unittest scripts.test_weekly_preview.ForecastSwitch scripts.test_accuracy_week.ForecastSwitchCard`.

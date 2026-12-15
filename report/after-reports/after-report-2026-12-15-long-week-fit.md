# The Monday shock fit scales a two-week matchup to its real game count (2026-12-15)

Pull window: 2026-12-15 → 2026-12-15 (no pull: kit main ae0642f5, records branch season/daily 69de01fe, deck main 4fcd92b4, read only).

**Owner's request (2026-12-15).** On D-W7-1, card pick "Fix the fit code (Recommended)": scale a long week's expectation to its real length, test first, landing on a Monday. Then, on the length rule, card pick "Games ratio, long weeks (Recommended)".

**Method up front.** Stated to the owner before the build, with the measurement that chose the rule (weeks 1-7 on season/daily 69de01fe): calendar days/7 on long weeks gives 0.1507 (week 7 then reads 0.83 of its expectation, too low: the Cup window had few games); the games ratio on long weeks gives 0.1191; the games ratio on every week gives 0.1044 but also strips the normal schedule swings the shock is meant to carry. Red-first tests, then the change, the full suite, the gates.

**Verdict. `scripts/fit_constants.py` now scores a Yahoo matchup longer than 7 days against the one-week model's mu and var scaled by L = the week's NBA team-games over the mean team-games of the fit's own 7-day weeks, both counted from the box-score files' game lists. Week 7 (2026-11-30 to 12-13, 14 days): 148 team-games against a 7-day mean of 101.2 (weeks 2-6), L = 1.4625. On the records the fit through week 7 reads 0.1191 ± 0.0105 (level-relative 0.1077, live 0.11) instead of 0.2319; through week 6 it is unchanged, 0.1232 ± 0.0111 (EVIDENCE: `python3 scripts/fit_constants.py --week 7` and `--week 6` in a scratch worktree of season/daily 69de01fe, this session). A long week whose L cannot be measured is left out of the fit with a note, never fitted unscaled. Each record carries `long_weeks` (days, team-games, the 7-day mean, L).**

Runner impact: code-only. This merges on Monday 2026-12-21 after that morning's grading, so the 12-21 morning run still writes `fit_week8.json` on the old method (its shock will read high again, because week 7 is in it unscaled). The first fit on the new method is `fit_week9.json`, written by the morning run of Monday 2026-12-28: its FIT line should read a shock near 0.12, and the record's `long_weeks` names week 7 with L about 1.46. (Corrected before the merge: an earlier version of this line named `fit_week8`; corrections-log row 2026-12-15.) Records already written (`fit_week1..7.json`) are never rewritten, so `report/fits.md` keeps the 0.2319 row for week 7. Week 17 (2027-02-15 to 02-28, 14 days) is handled the same way when it is fitted. No step, record name or prompt changes.

Pool rows touched: none

## 1. Tests

`scripts/test_fit_constants.py` class `LongWeeks` (6): all six failed on the old `fit_constants.py` (errors=6) and pass on the new one, with the same test file. They check that only a week longer than 7 days is scaled, by its games over the 7-day mean; that an unmeasurable long week is left out with a note; that scaling puts a long week on the normal weeks' level and divides the model term by L; that a synthetic long week inflates the shock unscaled (above 0.2) and not scaled (within 0.04 of a true 0.10); that the week lengths come from the kit calendar (week 1 six days, weeks 7 and 17 fourteen); that the record carries `long_weeks`. Full suite: 1,405 tests OK (2 skipped).

## 2. Bounds

Out of scope by design: the live `TEAM_WEEK_SHOCK` (0.11) is not touched; fits propose only. The simulator still plays week 7 and week 17 as one-week matchups (D-S1-2, unchanged). The availability fit is not changed: it measures a share of a team's games, which does not depend on the week's length (not tested here). Week 1 (6 days) is not scaled: the owner's pick was for long weeks.

In scope and unverified: the 7-day mean counts the box-score game lists; a box-score day lost to a failed pull would lower a week's count (NOT-ATTEMPTED as a separate check; the game-list count equals the count of teams with a box line in every week 1-8, this session).

## 3. Next steps (owner decisions)

1. Merge this pull request on your word, on Monday 2026-12-21 after that morning's grading (RULES.md rule 12).
2. D-S1-2 stays open: model weeks 7 and 17 as double length in the simulator itself.

## 4. Provenance

Session of 2026-12-15 (session model A, the new MAIN session; branch `claude/blissful-wozniak-761ddf`). Re-verify: `python3 -m unittest scripts.test_fit_constants.LongWeeks`; on a season/daily checkout, `python3 scripts/fit_constants.py --week 7 --out-dir <scratch>`.

# A usage-share candidate line, graded beside the live line on points (owner's cards, 2026-12-21)

Pull window: 2026-12-21 → 2026-12-21 (two fetches from Basketball-Reference: the 2026-27 advanced table, read once for the known-answer check and not kept, and the 2025-26 advanced table, parsed to `data/reference/usage_prior_2025-26.csv` with its manifest; else no pull: kit main 22ec4c75 and the records at 1fb194ee on season/daily, read only).

**Method up front.** The owner asked whether the kit could read hoopsjunkie.io's advanced stats. The host was added to the environment on his approval card, and the site answered with a "Checking your browser" bot challenge (HTTP 403). The kit does not work around that check. His cards: "Basketball-Reference (Recommended)" as the source, then, after asking what advanced stats in the projections would add and whether to build now, "Shadow candidate now (Recommended)" and "Match minutes line (Recommended)" for the two constants. The plan and parameters were stated to him before the build: the 2025-26 season as the prior because it is the last complete one; the 2026-27 box scores through each grading Sunday; first graded week 9 (2026-12-28).

**Verdict: built and run on the 12-20 records. `scripts/usage_line.py` writes a third candidate line (`pool_season_usg.csv`) in which only points move: the live points times a recent-usage forecast over the usage the blend already implies. Nothing on the board, in the brief or in the simulator reads it. The Sunday step snapshots it, and the Monday accuracy card grades it on points beside the in-season line under the pre-committed D-US-1 rule.**

Pool rows touched: none

Runner impact: code-only. The morning run gains one non-fatal step, "usage line", after the threes line (24 steps, was 23). No prompt edit.

## 1. The known-answer check (before the build)

The kit's usage formula (`form_board.usage`: possessions used = FGA + 0.44 FTA + TOV, over the team's possessions in his minutes) against Basketball-Reference's 2026-27 USG%, on the box scores through 2026-12-20 (season/daily 1fb194ee), players with 300+ minutes. Name matches: 264. Within 1 point: 263 of 264 (99.6%). Median gap: 0.2. Mean gap: +0.13. Largest gap: Caleb Wilson, 27.0 against 28.2. 29 players with 300+ minutes did not match by exact name and were not checked. The plan's branch rule was "if the kit's usage does not match BBR, stop"; it matched.

## 2. The line on the 12-20 records

340 players: 312 scaled, 28 unscaled (no 2025-26 USG% on 250+ minutes, mostly rookies: AJ Dybantsa, Cameron Boozer, Darryn Peterson and others). Candidate points 0.5+ above the live line for 42 players, 0.5+ below for 43. Largest moves: Cedric Coward 17.4 → 20.2 (recent usage 30.1, 2025-26 21.5), Jalen Suggs 13.5 → 15.6, Anthony Edwards 29.8 → 31.4, Austin Reaves 25.6 → 27.1, Cam Spencer 14.2 → 15.6, Aaron Gordon 11.4 → 10.1.

## 3. Constants

| constant | value | basis | status |
|---|---|---|---|
| HALF_LIFE | 5.0 games | owner card "Match minutes line (Recommended)", the minutes line's value | uncalibrated, D-US-1 |
| PRIOR_GAMES | 3.0 games | owner card, the minutes line's value | uncalibrated, D-US-1 |
| MIN_PRIOR_MP | 250 minutes | hand-set, not on the owner's card: a 2025-26 usage on fewer minutes is too noisy to anchor on | uncalibrated, D-US-1 |

## 4. Tests

Red first: `test_usage_line.py` failed with the module missing (1 error), then 11 tests passed. The wiring tests failed before the wiring (4 failures, 1 error) and passed after: `test_accuracy_week.UsageCandidate` (2), `test_weekly_preview` (the usage snapshot), `test_morning` (the step order). `check_constants.py` read FAIL with the three constants unregistered, then PASS at 57 = 57.

## 5. Bounds

Out of scope by design: rebounds, assists and the percentages (only points move); the board, the brief and the odds (nothing reads the candidate); hoopsjunkie.io (not read, see the method).

In scope and unverified: whether the candidate beats the live line. That is what the weekly grades measure, from week 9 (NOT-ATTEMPTED until then, by design). The 28 unscaled players, rookies above all, get no usage signal; a rookie prior (this season's own early usage) is not built.

## 6. Next steps (owner decisions)

1. Merge on your word; the next morning run writes the candidate and the 12-27 Sunday step snapshots it for week 9.
2. D-US-1: the candidate replaces nothing until its MAE on points beats the in-season line's in 3 of 4 consecutive graded weeks, and then only on your word.
3. MIN_PRIOR_MP (250 minutes) was set without a card; say if you want another value.

## 7. Provenance

Session model A, MAIN session, 2026-12-21. Sources: https://www.basketball-reference.com/leagues/NBA_2027_advanced.html and https://www.basketball-reference.com/leagues/NBA_2026_advanced.html, both fetched 2026-12-21 (the second pinned with its sha256 in `data/reference/usage_prior_2025-26.manifest.json`).

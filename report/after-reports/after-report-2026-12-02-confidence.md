# Confidence by layer after week 6 (2026-12-02)

Pull window: 2026-11-24 → 2026-12-02 (no pull: kit main 0f8bc0d, deck main 4fcd92b, the records branch season/daily at a5ee626c read only; no new simulation for this report).

**Owner's request, verbatim (2026-12-02).** "Please provide updated confidence report", then "File it as a report. Do you see an upward or downward trajectory of our %'s? Can anything be done today to strengthen, or hold?"

**Method up front.** Stated to the owner before the checks: the baseline is `after-report-2026-11-23-confidence.md`, with the same layers and scoring. Each score is a judgment anchored on the evidence beside it; only the evidence column is measured. Week 6 is the newly graded week. Checks re-run today on kit main with the deck at 4fcd92b: standing attacks and the constants registry. Hook parity was not re-checked (did not check).

**Verdict. Machinery holds at about 94% and governance at 95%. The forecasts slip to about 61.5% (from 62.8%): the player lines and the daily card held, the waiver advice and the league-wide weekly forecasts lost ground, and a new defect was found (the week card leaves out each team's two undated NBA Cup games).**

Runner impact: none.

Pool rows touched: none

## 1. Machinery

| Layer | 11-23 | 12-02 | EVIDENCE |
|---|---|---|---|
| Engine math | 98% | **98%** | `run_attacks.py --check`: 11 attacks CURRENT on engine 4fcd92b; `check_constants.py`: 54 registered = 54 live |
| Data pulls and records | 95% | **95%** | mornings 11-24 to 12-02 all PASS in their records; on 12-01 a Yahoo roster call timed out and the run fell back to FantasyBot rosters as designed |
| Roster and injury status | 95% | **95%** | the afternoon status refresh of 11-30 caught the opponent's same-day absences (Wembanyama, George) and moved the week card the same evening |
| Process and integrity | 93% | **92%** | 3 corrections-log rows of 11-25 to 11-27 (#308); the stop gate caught one merge made before its plan was shown (11-30); a session's trade script left the owner one player short in one arm (12-01), caught and fixed before the figure was reported |
| The deck page | 91% | **91%** | published morning and afternoon (version 120 on 12-01) |

Machinery, simple mean of five layers: **94.2%** (11-23: 94.4%).

## 2. Governance

| Item | Status | EVIDENCE |
|---|---|---|
| Merge law | PASS | #306 and #308 merged on the owner's own word, each pinned to its head; the merge hook refused two attempts without that word (11-24) |
| Hook copies | not re-checked | did not check this time |
| Score | **95%** | unchanged |

## 3. Forecasts (week 6 graded)

| Layer | 11-23 | 12-02 | EVIDENCE |
|---|---|---|---|
| Player lines | 80% | **79%** | `accuracy.json` week 6, in-season line, 241 players: points bias +2.7% (wk 5 +0.9%), MAE 3.13 (best so far), rank correlation 0.81; steals +9.3% (wk 5 +2.6%), blocks +12.4%, turnovers +5.7% |
| Injury and availability discounts | 50% | **50%** | `report/fits.md` through week 6: risk tier 0.733 ± 0.026 (n 658) against deck 0.78, simulator 0.81, kit board 0.90; the gap has held for five weeks |
| Daily lineup card | 87% | **88%** | `calibration_daily.json`: skill positive in all 6 weeks; week 6 Brier 0.202 against a baseline of 0.329 (+0.128) |
| Weekly matchup forecast | 65% | **62%** | owner's matchups, pre-week P(win) weeks 1-6: 0.61 L, 0.58 W, 0.85 W, 0.41 L, 0.76 W, 0.58 W; favorite won 5 of 6; mean Brier 0.162 (n 6). League matchups week 6 Brier 0.297 flat, 0.281 real-games (n 6), worse than a coin's 0.25; weeks 3-6 mean 0.225 flat, 0.195 real. The week card omits the undated Cup games (flagged 11-30) |
| Waiver pairs (relative) | 60% | **55%** | `report/decisions/scorecard.md` as of 11-30: 13 graded, KIT RIGHT 2, KIT WRONG 7, TOO CLOSE 4; six of the seven wrongs are one repeated brief call (add Bobby Portis, 10-20 to 11-02) |
| Title share as an absolute number | 35% | **35%** | brief 2026-11-30: moved -2.7 against a ±0.8 band with no attribution; the IL-return scenario differs from the headline by 4 to 8 points |

Forecasts, simple mean of six layers: **61.5%** (11-23: 62.8%).

## 4. Trajectory

| Report | Machinery | Governance | Forecasts |
|---|---|---|---|
| 2026-10-29 (week 1) | about 95% | — | about 55% |
| 2026-11-16 (week 4) | about 95% | — | about 60% |
| 2026-11-18 | 94.2% | 95% | 62.2% |
| 2026-11-23 (week 5) | 94.4% | 95% | 62.8% |
| 2026-12-02 (week 6) | 94.2% | 95% | 61.5% |

INFERENCE: the machinery and governance are flat. The forecasts rose about 8 points over the first four graded weeks, as the in-season lines replaced the preseason ones, and have been flat within about a point for three reports. The ceiling is set by three layers that new weeks alone do not move: the availability discounts (a five-week gap between fit and settings), the waiver advice (a repeated pick) and the title share's absolute level.

## 5. Today's headline with both error bars

Title share 17.3% ± 0.5 (2 runs × 10,000 seasons; brief 2026-12-02). Structural band (sweep of 2026-11-30): TEAM_WEEK_SHOCK is SENSITIVE: +1.7 (no shared games shock) / +0.5 (old 0.06) / -0.3 (fit + 2 SE). In the IL-return scenario ROOM_RULE_ON is FRAGILE: +4.0 with the rule off. Playoffs 99.8%.

## 6. Bounds

Out of scope by design: no simulation, line, constant or roster changed for this report.

In scope and unverified:
- Hook copies across the kit, the deck and the plugin: did not check.
- The live season page: not read; the Runner's byte check relied on.
- Weekly scores rest on 6 graded weeks; the week-10 re-score (2026-12-28) is the next full one.

## 7. Next steps (owner decisions)

1. Count the undated Cup games in the week card now, as a defect fix (it skews the current two-week matchup), red-first in its own PR (Recommended).
2. Hold everything else for the 12-07 list already queued: the repeated-pick assessment, the availability fit as a proposal, the roster guard in the brief.
3. Hold all of it until 12-07.

## 8. Provenance

Session of 2026-12-02 (session model B, continuing the Main session; branch `claude/new-session-koi1jp`). Re-verify: `python3 scripts/redteam/run_attacks.py --check`; `python3 scripts/redteam/check_constants.py`; `git show origin/season/daily:report/accuracy.json`; `git show origin/season/daily:report/decisions/scorecard.md`.

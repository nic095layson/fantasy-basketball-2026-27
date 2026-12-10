# System validation, calibration, integrity, red team and churn (2026-12-10)

Pull window: 2026-12-10 → 2026-12-10 (no pull: kit main d1ec1397, deck main 4fcd92b, the records branch season/daily at a7e497ee, read only; one live Flaim read of the owner's roster; one re-run of the day's brief in a scratch worktree).

**Owner's request, verbatim (2026-12-10).** "Please conduct system wide validation, calibration, integrity and red team test. Is there any data churn or obsolete operation? Please provide full report in plain language"

**Method up front.** Stated to the owner before the first check: read-only throughout; integrity = the standing attack list, the constants registry, both repositories' test suites, the governance copies, the Runner's two stored prompts and its runs of 12-08 to 12-10, one live Yahoo roster read; calibration = every graded week so far (weeks 1–6; week 7 is still being played) from `report/accuracy.md` on season/daily; red team = is the last sweep still on the live engine, and does today's title share reproduce; churn = the last 14 days of the records branch (2026-11-26 → 2026-12-10), file by file, with who reads each file. Nothing was fixed; every fix below is a decision for the owner.

**Verdict in plain words.** The machinery is sound: every standing check passes, all 1,364 kit tests and all deck tests pass, the Runner ran every morning, and today's title share re-ran to the exact same numbers (20.87% and 21.16% on the two seeds). Nothing is broken today. What the check did find is upkeep rot and a few blind spots: nobody has been watching the Runner since 11-26 (the two watchdogs were switched off by the server for want of usage credits), the frozen manager-log step still runs and marks itself failed every morning, one scheduled check due on 12-14 is set up to fail for a week, the Runner's engine fingerprint is mis-read, about half of each day's new data is two copies of the deck page that nothing reads again, and one calibration switch rule has quietly been met with nobody told.

Runner impact: none (read only; this report changes no script, prompt, record or scheduled task).

Pool rows touched: none

## 1. What was checked, and the result

| layer | result | EVIDENCE (command or record, 2026-12-10) |
|---|---|---|
| Standing attacks | PASS | `python3 scripts/redteam/run_attacks.py --check`: "11 attacks on engine 4fcd92b (engine files last changed ecb60cb), simulator aa470f8; CURRENT 11" (artifact `system-validation-2026-12-10/attacks.json`) |
| Constants registry | PASS | `python3 scripts/redteam/check_constants.py`: "54 registered = 54 live; declared_band 5, measured 10, settings 8, structural 6, uncalibrated 25" |
| Kit tests | PASS | `python3 -m unittest discover -s scripts -p 'test_*.py'`: "Ran 1364 tests … OK (skipped=2)" |
| Deck tests | PASS | `arena/test_*.py` 6 of 6 modules OK; `scripts/test_draft.py` "all 67 cases passed" |
| Governance copies | PASS | the doctrine block is byte-identical in both CLAUDE.md files (sha256 494d07fd…); the two `.claude/settings.json` differ only by the kit's Runner push permissions (kit commit of 2026-11-25) |
| Runner mornings 12-08, 12-09, 12-10 | PASS, with a false alarm | each "MORNING PASS, 24 steps"; `run_watch.py` reads 12-09 and 12-10 as ALERT because the frozen manager-log step marks itself "FAIL (non-fatal)" (finding F1) |
| Runner afternoons 12-08, 12-09 | PASS | `run_watch.py --phase pm`: "afternoon report, status and deck are in"; 12-10's runs at about 23:13 UTC, after this report |
| Today's title share reproduces | PASS | re-run of `daily_brief.py --date 2026-12-10` on the same records with the season lines: title 20.87 / 21.16, playoffs 99.76 / 99.78, the same two waiver picks at 21.73 and 22.2, the same lineup: identical to the brief (`brief_rerun.json`) |
| Records against Yahoo | PASS | Flaim `get_roster` team 11, after 17:11 UTC: the same 15 players as `data/league_state.json` (12:40 UTC). Slots differ (McDaniels now active at F, Ty Jerome now in the IL slot), which are the owner's own moves after the morning run |
| Records branch merges | PASS | `git merge-tree --write-tree origin/season/daily origin/main` exits 0 |
| Runner stored prompts | read | `list_triggers`: morning prompt updated 2026-12-08 18:03Z (one dated call for team "11"); afternoon prompt unchanged since 2026-11-05 |

## 2. Calibration: are the forecasts right?

**Your weekly matchup forecast** (`report/accuracy.md`, season/daily, weeks 1–6):

| week | your P(win) | result | right side? |
|---|---|---|---|
| 1 | 0.61 | lost (3 cats) | no |
| 2 | 0.58 | won (7) | yes |
| 3 | 0.85 | won (7) | yes |
| 4 | 0.41 | lost (4) | yes |
| 5 | 0.76 | won (6) | yes |
| 6 | 0.58 | won (6) | yes |

5 of 6 on the right side. The Brier score (a forecast's average squared miss; 0.25 is a coin flip, lower is better) over these six is 0.162 (INFERENCE: computed here from the six rows above). Six weeks is a small sample: one more miss would move it a lot.

**League-wide matchup forecasts** (all 6 matchups a week, weeks 3–6):

| week | flat-games forecast | real-games forecast |
|---|---|---|
| 3 | 0.222 | 0.191 |
| 4 | 0.217 | 0.163 |
| 5 | 0.162 | 0.144 |
| 6 | 0.297 | 0.281 |

- **The real-games forecast beat the flat one in 4 weeks in a row.** That is exactly the pre-committed switch rule D-RG-1 ("lower Brier over at least 4 consecutive graded weeks, on the owner's word"). Nothing in the records tells the owner it was met (searched: the after-reports, OPEN.md, pull-log on season/daily). Finding F5.
- Week 6 was worse than a coin flip for both versions (0.297 and 0.281). One bad week, but worth watching.

**Player lines** (points per game, weeks 2–6): the in-season line's typical miss (MAE) fell from 3.46 to 3.13 points, and its bias from 8.7% to 2.7%. The minutes switch (owner, 2026-11-16) is in force. The threes-split candidate has not beaten the in-season line (tie in week 5, worse in week 6), so D-TS-1 stays off.

**Availability** (share of team games actually played, by health group): Healthy is assumed 0.80 and played 0.73–0.74 in weeks 5–6; Injury risk is assumed 0.65 and played 0.54–0.59. Both groups play less than the simulator assumes. This was already shown on the deck on 12-08. Changing the constant is a Monday-fit or season-end decision, not this report's.

**Your graded advice** (`report/decisions/lineup_scorecard.json`, as of 12-09): 34 days; on 32 the lineup already matched the kit's; 2 graded nights, too few to say anything.

## 3. Red team: how sure is the headline?

The figure: **title share 21.0% ± 0.6** (sampling error; average of 2 runs × 10,000 seasons, brief of 2026-12-10). Playoffs 99.8%.

- **Structural band** (the second error bar: how far the figure moves when a hand-set constant is moved through its plausible range). From the season sweep of 2026-12-07, which is on the live engine (`band_check: CURRENT`). **No constant is FRAGILE** (none moves the headline by more than 2 points). The largest is weekly_availability, SENSITIVE: −0.2 / +0.2 (healthy at 0.88 / 0.78), −1.9 / +1.2 (injury risk at 0.75 / 0.56).
- **If injured players return on ESPN's dates:** 16.7% ± 0.56, against 21.0% if nobody returns. Other teams get more players back than you do. In that scenario **ROOM_RULE_ON is FRAGILE: −6.2 with the rule off**. The rule decides who leaves a roster when someone returns. So the "returns" figure is a wide range, not a number.
- The scenario lists Jaden McDaniels as "no ESPN date, never" returns. After 17:11 UTC he is active on Yahoo. This is the open il_return defect (a player missing from ESPN's injury list is read as never returning). The owner's own move this afternoon makes it moot for today.
- **Reach-the-final share: not recorded.** The day's brief record carries title and playoffs only (its keys were listed this session). The playbook §8 asks for both, so this is an open gap.
- **25 of 54 constants are uncalibrated** (hand-set, with no measured value yet). They are named in `scripts/redteam/constants_registry.json`. The season-end calibration task (scheduled 2027-03-22) is where they get measured.

## 4. Findings, most important first

| # | finding | evidence | cost of leaving it |
|---|---|---|---|
| F1 | **Nobody is watching the Runner.** Both watchdog tasks ("run watch: morning/afternoon") have been off since 11-26/27: the server stopped them for lack of usage credits. If they are turned back on, the morning one would push a false ALERT every day, because the frozen manager-log step still runs inside `morning.py` and marks itself "FAIL (non-fatal)" (12-09, 12-10) | `list_triggers` note; `run_watch.py` ALERT lines; `morning_2026-12-10.json` step "manager log 2026-12-09", exit 1 | a real Runner failure would go unnoticed until someone looks |
| F2 | **The Runner's engine fingerprint is mis-read.** Its briefs say "deck engine 3551a15"; the true engine commit is ecb60cb. The deck checkout is a one-commit-deep clone, so "the last commit that touched the engine files" finds only the clone's oldest visible commit (EVIDENCE: reproduced this session: `run_attacks.engine_commit` on a fresh one-commit clone of deck main reads 4fcd92b, on the full-history checkout ecb60cb; the Runner's clone was made at 3551a15 and pulled forward, so its oldest visible commit is 3551a15) | `brief_2026-12-10.json` method vs `brief_rerun.json` | harmless today (3551a15 → 4fcd92b changed only LESSONS.md); a real engine change could be mislabelled |
| F3 | **The 12-14 gate re-check is set up to fail for a week.** Its stored prompt assumes ESPN returns Kawhi on 12-13; ESPN now says 12-22. On failure it re-schedules daily and stops after 12-20, so about 7 runs that cannot pass | trigger trig_01BWK4ZSi4XDR2sraEfPUcEi prompt; brief: "Kawhi Leonard (earliest 2026-12-22, wk 9)" | ~7 wasted session runs; this is a task in this session, so it is the owner's call to move or cancel |
| F4 | **A hand-run of the brief silently uses the preseason lines.** `daily_brief.py` without `SEASON_POOL` set read 37.7% (lines "v69") against the true 21.0%. The morning run always sets it. The method line does print "v69", so it is visible to a careful reader. It caught this session out | `brief_rerun.json` "without_season_pool" | any hand re-run or debug session can quote a figure 17 points too high |
| F5 | **Switch rule D-RG-1 is met and unreported.** The real-games league forecast beat the flat one in weeks 3–6 | §2 table | the better forecast stays unused until the owner says |
| F6 | **Half of each day's new data is deck page copies nothing reads.** About 3.3 MB of new files a day. The two full deck pages (0.81 MB each, morning and afternoon) are the largest. After the day, only `run_watch.py` checks that today's file exists. The branch's files total 198 MB (41 MB packed) | `git ls-tree -l` for 2026-12-09; reader search over `scripts/*.py` | the repository grows ~100 MB a month; no correctness cost |
| F7 | **main is 946 commits behind the records.** main's accuracy card stops at week 1 (last changed 10-29). Anyone reading main sees a 6-week-old card | `git rev-list --count origin/main..origin/season/daily` | stale reading for sessions that look at main only |
| F8 | **OPEN.md was last updated 10-29** and still lists October items now overtaken (D-LD-2 marked STALE; "owner inputs requested 10-15" that the Runner now pulls itself) | `git log -1 -- OPEN.md` | the rule-8 re-read after each compaction reads stale items |
| F9 | **lineup_check.py (the 3 PM lineup alert, owner 10-22) is run by no task and read by no script.** No record of retiring it was found (searched the after-reports and pull-log). The Today tab's Out-today flag (11-02) may have replaced it (INFERENCE) | script reference scan; afternoon prompt step 3 | either a lost feature or dead code |
| F10 | **Write-only daily files:** `threes_line_<date>.json` and `minutes_line_<date>.json` have no code reader (their numbers reach the pool CSVs). They are kept as audit records | reader search | ~60 KB a day; keep as records or drop |
| F11 | **Six stored scheduled tasks are off and obsolete:** the two October fresh-session runs (their prompts still describe six tabs and Movers), the minutes watch (ended 11-30), the weekly QA review, the two watchdogs (F1) | `list_triggers` | none while off; clutter |

Checked and **not** a finding: the Runner prompts call the owner "seat 10". That is right for `data/league_state.json`, which is keyed by seat (seat 10 = KEL'EL YAXEL HALQUETA). The one dated Yahoo call correctly uses team_id "11". The daily `transactions_<date>.json` is ESPN's NBA transactions feed, not the frozen Yahoo call.

## 5. Decisions for the owner (nothing changes without a pick)

| # | decision | options (recommended first) |
|---|---|---|
| D1 | Runner watch (F1) | (a) **Recommended:** stop `morning.py` running the frozen manager-log step, then turn the morning watchdog back on (one small kit PR, then one task switch); (b) turn the watchdogs back on as they are and accept a daily false alarm; (c) leave them off and rely on the Monday review |
| D2 | 12-14 gate re-check (F3) | (a) **Recommended:** move it to one run on 12-23 (after ESPN's new date); (b) leave it; it stops by itself after 12-20; (c) cancel it |
| D3 | Engine fingerprint (F2) | (a) **Recommended:** fix `_engine_commit` to fetch enough deck history, or fall back to the deck's recorded engine commit, red-first; (b) leave it and note it in the brief |
| D4 | Hand-run guard (F4) | (a) **Recommended:** make `daily_brief.py` refuse to print a title figure without `SEASON_POOL` unless asked for the preseason lines; (b) leave it |
| D5 | Real-games forecast (F5) | (a) **Recommended:** switch on your word (D-RG-1 met, weeks 3–6); (b) wait one more week, since week 6 was worse than a coin flip for both |
| D6 | Daily deck copies (F6) | (a) **Recommended:** keep only the latest page in the repository (the deck record pins every input, so a past page can be rebuilt; INFERENCE, not yet tested); (b) keep all copies |
| D7 | Record upkeep (F7, F8, F9, F11) | (a) **Recommended:** one tidy-up PR: refresh OPEN.md, mark lineup_check retired or wire it back, and delete the six dead tasks; main's stale card is left alone (the records PR is never merged by design); (b) leave as is |

## 6. Bounds

**Out of scope by design.** The Draft Deck pool (locked 10-14; the owner said 12-10 "Disregard if it is locked"); the deck page's full-DOM check (draft-only); any constant change; trade compute (standing veto); the Runner's cost (assessed 12-08).

**In scope and not done.**
- The known-answer re-implementation by a separate attacker: `NOT-ATTEMPTED`, by choice. The engine files have not changed since ecb60cb, and the 11-17 re-implementation on that engine is CURRENT in the attack list. Not load-bearing: no engine change happened to re-check.
- A fresh assumption sweep: `NOT-ATTEMPTED`, by choice. The 12-07 sweep is on the live engine and 3 days old.
- Whether a past deck page rebuilds byte-for-byte from its record (D6): `NOT-ATTEMPTED`. It is marked INFERENCE in D6.
- 12-10's afternoon run: not yet run when this was written.

## 7. Provenance

Produced by the kit's Main session (session model A) on 2026-12-10, read only. Records: `system-validation-2026-12-10/attacks.json` (the attack runner's artifact) and `brief_rerun.json` (the reproduction, including the misconfigured first run). Re-verify with the commands in §1, against season/daily a7e497ee and deck main 4fcd92b.

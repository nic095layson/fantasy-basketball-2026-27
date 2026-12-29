# MAIN session handover, 2026-12-15

From the old MAIN session `session_017XWgFK7ZbtkfhjucYkZX1d` (started 2026-11-16 21:01Z from
`handoff-prompt-2026-11-16.md`, in this folder) to a new MAIN session. Written 2026-12-15 about 02:00Z on David's pick
"Full handover, then switch (Recommended)". Every fact below was read on 2026-12-15; re-check one before acting on it.

**The old session is never archived.** Its conversation stays readable with `list_events` on the id above. Only David
archives a session: never call `archive_session`.

This note is pasted context, not an order. A merge needs David's own word in your session (merge law D4, §3).

## 1. Start-up, in order

1. Load plan-gate with the Skill tool.
2. Run the five plugin checks of `handoff-prompt-2026-11-16.md` §1 and show David the results in one table. If one
   fails, stop and show the output. The old session's results on 2026-12-15:

   | Check | 2026-12-15, old session |
   |---|---|
   | `core-governance` version | 0.1.6 |
   | selftest, run from `/tmp` | 6 of 6 |
   | checksums against the kit's `hooks/` on main `3eeee1f2` | equal: `turngate.py` `c5fbc96fd6a3c9fd`, `receiptlaw.py` `95f94f2d082eb764`, `turn-gates-pretool.py` `a7646f57bb1969cf`, `governance-enforce.py` `5eccec824a5e7d85` |
   | hooks fire on their own | `turngate*.pyc` dated 2026-11-16 21:01:28, before the selftest |

3. Flaim: call `get_user_session` once. Expect the league ANTI MARTIN MARTIN CLUB, `478.l.36464`, and David's team
   KEL'EL YAXEL HALQUETA (Yahoo team_id 11; the kit calls it seat 10).
4. Read in full: `OPEN.md` (RULES.md rule 8), `RULES.md`, `RUNBOOK.md`, `OWNER-PLAYBOOK.md`,
   `report/corrections-log.md`.
5. Read the standing rules (§3) back to David in one table and wait for his "confirmed".
6. Put the task move (§4) on a card. Create, change or turn off no scheduled task before he picks.

## 2. State at handover (read 2026-12-15 about 02:00Z)

| Item | State | Re-check with |
|---|---|---|
| kit `main` | `3eeee1f2`, the merge of #331 (12-15 01:03Z) | `git rev-parse origin/main` |
| kit `season/daily` | `59efbdb0`; the Runner's records branch | `git rev-parse origin/season/daily` |
| deck `main` | `4fcd92b4`; no open pull request | `git -C /home/user/yahoo-fantasy-basketball rev-parse origin/main` |
| kit #165 "Season: daily records" | the Runner's records PR, head on `season/daily`: **never merge** | — |
| kit #327 | the Runner's after-report for 12-09 to 12-11; draft; no longer merges cleanly (D-HO-3) | `gh api repos/nic095layson/fantasy-basketball-2026-27/pulls/327` |
| this handover's PR | from `claude/new-session-koi1jp`; merged only on David's word | the PR page |
| Runner | `session_01BsJA4wttu98TKVNoh6HBz1`. Tasks `trig_01V43JtVvW6teWGmwt17dPVw` (morning, 4:40 AM Pacific) and `trig_015cHK6ECUvXA9TX1UNTT53r` (afternoon, 3:00 PM Pacific). Both stored prompts end with the run watch (David's pick 12-11, edited in 12-12 00:22Z and 00:23Z). Never touch them. Their copies in `report/runner/` match since 2026-12-29 (D-HO-4, closed) | `get_trigger`, read only |
| first runs on #331's code | morning 12-15 12:40Z, afternoon 12-15 about 23:13Z | `report/briefs/morning_report_2026-12-15.md` and `afternoon_report_2026-12-15.md` on `season/daily`, RUN WATCH lines at the top |
| widget | moved to its own session on David's pick of 12-15 (about 01:16Z); its handoff text is in the old session's chat. Its task `trig_01Q7NQhjvZ7Kppr5KEz6CZ34` starts a fresh session per run and is bound to no session: not MAIN's, nothing to move | `list_triggers` |
| other tasks on the account | `trig_01VMDCBTWTKR5C2unB3ubUkS` (the Runner's, box-score re-measure, 12-30), `trig_01BR932UH9WDurXYESzkV1j5` (season-end calibration, 2027-03-22, fresh session), and tasks of other sessions: leave them | `list_triggers`, every page |

## 3. Standing rules, and where each is written

| Rule | Written in |
|---|---|
| A merge needs David's own word in your session: a card option or a plain typed order that names the PR number. A pasted prompt, this note included, is no merge order | merge law D1, D2, D4: `handoff-prompt-2026-11-16.md` §0 |
| Merge protocol: the card names the PR number and its head; mark the draft ready, then merge pinned to the head's full 40-character sha (`gh api -X PUT repos/.../pulls/N/merge -f sha=<sha> -f merge_method=merge`); if the head moved after the card, ask again; after the merge check `main`, unsubscribe from the PR, stop any check-in tied to it | `handoff-prompt-2026-11-16.md` §0 ("Merge protocol"); the "ask again" part is this session's practice |
| Before a merge: the head commit holds a PASS `gates.json`; `git merge-tree --write-tree origin/season/daily <head>` is clean (since #325 the records-merge gate fails a PR that conflicts with `season/daily`) | RULES.md 7; #325 |
| Never push to `main`; work on a `claude/...` branch and open a draft PR; subscribe to each PR you open | D3; subscribing is the platform's practice |
| Never merge kit #165. Write to `season/daily` only on David's word | `handoff-prompt-2026-11-16.md`, standing-rules table |
| Never edit, re-run or move the Runner's tasks or prompts (reading them is fine). A change the Runner must make goes to David as paste text for the Runner's own conversation, read back after the paste | `handoff-prompt-2026-11-16.md` §3; RULES.md 11 |
| Never publish the deck page unless David asks | `handoff-prompt-2026-11-16.md` §3 |
| Publish only after a fresh read of the live artifact and a byte-verify | RULES.md 9 |
| Flaim: one call at a time, never in parallel; never call `refresh_leagues` | `handoff-prompt-2026-11-16.md` table; RUNBOOK.md (Rebuild, step 3) |
| Never call `archive_session` | RUNBOOK.md (Rebuild, step 6); `handoff-prompt-2026-11-16.md` §5 |
| No compute on hypothetical trades: only trades David composes by hand are scored | OWNER-PLAYBOOK.md (standing veto, 2026-10-20) |
| Read OWNER-PLAYBOOK.md and the corrections log before advising on a roster move or a trade | CLAUDE.md (the playbook); `handoff-prompt-2026-11-16.md` §2 (both) |
| Governors loaded with the Skill tool: plan-gate before the first consequential action, scope-fence during, adversarial-verify before delivering | CLAUDE.md block |
| red-team when a figure from a model (simulation, projection, odds) reaches a decision | David's own preferences on his account, which every session receives |
| A question gets an assessment, not a fix; a requirement is not a build order; method parameters stated in one line before the run | CLAUDE.md rules 1 to 3 |
| Decisions go on a card: 2 to 4 options, the recommended one first and marked "(Recommended)" | CLAUDE.md rule 4 |
| Disputed stays disputed; re-read OPEN.md after every compaction | RULES.md 8 |
| Method changes land on Mondays; a title share carries its method line | RULES.md 12 |
| Model identifiers stay out of commits, PR text, code comments and committed records ("session model A"). Commit trailer and PR footer: your own session's attribution reminder | CLAUDE.md rule 6; `handoff-prompt-2026-11-16.md` §0 |
| The kit is a public repository: commit no email address and nothing private outside fantasy basketball; widget files stay with the widget session | OWNER-PLAYBOOK.md §8 ("The repositories are public", owner pick 2026-11-17); what follows from it is this note's |
| Counts and tallies come from records read in your session; "could not verify" names what was tried and how it failed | `handoff-prompt-2026-11-16.md` table (adversarial-verify rules 6 and 7) |

## 4. Scheduled tasks to move (4) and two references

Bound to the old MAIN and enabled; prompts read with `get_trigger` on 2026-12-15 at 01:41Z and written by
`prompt_check.py write` (the stored prompt plus one newline, never retyped). Full sha256 in `tasks/SHA256SUMS` and
`tasks/manifest.json`.

| File in `report/main/tasks/` | Old task id | Name | Schedule (UTC) | sha256 |
|---|---|---|---|---|
| `monday-upkeep-review.txt` | `trig_0179fCXcnzM7FLis7kk4g9TU` | Monday upkeep review | recurring, cron `13 16 * * 1`; next 2026-12-21 16:13 | `ecbbd9e0…` |
| `gate-recheck-2026-12-23.txt` | `trig_01BWK4ZSi4XDR2sraEfPUcEi` | Gate re-check 12-23 (Haliburton + Kawhi) | once, 2026-12-23 15:00 | `b37522f1…` |
| `confidence-rerun-week-10.txt` | `trig_012151YvXeHVKUVXMJaLLLsB` | Confidence report re-run: week 10 | once, 2026-12-28 15:13 | `1a3c745c…` |
| `confidence-rerun-week-15.txt` | `trig_01C5WFaJhmiCmoTc6cXCYCx3` | Confidence report re-run: week 15 | once, 2027-02-01 15:13 | `719422f6…` |

References, not to be recreated:

| File | Task id | Why it is here |
|---|---|---|
| `reference-return-day-check.txt` | `trig_01JParCiExLrwDBCYmJ1gr5E` (fired 12-03, disabled) | the 12-23 task re-runs its step 5 |
| `reference-identity.py` | — | the script that step 5 names. It lived in the old session's scratch folder, which a new container does not have. Step 5 says to rebuild it from its description if it is gone; this copy (sha256 `8ed75eb2…`) saves the rebuild |

Left alone: `trig_01WRSXL9E4NGm99xrcriJku1` "Minutes watch: Wiggins, Claxton", bound to the old MAIN, disabled since
11-19.

**How to move them, only after David picks on a card:**

1. Pre-check. `get_trigger` on each of the five ids in `tasks/manifest.json`, then
   `python3 report/main/prompt_check.py check-all report/main/tasks` must print `PROMPTS MATCH: PASS`. If a prompt
   changed after 12-15, stop and show David the diff.
2. Create each task in your session (bound to it by default), with the same name, `initiation` "human_request" and,
   as the prompt, the file's text without its final newline: the recurring one with `create_trigger`
   (`cron_expression` `13 16 * * 1`); each one-shot with `create_trigger` (`run_once_at` from the table) or
   `send_later` (`at`, `message`, `name`).
3. Check each: `get_trigger` on the new id, then
   `python3 report/main/prompt_check.py check <new id> report/main/tasks/<file>` must print MATCH; the schedule
   equals the table, `enabled` is true, `persistent_session_id` is your session. On MISMATCH, `update_trigger` the
   prompt and check again.
4. Turn the old one off: `update_trigger <old id>` with `enabled` false. **Do not delete it.** The tool says deleting
   a task deletes every session it started, and the Monday task's `last_run.session_id` names the old MAIN
   (`cse_017XWgFK7ZbtkfhjucYkZX1d`). RUNBOOK.md's Rebuild step 6 says delete; that step is for the Runner's tasks.
5. `list_triggers`, every page: each task enabled once, bound to you; the four old ones off. Never leave a task
   enabled in two places, and never turn an old one off before its copy has matched.
6. Tell David in one table: old id, new id, schedule, MATCH.

## 5. What is open (all in OPEN.md)

| Id | One line | Default until David decides |
|---|---|---|
| D-W7-1 | The week-7 shock fit is 0.2319 against the live 0.11; week 7 was Yahoo's 14-day matchup. Asked 12-14 at 15:47Z and 16:51Z, not answered | nothing changes |
| D-AV-1 | Both availability tiers are under their floors (0.754 and 0.588 against 0.80 and 0.65); `weekly_availability` is FRAGILE in the 12-14 sweep | the floors hold |
| D-S1-2 | Weeks 7 and 17 are Yahoo's two 14-day matchups; the simulator does not model them as double length. Week 17 is the next | not modelled |
| D-HO-1 | The 3 PM page's Today's games table lists the 5 AM roster | flagged |
| D-HO-2 | The status gate passes a file with no rows | flagged |
| D-HO-3 | Kit #327 is the Runner's, open since 12-12, no longer merges cleanly | untouched |
| D-HO-4 | The Runner's prompt copies in `report/runner/` were stale. CLOSED 2026-12-29: refreshed, both match the scheduler. They matter if the Runner is ever rebuilt (RUNBOOK.md, Rebuild, step 4) | done |
| D-PB-1 | Two owner quotes of 12-13 are not in OWNER-PLAYBOOK.md | not added |
| D-CL-1 | Five statements the old session corrected in chat are not in the corrections log | not logged |

In flight with David (check each against the records first):

| Item | State | Where to check |
|---|---|---|
| The 12-14 decision card: add Alex Caruso, drop Neemias Queta | David gave no answer in the old chat. Each morning makes a new card: read the newest before advising | `report/briefs/decision_card_<date>.md` on `season/daily` |
| Tobias Harris | The session's 12-13 advice (Harris for Collin Gillespie) was logged on David's pick of 12-14, "Write Harris row only": row `S-2026-12-13-01`, commit `a02fa676`. The 12-14 title-watch record lists Harris as added by another team | `data/decisions/session.jsonl` on `season/daily` |
| Haliburton and Kawhi Leonard | the 12-23 task checks whether both are off IL and have played. CLOSED 2026-12-23 by David ("Close this check"): both were on IL; not to be reopened | `tasks/gate-recheck-2026-12-23.txt`; OPEN.md, picks table |
| Benching | David may bench any player who has a game; only the roster size is fixed (David, 12-13) | `report/corrections-log.md`, row 2026-12-13 |

## 6. Records the old session made that you may need

| What | Where |
|---|---|
| A-12, the known-answer attack on the deck's availability (45 afternoon pages and the 12-14 pair) | `report/after-reports/avail-fallback-2026-12-15/` |
| The separate attacker's re-implementation from the rule alone: exact agreement with A-12 | `report/after-reports/avail-fallback-2026-12-15/attacker/README.md` |
| Three answers of 12-14, verbatim (monitors and drift, the week-7 trace, the Monday review); their known errors are in D-CL-1 | `report/main/chat-records/` |
| The 12-14 red-team sweep (6,000 seasons x 2 seeds) | `report/after-reports/redteam-2026-12-14-season/sweep.json` on `season/daily` |

## 7. Re-check this folder

```bash
python3 report/main/check_handover.py
```

```bash
python3 report/main/check_handover.py --selftest
```

```bash
python3 report/after-reports/avail-fallback-2026-12-15/attacker/compare_a12.py
```

`check_handover.py` checks that this note names every task copy with its id, that every OPEN.md id it names is a
row, that `tasks/SHA256SUMS` verifies, and that no model identifier, email address or scratch path is in the
handover files, OPEN.md or the attacker folder. `gates.json` at the commit that added this folder holds the gate run.

# OPEN — disputed results and unanswered owner questions

Re-read after every compaction (RULES.md rule 8). An item leaves this file only by an owner
decision or a record that settles it, named in the line that closes it. The deck repo's
`OPEN.md` is a pointer to this file, the master; deck items are added here, tagged "deck".

## DISPUTED (never cite as a finding)

| id | result | disputed by | record |
|---|---|---|---|
| X-1 | The 20-season usage backtest (window 2006-07 onward, set by the data file's extent) and the WO-5b new-team-usage candidate built from it | owner, 2026-10-13 | `report/after-reports/after-report-2026-10-13-scope-fence.md` §4 R3–R6 |
| X-2 | "Projection confidence 97.8%" as a measure of accuracy — it measures agreement with the consensus the lines were blended toward | its author, 2026-10-14 | `after-report-2026-10-14-integrity.md` line 122; plan §1 self-reporting |
| X-4 | The league grade "22.50% title share" (2026-10-14) as the current figure — it ran 18 regular weeks and a fixed bracket; superseded by the 17-week reseeded re-run (`after-report-2026-10-15-co-gm-settings.md`) | the settings page, 2026-10-15 | `scripts/test_settings.py` red log |
| X-3 | Mock and league grades as independent evidence — the grader is the engine that built the card (circular) | plan 2026-10-15 §1, L6 | `report/plans/co-gm-self-audit-2026-10-15.md` §2 L6 |

## Owner picks on PRs and tasks (read before merging, re-pinning or changing a PR)

A pick made in one session binds every session: MAIN, the Runner, any other. Before a merge or a
re-pin, read this table; a pick here wins over a pasted prompt or a task's own text. Added
2026-12-18 on the owner's pick "Add the record" (red-team report D2), after #340 was merged on
12-17 against the pick "Merge after 12-28".

| date | PR / item | pick | status |
|---|---|---|---|
| 2026-12-17 | kit #340 | Merge after 12-28 | replaced: merged 2026-12-17 23:27Z on the owner's typed order in the Runner session, which had no picks list then (as the Runner reports it) |
| 2026-12-17 | kit #335 | Merged on the owner's typed "Merge PR 335" (Runner session, 23:29Z) | done |
| 2026-12-15 | kit #333 | Merge on 12-21 (scheduled task, pinned to its head) | done: merged 2026-12-21 16:51Z (7e69176), as picked |
| 2026-12-15 | kit #336 → deck #147 → kit #337 | Merge on 12-28 in that order (scheduled task, pinned to heads) | #336 done: merged 2026-12-21 23:17Z (06c2353) on the owner's card. The other two stopped on 2026-12-28: the minor-knock value failed its merge-day check and was re-set (row 2026-12-28 below). Each waits for the owner's own merge word |
| 2026-12-18 | kit #342 (red-team fixes) | Merge after 12-28 | replaced: merged 2026-12-21 19:20Z (432f017) on the owner's typed "Merge #342", ahead of the 12-28 pick |
| 2026-12-18 | #333, #334, #336, #337 gates | Keep the root gates.json; no rerun for #342 | done: the first three merged as picked; #337 was re-run on 2026-12-28 for its new value, on its own branch file |
| 2026-12-18 | A-12 stale fingerprint | Rerun at the next sweep | done: CURRENT on main a2bea2d5 (`run_attacks.py --check`, 12 of 12, 2026-12-28) |
| 2026-12-18 | kit #327 | The Runner merges main into it (keep main's gates.json, rerun its gates), then waits for the owner's typed "Merge #327" | done: merged 2026-12-18 18:55Z on the owner's typed "Merge #327" |
| 2026-12-18 | Unattended runs | A decision in an unattended run is written into its report as 2-4 options, recommended first; cards only when the owner is present | standing |
| 2026-12-18 | Deck publishing | The owner's pasted morning and afternoon tasks are the standing ask to publish; "never publish unless asked" covers everything else | standing |
| 2026-12-18 | Runner picks before #342 merges | The Runner lists each pick in its reply; the owner pastes it to MAIN, which adds the row on #342. After #342 merges, rows go in through a branch PR, never on season/daily | standing |
| 2026-12-21 | New features | "Freeze new features"; only fixes for wrong advice, scheduled runs and pending decisions go ahead (OWNER-PLAYBOOK.md §9) | standing until the owner lifts it |
| 2026-12-22 | Playoff pickup planner and title odds on the real NBA schedule | "Build in January", "Monday, January 11" (cards) | open: scheduled for 2027-01-11, the one exception to the freeze |
| 2026-12-23 | The Haliburton and Kawhi build check (`report/main/README.md` §4 and §5) | "Close this check" | done: both were on IL that day; nothing is scheduled for it, and it is not to be reopened |
| 2026-12-28 | Monday review, three decisions | "Invoke council to deliberate. Proceed with their decisions via the Gauntlet protocol". Council: (1) 4-1, the minor-knock value merges at 0.64, replacing the 2026-12-15 pick "Set to 0.75, = healthy"; the vote against flips if Irving and Lillard are still under 68% after 30 more games. (2) 4-1, all three defect fixes (kit #360). (3) 5-0, one records pull request and the seven advice rows on season/daily | built 2026-12-28; no merge is covered by it: deck #147, kit #337, kit #360 and the records pull request each wait for the owner's own word |

## OPEN owner decisions (default if silent in brackets)

| id | question | default | record |
|---|---|---|---|
| D-S1-2 | Model weeks 7 and 17 (Yahoo's two 14-day matchups) as double-length in the simulator | not modelled; flagged | `after-report-2026-10-15-co-gm-settings.md` |
| D-S1-4 | Sourced pool row for Y. Konan Niederhäuser (now an IL-only exception, Council 4-1) | keep exception | `after-report-2026-10-15-co-gm-league-state.md` |
| D-S1-7 | Q availability tier 0.50 | 0.50 until calibration | `after-report-2026-10-15-co-gm-status.md` |
| D-SA-6 | SessionStart governor hook: P1, or pull into Session 1 if under an hour | P1 | plan §7 |
| D-LD-2 | Waiver move: Draymond Green for Christian Braun now / watch week 1 / Portis for Braun / stand pat | watch week 1 — STALE: week 1 ended 10/25; needs a fresh look (flagged 10/27 on the owner's word, not decided) | `after-report-2026-10-14-league-draft.md` |
| D-LD-1, D83-1, D82-1 | Draft-page log/shift/resolver defects | P2 per D-SA-1 | plan §6 |
| D-1013-2 | RESYNC hardening | P2 per D-SA-2 | plan §7 |
| D-1009-2 | Availability discount zero at replacement level | P1 (B4) | plan §4 |
| D-INT-1 / D-S1-6 | Provenance re-dating pass (320 rows over 14 days) — BLOCKED: the environment denies site.api.espn.com; owner to allow the host | Session 1 item 3, when the host is allowed | `after-report-2026-10-15-co-gm-session1.md` |
| D-INT-2 | Commit the two lagging tools as standing versions | after the draft | `after-report-2026-10-14-integrity.md` |
| D-SF-1..4 | Scope-fence follow-ups (analysis-session prompt, lessons entry, Hashtag parse, usage dry run) | (a)/(b)/(b)/(a) | `after-report-2026-10-13-scope-fence.md` |
| D-MC-1 | #156 and #29 are Global Operations' to merge (owner, 10/21 at about 20:10Z: "Global merges #156 now"); #155 and #157 were merged by the kit session. Playwright in the runner's setup script is optional until #156 merges, required after | Global Ops merges | `after-report-2026-10-21-pickups-file.md` |
| D-GP-2 | The deck's `weekly_matchups_2025-26.csv` `gp` column: owner 10/22 01:14Z "Add a README warning" — done on deck PR #131, merged 10/22 on the owner's word (deck 077d2f1); since then the full count shows `gp` equal to the real games in 3 of 44 rows (counter minus games -7 to +8); the PR's last sentence ("being counted") can be updated to that result on the owner's word | the sentence stays until the owner's word | `after-report-2026-10-22-gp-reconstruction.md` §5, decision sheet |
| D-W7-1 | Week-7 shock fit. The Monday fit put `TEAM_WEEK_SHOCK` at 0.2319 (SE 0.0226) through week 7, against 0.1232 through week 6 and the live 0.11. Traced 12-14, read only: week 7 was Yahoo's 14-day matchup (11-30 to 12-13), scored against a one-week expectation; on the other weeks' level the fit gives 0.118. Asked 12-14 15:47Z and again 16:51Z, not answered: (1) fix how the fit handles two-week weeks (a method change: red-first, lands on a Monday); (2) leave the code and mark week 7's fit invalid in the record; (3) do nothing. The next two-week matchup is week 17 (D-S1-2) | DECIDED 2026-12-15 by the owner: (1), "Fix the fit code", with the length rule "Games ratio, long weeks" (a week longer than 7 days scaled by its NBA team-games over the mean of the fit's 7-day weeks; week 7: 148 / 101.2 = 1.46; fit through week 7 0.1191). Built in `claude/blissful-wozniak-761ddf`, to land Monday 2026-12-21 on the owner's merge word; this row closes when it merges. Until then the live shock stays 0.11 | `report/fits.md` on season/daily, week-7 row; `report/main/chat-records/2026-12-14T1547Z-week7-shock-trace.md`; `report/after-reports/after-report-2026-12-15-long-week-fit.md` |
| D-AV-1 | Availability below its floors. Through week 7 the healthy tier played 0.754 of its team's games (SE 0.005, n 6,932) against the floor 0.80, and the risk tier 0.588 (SE 0.017, n 822) against 0.65 (owner 11-16, "fit with a floor"). The 12-14 sweep rates `weekly_availability` FRAGILE: the risk tier at 0.75 moves the title share -2.31 points, at 0.56 +2.16 (6,000 seasons x 2 seeds, MC SE 0.535); the healthy tier is ROBUST. Asked 12-14 15:45Z; the owner picked "trace week 7 first" (done, D-W7-1). Still open: hold to the season-end calibration (2027-03-22), or re-fit now toward the measured values (a method change, Monday). Not checked: whether week 7's length moves this fit | DECIDED 2026-12-15 (owner pick "Re-fit to measured, Monday"): tiers 0.75 / 0.59 on claude/sim-tiers-0p75-0p59 (kit and deck draft PRs), landing Monday 2026-12-28; the floor holds until then. The minor-knock (mild) tier merges with them at 0.64: council 4-1 on 2026-12-28, on the owner's "Proceed with their decisions", replacing the owner's 12-15 pick of 0.75 (fit_week9 measures 0.613, SE 0.062, n 62; `report/after-reports/after-report-2026-12-15-sim-tiers.md` §3c). Look again after 30 more games of the tier's two players | `report/fits.md` and `report/after-reports/redteam-2026-12-14-season/sweep.json`, both on season/daily; `report/main/chat-records/2026-12-14T1545Z-monitors-and-drift.md` |
| D-HO-1 | The 3 PM page's Today's games table lists the 5 AM roster. A player added after 5 AM is missing and one moved to IL after 5 AM still shows: Cam Spencer (11-16), Ziaire Williams (11-17), Collin Gillespie (11-23) and Jaden McDaniels (12-10) had a game and were missing; Ty Jerome showed on 12-10 after his IL move. Each is in that day's `data/news/league_moves_<date>_pm.json` and not in the morning's. The four missing players were healthy, so no Out starter was hidden. Read the 3 PM roster there, or leave it | fixed on claude/afternoon-roster-status-floor (2026-12-15, owner "proceed with Fixes #'s 2 - 6"): the 3 PM table reads the 3 PM roster; PR open, not merged | `report/after-reports/avail-fallback-2026-12-15/attacker/attacker_report.json`, `notable_observations_outside_the_four_checks` |
| D-HO-2 | The status gate has no floor. Its rows are the rostered players whose Yahoo status is set (`scripts/status_feed.py` `build`); a player with no row is read as healthy (`scripts/daily_brief.py`: `av = st["availability"] if st else 1.0`); and `status_feed.py --check` passes a file with any number of rows, none included. A pull that lost the status field would read every player healthy and still pass. On season/daily the 104 status files (58 morning, 46 afternoon, 10-15 to 12-14) hold 16 to 53 rows; the afternoon files 25 to 42. Add a floor, or leave it | fixed on claude/afternoon-roster-status-floor (2026-12-15, owner pick "Fail under 10 rows"): status_feed MIN_ROWS 10. CLOSED: merged 2026-12-21 23:17Z (kit #336, 06c2353) | the files' row counts, read 2026-12-15 (`git ls-tree origin/season/daily data/status`, `len(rows)` per file) |
| D-HO-3 | Kit #327, the Runner's after-report for the runs of 12-09 to 12-11 and the run-watch install (draft, head `c898546b`, branch `claude/runner-after-report-2026-12-12`), has been open since 12-12 and no longer merges cleanly (`mergeable_state` "dirty", read 2026-12-15). It belongs to the Runner's conversation | CLOSED: merged 2026-12-18 18:55Z (06e76f2) on the owner's typed "Merge #327" | `gh api repos/nic095layson/fantasy-basketball-2026-27/pulls/327` |
| D-HO-4 | The Runner's prompt copies in `report/runner/` no longer match the scheduler. Both stored prompts were last edited 2026-12-12 (00:22Z and 00:23Z, the run-watch block of the owner's 12-11 pick); the copies date from 11-17 and 11-05. Morning: file `5f0553d0…`, scheduler `f56148f9…`; afternoon: file `f7186373…`, scheduler `d227967c…` (sha256 of the prompt plus one newline). The scheduler's copy is the live one | the copies stay until the owner's word; a refresh is mechanical (`report/main/prompt_check.py write`) | `python3 report/main/prompt_check.py check <task id> report/runner/<file>`, run 2026-12-15 |
| D-PB-1 | Two owner quotes of 2026-12-13 are not in `OWNER-PLAYBOOK.md` (the Monday review of 12-14, step 6): "I want to secure as many category wins today- who should I start or intentionally bench to statistically secure wins" and "False you can bench as many players as you want. Roster limits stand (total number of players), but you can choose to bench all players that have games if you wish" | WRITTEN 2026-12-15 on the owner's word ("proceed with fixes 2-6"): both quotes added to `OWNER-PLAYBOOK.md` §3 (the second from "you can bench", the wording the chat record and the corrections log agree on). CLOSED: merged 2026-12-17 23:29Z (kit #335, 005211b) | `report/main/chat-records/2026-12-14T1615Z-monday-review.md`; the second quote also stands in `report/corrections-log.md`, row 2026-12-13 |
| D-CL-1 | Session statements corrected in chat and not in `report/corrections-log.md`: (a) the #328 merge card (12-14 15:36Z) said "Your 12-13 totals did not change"; field-goal attempts went from 646 to 647 (corrected 15:37Z). (b) The 12-14 answers of 15:45Z and 16:15Z said the run-watch text was still to be pasted into the Runner; both Runner prompts had carried it since 12-12 00:22Z and 00:23Z. (c) The 15:45Z answer said both availability tiers were "still falling (0.779 / 0.559 at week 4)"; the healthy tier fell (0.754 at week 7), the risk tier rose (0.555, 0.561, 0.588 in weeks 5 to 7). (d) The 12-14 23:59Z defense said the card should have read "the closest, start Queta for John Collins, costs 0.036", and a plan criterion of 12-15 repeated Collins; the record says PJ Washington at 0.036 (Collins 0.037); told to the owner 12-15 01:05Z. (e) Before the #331 merge, A-12 was described in 3 places as checking "every availability"; it judges four surfaces, not the matchup board; reworded before the merge (2933c469) and told to the owner 12-15 01:05Z | WRITTEN 2026-12-15 on the owner's word ("proceed with fixes 2-6"): rows (a) to (e) appended to `report/corrections-log.md`. CLOSED: merged 2026-12-17 23:29Z (kit #335, 005211b) | `report/main/chat-records/`; `report/fits.md` (season/daily) for (c); `report/after-reports/avail-fallback-2026-12-15/a12.json` for (d); the scheduler's `updated_at` for (b) |
| D-RF-1 | A partly read roster would be trusted: the roster read counted teams, never players (system check 2026-12-22, finding 1). A pull with a rival six players short passed every step and offered Luka Doncic as a free agent; it has not happened in 111 real pulls | DECIDED 2026-12-22 by the owner ("Build both fixes"): a team under 12 players, or one player on two teams, halts the pull. Merged 2026-12-22 17:13Z (kit #350, 05fe768). Re-set the 12 if a real team carries fewer | `scripts/status_feed.py` `MIN_ROSTER`; `report/after-reports/system-check-2026-12-22/README.md` |

## Kept, not acted on (validation report 2026-12-10; council verdict 4–1, owner's order to proceed with it)

Listed so nobody re-finds them; each leaves this file by an owner decision or the record named.

| id | item | held until | record |
|---|---|---|---|
| V-F6 | Records grow about 3.3 MB a day on season/daily (two 0.81 MB deck page copies a day, unread after the day; tree 198 MB, 41 MB packed). Nothing is deleted | re-measure at the All-Star break; slim the page copies if the tree grows faster than 5 MB a day (the dissent's flip condition) | `after-report-2026-12-10-system-validation.md` F6 |
| V-F7 | Kit main is 946 commits behind season/daily (12-10); main's accuracy card stops at week 1 | a merge of season/daily into main, on the owner's order only | same, F7 |
| V-F9 | `scripts/lineup_check.py`: run by no scheduled task and read by no script | season end: retire or keep, owner's call | same, F9 |
| V-F10 | `threes_line` and `minutes_line` dated JSON records: no code reads them | season end: stop writing or keep, owner's call | same, F10 |
| V-F11 | Six disabled scheduled tasks from finished work; kept because deleting a task also deletes every session it started | season end, owner's call | same, F11 |
| V-N1 | Two name mismatches, neither changes advice: 78 of 2,164 rows of the injury-tag record are not scored because of a "Jr." or a short name (Jaren Jackson Jr. 49 of them), and Christian Anderson's 2026-11-30 game is filed under "Christian Anderson Jr.", so his season total misses one game | the offseason (feature freeze, 2026-12-21) | `data/status/tag_outcomes.jsonl` and `data/actuals/2026-11-30.json` on season/daily, read 2026-12-28 |
| V-OLD | The DISPUTED and OPEN rows above dated 2026-10-13 to 10-27 predate the season and have not been reviewed since 10-29; none is closed here (only the owner or a settling record closes a row) | an owner review: close, keep or re-date each | same, F8 |

## Owner inputs requested, not yet received

| asked | what | for |
|---|---|---|
| 2026-10-15 | Week 1 final scoreboard (categories won), after 10/25 | `weekly_preview.py --score 1` |
| 2026-10-15 | Fresh rosters/status paste on brief mornings (Yahoo page) | `daily_brief.py` |
| 2026-10-15 | Reseeding semantics (assumed: best remaining seed v worst) | `data/league_settings.json` |
| 2026-10-15 | The other ten teams' weekly pairings (only the owner's 17 opponents were supplied; the sim pairs the rest at random) | `league_sim.py --schedule` |

## Closed (the record that closed each)

| id | closed | record |
|---|---|---|
| D-RR-1 | 2026-10-27, owner ("Close both"): the Hunter season override is merged | kit PR #166, merge d4cde27 (2026-10-22) |
| D-GP-3 | 2026-10-27, owner ("Close both"): the 2022-23 to 2024-25 weekly totals are merged | kit PR #164, merge 46984bb (2026-10-22) |

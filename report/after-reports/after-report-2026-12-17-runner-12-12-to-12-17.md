# Runner after-report: daily runs 2026-12-12 to the 2026-12-17 morning

Pull window: 2026-12-12 → 2026-12-17 (Runner conversation, session model A; records on season/daily 0a55b16 to ded3b78; morning scheduled-task read-back 2026-12-17).

**Owner's request (2026-12-17).** "Provide after report for main"

**Method up front.** The window runs from the run after the last Runner after-report (PR #327, which covered 12-09 to 12-11) to the latest run: eleven scheduled runs, 12-12 morning through 12-17 morning. Every run figure is read from the season/daily records: `report/briefs/morning_report_<date>.md`, `afternoon_report_<date>.md`, `title_watch_<date>.json`, and `git log origin/season/daily`. The run-watch verdicts were re-run read-only for all eleven runs on 2026-12-17 (`scripts/run_watch.py --ref origin/season/daily`). The matchup-live cause (F6) was traced in this session's own transcript file and in `scripts/matchup_live.py`. Nothing in the engine was re-run or changed.

**Verdict. Eleven of eleven runs passed and were pushed and published (deck v140 to v150). The 12-17 morning carries one non-fatal failure: the matchup-live step halted. The cause is a parser gap, not missing data (EVIDENCE: F6). FantasyBot now returns the outlook as prose text and puts the structured record in `mcpMeta.structuredContent`, which `matchup_live.py` does not read. The 12-17 morning report gave the wrong cause ("came back as a prose sentence, not the structured record"); this report corrects it. #327's D2 is done: the morning task unshallows the deck repo, and the method line has read "deck engine ecb60cb" since 12-16.**

Runner impact: prompt edit, read back. On 2026-12-16 the owner asked for the morning task's step 1c to unshallow the deck repo ("Update the morning task's step 1c"). The stored prompt now reads `fetch --unshallow` with a full-history `git clone` fallback, and no longer contains `--depth 1` (EVIDENCE: get_trigger trig_01V43JtVvW6teWGmwt17dPVw, read 2026-12-17; updated_at 2026-12-16T00:19:40Z; next_run_at 2026-12-18T12:40:00Z, enabled). The afternoon task was not touched. Its full text was not diffed against the earlier version (NOT-ATTEMPTED; the update copied the owner's pasted prompt, and only the three properties named here were read back).

Pool rows touched: none

## 1. The runs

| run | commit on season/daily (evidence) | verdict | deck |
|---|---|---|---|
| 12-12 morning | 0a55b16 | MORNING PASS, 23 steps; title 23.1% (+0.3) | v140 |
| 12-12 afternoon | 18de783 | 12/12 rosters; ledger rows re-created (F1) | v141 |
| 12-13 morning | 7fb5c07 | MORNING PASS, 24 steps; title 23.5% (+0.4) | v142 |
| 12-13 afternoon | 79fd647 | 12/12 rosters; Haliburton and Queta Q to O | v143 |
| 12-14 morning | 68f7b2c | MORNING PASS, 27 steps (Monday); title 22.6% (−0.9) | v144 |
| 12-14 afternoon | 59efbdb | 12/12 rosters; Queta tag cleared | v145 |
| 12-15 morning | 69de01f | MORNING PASS, 23 steps; title 27.1% (+4.5, MOVED) | v146 |
| 12-15 afternoon | 89e412c, 7696fc7 | 12/12 rosters; part 2 corrected a note (F3) | v147 |
| 12-16 morning | 8dde5fa | MORNING PASS, 23 steps; title 24.8% (−2.3, MOVED) | v148 |
| 12-16 afternoon | c0479e7 | 12/12 rosters; White and Washington to out | v149 |
| 12-17 morning | ded3b78 | MORNING PASS, 23 steps; title 25.3% (+0.6); matchup live HALT (F6) | v150 |

Title figures are `title_watch_<date>.json` `title` and `delta`, rounded to one decimal. Each band was ±0.82 to ±0.86. For every publish, the built deck bytes were found in the live page. Run watch, re-run 2026-12-17: ten PASS and one ALERT. The ALERT was "am 2026-12-17: morning PASS but 1 step failed: matchup live", and it sent one push notification. The two MOVED nights (12-15 and 12-16) are traced in PR #334 and in after-report-2026-12-16-title-drop.md, and are not re-analysed here.

## 2. Findings

| # | finding | evidence |
|---|---|---|
| F1 | 12-12 afternoon: the run's report/run-ledger.jsonl edits were discarded with `git checkout` before the commit, a habit carried over from after-report branches. The rows were re-created by re-running league_live and status_feed --check. The non-idempotent league_live outputs were restored byte for byte from the first run. Since 12-12 the ledger is staged with each run's commit (each run's `git diff --cached` lists report/run-ledger.jsonl). | afternoon_report_2026-12-12.md "Process error (disclosed)" |
| F2 | 12-14 morning: the dated team-11 get_roster call went out in one batch with the matchups, free-agent, standings and outlook calls. The stored prompt says that call goes "on its own". All returned data. No repeat in the later runs (each report says "called on its own"). | morning_report_2026-12-14.md "Process note"; morning_report_2026-12-15/16/17.md |
| F3 | 12-15 afternoon: the report's note said Gillespie, White and Washington had been "scored active". The part-2 commit corrected it to: the morning waiver pairs used the morning tags. The run watch had already run on 89e412c. | commit 7696fc7; afternoon_report_2026-12-15.md last note |
| F4 | 2026-12-16 00:17Z: a copy of the morning prompt arrived about 12 hours early. ESPN showed the 12-15 games still scheduled, so the run stopped before any Flaim call or write. The owner picked "Leave it to 12:40", and the scheduled 12:40Z run went normally. The guard that applied: box_pull reads only finished games, so a run before games end would record a 0-game day and still PASS. | this session's transcript; morning_report_2026-12-16.md |
| F5 | The step-1c scheduled-task edit (Runner impact line) was made before plan-gate and adversarial-verify were loaded. The Stop hook caught it, both were loaded afterwards, and the owner was told. Same pattern as #327 F6. | this session's transcript; get_trigger read-back 2026-12-17 |
| F6 | 12-17 morning, matchup live: "MATCHUP LIVE: HALT — no get_matchup_outlook response in the transcript; no record written". The 12-17 outlook result in the transcript carries the structured record as an object at `mcpMeta.structuredContent`, with keys including `leagueName`, `myLeftToPlay` and `final`. Its text content is now a prose summary. The 12-16 result carried the record as a JSON string in `message.content[0].content` and `toolUseResult`. `extract_outlook()` only parses strings that contain `"myLeftToPlay"`, so it never reaches the object. The data was delivered; the reader missed it. The 12-17 morning report's cause line ("came back as a prose sentence, not the structured record") is wrong on that point. | session transcript lines at 2026-12-16T12:41:51Z and 2026-12-17T12:41:48Z (field paths walked with Python); `scripts/matchup_live.py` lines 32-58; morning_2026-12-17.json step "matchup live" tail |
| F7 | The 12-17 waiver scan: Caruso for Queta dropped from +1.6 (12-16) to +0.4, and neither 12-17 pair clears the sampling band. The brief marks Queta HOLD (21 straight starts). Reported to the owner as options; nothing acted on. | brief_2026-12-17.md waiver lines; morning_report_2026-12-17.md |

## 3. Bounds

Out of scope by design: the 12-15 and 12-16 title moves (PR #334, after-report-2026-12-16-title-drop.md); the 12-13 bench-slot error (PR #328); the owner's interactive lineup questions of 12-15 (Queta bench, Gillespie start), which are answers, not Runner records; any engine figure re-run; writing the matchup_live fix (a code change, D1).

In scope and unverified: whether FantasyBot's format change is permanent or a one-off (NOT-ATTEMPTED; one day of evidence, and tomorrow's 12:40Z run is the next sample). Whether any other kit reader parses FantasyBot text content the same way (NOT-ATTEMPTED; the morning prompt makes only the outlook call while Flaim is complete, so no other FantasyBot reader ran in the window). The afternoon prompt's text against its earlier version (NOT-ATTEMPTED; not edited in the window).

## 4. Next steps (owner decisions)

| decision | options (recommended first) |
|---|---|
| D1: matchup_live reader | 1. Approve a small fix: `extract_outlook()` also reads an object carrying `myLeftToPlay`, such as `mcpMeta.structuredContent`, plus a red-first test on both the 12-16 and 12-17 record shapes (Recommended). 2. Wait one more morning to see whether the format holds, then decide. 3. Retire the matchup-live step and use Yahoo's gamesRemaining from the Flaim pull. |
| D2: the 12-17 morning record | 1. Append a correction line to morning_report_2026-12-17.md on season/daily and a row in report/corrections-log.md, pointing to F6 (Recommended). 2. Leave the record as it is; this report carries the correction. |
| D3: governors before scheduled-task edits (F5, second time) | 1. No rule change; plan-gate first on any task edit, as RULES already says (Recommended). 2. Add a hook that blocks update_trigger until plan-gate is loaded. |
| D4: this report | 1. Merge on your word; report only, no code (Recommended). 2. Leave it open as a draft. |

## Watchlist

- Tomorrow's 12:40Z morning: does the outlook still carry its record only in `mcpMeta.structuredContent`? (F6)
- Oubre clears waivers on 2026-12-18 (Yahoo waiverDate); the next scan rescores him against Queta. (F7)

## Open-item receipts

No open item in OPEN.md is closed by this report. #327 D2 (engine fingerprint) is resolved by the owner's step-1c edit: the brief method line read "deck engine ecb60cb" on 12-16 and 12-17 (EVIDENCE: brief_2026-12-16.json and brief_2026-12-17.json `method.engine`).

## Repeat-name market check

Not applicable: no player-market refresh in this report; see the day's morning reports for the waiver scans.

## 5. Provenance

Runner conversation (session model A), 2026-12-17; branch `claude/runner-after-report-2026-12-17` off main 28628a6. Re-verify: `git log origin/season/daily --oneline --since=2026-12-12`; `python3 scripts/run_watch.py --date <d> --phase am|pm --ref origin/season/daily` for each date; get_trigger on the morning task; F6: walk the 2026-12-17T12:41:48Z transcript line for the key `myLeftToPlay`.

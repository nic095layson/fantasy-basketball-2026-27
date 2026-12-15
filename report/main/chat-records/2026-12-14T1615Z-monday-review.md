# Old MAIN chat, 2026-12-14T16:15:11.993Z (verbatim)

Context: The scheduled Monday upkeep review fired at 2026-12-14 16:13Z (prompt: ../tasks/monday-upkeep-review.txt).

Extracted mechanically from the old MAIN session's transcript (message uuid `815abd85-d3a7-4533-84c4-93321943459f`); the text below the line is byte for byte what the session showed the owner, sha256 `bd71e2fb03772d036ec0b346dee8a0daa6192ba6d7e24754eff77a1f07e2a3f1`. It is a chat answer, not a gated record: its numbers were not re-run for this copy. Known errors in it are listed in OPEN.md row D-CL-1, not fixed here.

---

**Monday review (12-08 to 12-14, read only): the system is healthy. Three pieces of roster advice from this week aren't on the session log yet, so you have one decision: which of them to back-fill.**

| # | What I checked | What I found | Evidence | Cost |
|---|---|---|---|---|
| 2 | Health | All 7 morning runs passed. Two runs (12-09, 12-10) flagged a non-fatal failure in the manager-log step, which **#321 removed on 12-10**; none since. Every afternoon check from 12-08 to 12-13 is in. No step ran on old data. | The morning run records for 12-08 to 12-14, run-ledger | None open |
| 2 | Monitoring | The two automatic watchdogs are still off. You chose "fold into Runner"; the paste is still to do. | Your 12-12 pick | A Runner failure would go unnoticed until someone looks |
| 3 | Forecasts | **Your matchup forecast:** week 7 gave you 61.9% and you won 8–1. Its error score is 0.161, against 0.264 for the comparison baseline. **League forecast:** worse than a coin flip two weeks running (week 7: 0.279 flat vs 0.280 real games). **Points per game:** the in-season line missed by 2.73 points in week 7 (preseason line: 3.34). Week 7 had two weeks of games, which makes per-game averages steadier. **Draft check:** you rank 1st (41–22–0); rank agreement 0.772 across 295 players. | `accuracy.md`, `draft_check_2026-12-14` | Watch item: league forecast |
| 3 | Settings drift | Players are playing fewer games than the model assumes: healthy 0.754 against a floor of 0.80, injury risk 0.588 against 0.65. The week-7 shock jump is an artifact, traced today. | `fits.md`; today's trace | Your decision on the week-7 fit is still open |
| 4 | **Kit vs your own moves** | **Too few to tell.** There's 1 comparison so far, and your move came out better (owner − kit = +2.46). Separately, against its own suggested drops, the kit was right 10, wrong 9, too close 4 (23 graded; 8 / 7 / 3 once repeated calls are counted once). | `scorecard.md` | — |
| 5 | Corrections not yet logged | **1.** My #328 merge card said "your 12-13 totals did not change." In fact field-goal attempts went from 646 to 647; I corrected it in the same turn. **Pattern:** 5 of the 6 rows since 12-05 are a fact or rule taken from an assumed model instead of the record: Cup schedule, Haliburton's return date, who reads the manager log, team ID, bench slots. | `corrections-log.md` | Small |
| 6 | Playbook | Not yet in OWNER-PLAYBOOK: 12-13, "you can bench as many players as you want. Roster limits stand (total number of players), but you can choose to bench all players that have games if you wish". Also 12-13, "I want to secure as many category wins today- who should I start or intentionally bench to statistically secure wins". That's your Sunday play: protect a lead by benching. | Transcript of 12-13 | — |
| 7 | Advice not on the log | 3 rows, below | `session.jsonl` ends at S-2026-12-01 | Untracked advice can't be graded |
| 8 | Playoff weeks | Skipped by its own rule until 2027-01-25 | — | — |

**The three missing rows:**

| Date | Advice | Figures quoted | Your words |
|---|---|---|---|
| 12-08 | Hold; Champagnie for Queta judged a small edge but maybe the wrong drop | +1.2 title if IL players never return / +0.7 if they return; +0.11 categories | Nothing on this point |
| 12-10 | Stand pat (recommended); Sheppard for Queta as the option | +0.24 categories, season −0.09; **no title figure** | "Stand pat today" |
| 12-13 | Harris for Gillespie (recommended) | +0.4 title; Queta +1.0, PJ −0.5, Spencer −2.3 (±0.7) | "2" (wait one game); MAXEY then picked Harris up |

Proposed command for the 12-13 row, in the format `decision_log.py --session` takes:
```bash
python3 scripts/decision_log.py --session --date 2026-12-13 --add "Tobias Harris" --drop "Collin Gillespie" --d-title 0.4 --alternatives '[{"add":"Tobias Harris","drop":"Neemias Queta","d_title":1.0},{"add":"Tobias Harris","drop":"PJ Washington","d_title":-0.5},{"add":"Tobias Harris","drop":"Cam Spencer","d_title":-2.3}]' --made-at 2026-12-13T16:41:07Z --backfilled --note "Back-filled 2026-12-14 (Monday review). package_scan, 10,000 seasons x 2 seeds, Harris counted healthy from 12-14 (pull status O cleared on ESPN 12-13); noise ±0.7. Owner's words: '2' (wait one game). MAXEYDRIVERBMYSHRINK4THEHR added Harris before the 12-14 pull."
```

**Caveats:**
- The two hold rows (12-08, 12-10) can't go through `--session`: the script requires an add or a drop and refuses a hold. An earlier hold row (S-2026-11-27-01) exists, but I didn't check how it was written.
- The 12-10 row has no title figure, which is the gap Lesson 25 warns about.

**Options:**
1. **Write the Harris row only (Recommended):** the command line supports it, and it carries a title figure.
2. **Write all three:** the two holds would need the same path S-2026-11-27-01 used, which I'd check first.
3. **Write none.**

Which back-fill rows should go on the session log?

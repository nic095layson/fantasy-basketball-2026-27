# Separate attacker on attack A-12 (2026-12-15)

The owner's pick of 2026-12-15, "Run separate attacker (Recommended)": attack A-12 (`scripts/redteam/avail_consistency.py`,
records one folder up) was re-implemented from its rule alone by an attacker that had not read the code (red-team skill,
step 2). The rule it was given: a player the build's status file lists has its availability; one it does not list is
healthy (1.0). Exact agreement with A-12 was the only PASS.

**Result: exact agreement.** `python3 compare_a12.py` (this folder), run twice on 2026-12-15:

```
ATTACKER VS A-12: PASS — 45 pages, 33 table, 2 out-today false, 0 out-today missing, 0 start/sit, 582 rows checked, 2 set aside, 23 pages contradicted; 12-14 pair 3 -> 0, identical on both sides
```

| Check, 45 published afternoon pages (10-29 to 12-14; 11-15 and 12-07 have no page) | A-12 | Attacker |
|---|---|---|
| Today's games rows that contradict the page's own status file | 33 | 33, the same 33 (player, shown, rule) |
| Out-today card: a player called Out whom the file says is healthy | 2 (Ty Jerome 11-21, Derrick White 11-22) | the same 2 |
| Out-today card: an Out starter it misses | 0 | 0 |
| Start/sit card contradictions | 0 | 0 |
| Table rows checked / set aside (player no longer on the roster) | 582 / 2 | 582 / 2 (Cameron Johnson 11-17, Andrew Wiggins 11-23) |
| Pages with at least one contradiction | 23 | the same 23 |
| 12-14 pair: as published, then re-built on the fixed code | 3 (Irving, Queta, Haliburton), then 0 | 3, the same, then 0 |

A-12 also judges two things outside the attacker's brief: M (the best swap the card hides; one, on 12-14) and B (bench
reasons; none). No page is contradicted by M or B alone, so the two page counts compare like for like.

## Files

| File | What it is |
|---|---|
| `attacker_report.json` | The attacker's record: method, totals, the 12-14 pair, 7 ambiguities and how it resolved each, 46 page records (45 published and the re-built 12-14 page) |
| `check_pages.py`, `pass1_reports.json`, `raw_extraction.json` | Pass 1: each page rendered in headless Chromium with no network, the four cards read from the Today pane's text, the checks made |
| `check_pass2.py`, `pass2_results.json` | Pass 2: the same checks re-implemented on the page's serialized DOM (Python `html.parser`); its record says it agrees with pass 1 on all 46 pages |
| `build_report.py` | Writes `attacker_report.json` from the two passes |
| `selftest/` | The attacker's known-answer inputs: mutated copies of status files (T1 table, T2 out-today missing, T3 out-today false, T4 start/sit, T5 card absent) that, by its record, made each detector fire in both passes; and its second full run (`run2.log`, `*.run1.json`). `pass1_reports.run1.json` is byte-identical to `pass1_reports.json` (checked 2026-12-15); `attacker_report.run1.json` predates the narrative fields added afterwards (`method` notes, the notable observations), and its other fields are equal |
| `compare_a12.py` | This session's comparison with A-12's records: exact, or FAIL. `--selftest` changes one value on each side and in the pair, in memory, and each must FAIL |

## Inputs (not copied here)

The scripts read `history/` and `pair/` beside them. `history/` held the 45 pages (`report/season/deck_<date>_pm.html`) and
their status files (`data/status/status_<date>_pm.json`): all 90 are byte-identical to `origin/season/daily` (checked
2026-12-15). In `pair/`, the published page and its status file are the same season/daily files. The re-built page
(`rebuilt_2026-12-14_pm.html`, sha256 `7be5986d5d41a7cc79f7b0a181f691d9f5394a5666bd205e77a6342869b2558f`) is not on any
branch. A re-make on 2026-12-15 (a detached worktree at `59efbdb0`, the kit's `scripts/` of main `3eeee1f2` copied in,
`season_deck.py --date 2026-12-14 --phase pm`) differs from it only in the embedded `generated_utc` (the build time).
Every other byte of the page is identical.

## Findings outside the four checks (the attacker's `notable_observations_outside_the_four_checks`)

| Finding | Where it stands |
|---|---|
| The 3 PM page's Today's games table lists the 5 AM roster: four players with a game who joined after 5 AM were missing (Cam Spencer 11-16, Ziaire Williams 11-17, Collin Gillespie 11-23, Jaden McDaniels 12-10), and Ty Jerome showed on 12-10 after his IL move. All four were healthy | OPEN.md D-HO-1 |
| A player in a starting slot and in the bench note on the same page (11-27 Collin Gillespie and PJ Washington; 12-14 Gillespie) | The defect kit #329 fixed (merged 2026-12-14): the 3 PM bench line now reads the same record as the lineup |
| On 30 of the 33 contradicting rows, the same page's matchup board showed the rule's status | The board is not judged by A-12 (its four surfaces are named in its docstring) |
| No Out-today card on 11-02, though Kyrie Irving (Out) started | The card shipped in commit `6fbea004` (2026-11-03 00:02Z), after that page was built; A-12 does not judge a page older than a card |

## Errata in the attacker's record (found 2026-12-15, the record itself left as made)

The `inputs` field abbreviates two hashes wrongly: the published page is `ab273d6e…26b7a0` (it wrote `ab273d6e...b2558f`,
whose tail belongs to the re-built page) and the status file is `3ed473f4…494a6f` (it wrote `...094a6f`). The byte
identities it states are true (checked with `cmp` and `sha256sum`); only the abbreviations are wrong.

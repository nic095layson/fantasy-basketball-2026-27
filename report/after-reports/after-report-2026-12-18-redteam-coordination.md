# Red-team after-report: what has been breaking in MAIN and the Runner, and the fixes

Pull window: 2026-12-12 → 2026-12-18 (no league pull; kit main 005211b, season/daily records and this MAIN session's transcript, read only, 2026-12-18; two read-only FantasyBot calls, get_matchup_outlook 2026-12-17 and get_my_roster 2026-12-18, to observe the result shape).

**Owner's request (2026-12-18).** "Identify what has been breaking in MAIN and Runner. Red team analysis and implement effective and meaningful fixes to prevent future occurrences"

**Method up front.** Failures were counted from records, not recalled:
- `git log --all --since=2026-12-12` for the merge-main-and-rerun-gates commits;
- this MAIN session's transcript for the hook refusals, de-duplicated by minute;
- the season/daily `report/run-ledger.jsonl` for every non-PASS row since 2026-12-01;
- `report/corrections-log.md` rows by date.

The merge-gate refusals were replayed by running `hooks/turngate.py` on the session record up to the refused call. Each fix is red-first: its tests fail on the old code and pass on the new. The fixed readers were also run on the real FantasyBot result lines in this session's transcript. Two owner picks shaped the fixes on 2026-12-18: "Per-branch file" for B1, and "Keep no rule change" for B3.

**Verdict. The Runner's own runs are sound: since 12-01 the run ledger has five non-PASS rows (three frozen manager-log steps, one stale attack record, one matchup-live HALT, fixed in #341). What breaks is the layer around the runs: how PRs share files, how merge words are read, and how readers parse a data source that changed its format. Three fixes are implemented (B1, B2, B4). B3 is left as the owner chose. B5, B6 and B7 are flagged with options.**

Runner impact: none. No Runner prompt and no scheduled task is edited by this PR. After it merges, the Runner's morning reads FantasyBot's new roster shape on the fallback path (B4) through the code it merges from main at step 2.

Pool rows touched: none

## 1. What broke (evidence measured 2026-12-18)

| # | failure | evidence (source, read 2026-12-18) | root cause |
|---|---|---|---|
| B1 | Every merge into main breaks every other open PR | 20 "Merge main … rerun gates" commits across branches since 12-12, after five merges (#338, #339, #341, #340, #335); five rounds of scheduled-task re-pins; one gate FAIL caused by a re-merge (#337, A-12, 12-16) (`git log --all`) | Every PR rewrote the one root `gates.json`, a file with no merge driver (`scripts/test_merge_drivers.py` NoDriver pins that it conflicts) |
| B2 | The owner's merge clicks were refused | 4 distinct merge-word refusals in this session's transcript, de-duplicated by minute (#338 ×1, #339 ×2, #341 ×1; the raw text count of 10 includes echoes). Replaying the #341 refusal: the card answer "Merge #341 now, re-pin (Recommended)" was read as `revoke`. The same holds for "Merge #339 at ad023c0 (Recommended)" (`turngate.card_ops`, run 2026-12-18) | The gate grants only on a plain order option, by policy. The options carried a head sha or a follow-up step. The refusal text said only "ask with a card whose merge option names #N", which had been done |
| B3 | Governors loaded after an outward act | 6 distinct Stop-hook GOV-ENFORCE catches in this session (transcript, by minute); the Runner, twice (#340 F5) | The act follows the owner's word in the same breath; the hook catches it after the fact. The owner chose "no rule change" (12-17 for the Runner, 12-18 for MAIN) |
| B4 | Readers break when a source changes its result format | FantasyBot's text is now prose, and the record is an object at `mcpMeta.structuredContent`: get_matchup_outlook observed 2026-12-17, get_my_roster 2026-12-18. matchup_live HALTed on 12-17 (fixed in #341). On the real get_my_roster line, the `league_live` fallback reader returns `None`: broken today, though unused while Flaim is complete | Every transcript reader parsed JSON text only |
| B5 | Sessions act on different decisions | #340 merged on 12-17 at 23:27Z, while the owner's D4 pick recorded in MAIN was "after 12-28". The pick behind the Runner's correction-log row of 12-17 differs from D2 "Leave as is" recorded in MAIN (PR #340 commits 6377de4, ce33e1e) | No decision record shared across sessions. The owner may change a pick; MAIN learns of it only when its pins break |
| B6 | An attack record goes stale on an unrelated change | A-12 STALE after #339, a display-only change to `season_deck.py` (gate FAIL on #337, 12-16) | A-12 fingerprints the whole file |
| B7 | Statements of cause made without a check | 8 corrections-log rows dated 12-13 to 12-17 (`report/corrections-log.md`) | Claims from memory; each was caught and logged under the existing rules |

No figure in this report comes from a model with judgment constants: every count above is measured from a record, so red-team's two error bars do not apply (INFERENCE: proportionality rule of the red-team skill).

## 2. Fixes implemented (this PR)

| fix | change | test evidence (run 2026-12-18) |
|---|---|---|
| B1 | `scripts/gates.py` writes `gates/<branch>/gates.json`. The old habit `--out gates.json` lands there too; any other `--out` is used as given. `--verify` and `--quote` read the branch's record. On a detached checkout they read only the record whose base commit is HEAD or HEAD's first parent. RULES 7's wording is updated | `PerBranchRecord`: 6 tests, 5 red on the old runner. Two branches' records merge into main with no conflict, and a detached checkout of main's merge commit finds no record (verify FAIL). Gates, claims and merge-driver suites: 33 tests OK, twice |
| B2 | The merge gate's refusal now says to write the option as "Merge #N" or "Merge #N (Recommended)", with a sha or follow-up in the description. The policy is unchanged | `hooks/selftest-turn-gates.py`: 4 new cases (2 pins of the incident, 1 control, 1 check of the refusal text, which was red before the change); 1449 of 1449 pass, twice. `selftest-mutations`: 562 caught, 0 survived |
| B4 | `scripts/league_live.py` takes this league's roster or team object itself, as matchup_live has done since #341 | `StructuredContent`: 3 tests, 2 red on the old reader. On the real 12-18 get_my_roster line: old reader `None`, new reader 15 rows with 5 Out tags. 139 tests across eight suites OK |

## 3. Bounds

Out of scope by design:
- B3, by the owner's pick.
- Narrowing A-12's fingerprint (B6): what counts as a change A-12 must re-judge is a judgment call, so it is left as a decision.
- A shared decision record (B5): a new mechanism, so it is left as a decision.
- Moving the four open PRs (#333, #334, #336, #337) to the per-branch file: that would move their pinned heads.

In scope and unverified:
- FantasyBot's get_league_team shape. NOT-ATTEMPTED: not called, to spare the daily limit. The B4 fix assumes it keeps the keys of its old text form (`mode`, `found`, `teamName`), as the two observed tools kept theirs (INFERENCE).
- Whether Flaim will move its records the same way. NOT-ATTEMPTED. Flaim still returns JSON text: the Runner's daily Flaim pull PASSes. Its reader walks only `message`, so a move to `mcpMeta` would be missed; that is named here, not fixed.
- `hooks/selftest-reminders.sh` fails one case ("session-doctrine compact left a sentinel in place"). It fails the same way on main 005211b (ATTEMPTED: run on both 2026-12-18), so it is not this PR's; it was not diagnosed.

## 4. Next steps (owner decisions)

| decision | options (recommended first) |
|---|---|
| D1: this PR | 1. Merge on your word (Recommended). Code, tests and RULES 7 wording; one record per branch from the next gate run on. 2. Leave it open. |
| D2: B5, one decision record | 1. A dated "Owner picks" section in OPEN.md that every session reads at start and appends to when you pick; scheduled merge tasks also stop when a PR is not mergeable (Recommended). 2. No change: tasks already stop on a moved head or a conflict. |
| D3: B6, A-12's fingerprint | 1. Leave it: one rerun per change to `season_deck.py`, about 2 minutes (Recommended). 2. Fingerprint only the functions A-12 judges. |
| D4: the four open PRs | 1. Leave them on the root `gates.json` until they merge; the conflicts end with the last of them, #337 on 12-28 (Recommended). 2. Move them to the per-branch file now, which needs a re-pin of three tasks. |

## Watchlist

- The first gate run after this merges writes `gates/<branch>/gates.json`; check that it lands there.
- The next morning with an incomplete Flaim pull: the FantasyBot fallback should now read the object shape.

## Open-item receipts

No open item in OPEN.md is closed by this report.

## Repeat-name market check

Not applicable: no player-market refresh in this report.

## 5. Provenance

MAIN session (session model A), 2026-12-18; branch `claude/redteam-coordination-fixes` off main 005211b, commits 58ac05d (B1), 82b95b9 (B2), 8cd3fe2 (B4). Re-verify:
- `git log --all --since=2026-12-12 --format=%s | grep -c "rerun gates"`;
- `python3 -m unittest scripts.test_gates_runner scripts.test_league_live`;
- `python3 hooks/selftest-turn-gates.py`;
- the B2 replay: `turngate.card_ops` on the option "Merge #341 now, re-pin (Recommended)".

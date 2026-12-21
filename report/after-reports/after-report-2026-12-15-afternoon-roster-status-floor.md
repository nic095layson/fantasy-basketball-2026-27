# After-report 2026-12-15: the 3 PM Today's games table and the status-row floor (D-HO-1, D-HO-2)

Pull window: 2026-12-15 → 2026-12-15 (no pull: kit main ae0642f5, season/daily records read only).

Runner impact: code-only. The afternoon deck build and the status gate change; neither prompt changes.

Pool rows touched: none

**Request (owner, 2026-12-15):** "Can you please also proceed with Fixes #'s 2 - 6?" Fix 5 on the health report
was D-HO-1 (the 3 PM table lists the 5 AM roster) and D-HO-2 (the status gate has no floor). On the card the owner
picked "Fail under 10 rows" for D-HO-2 and "New claude/ branches (Recommended)" for the branches.

**What was analysed:** kit main at the branch point. `scripts/season_deck.py` (build, the Today's games card),
`scripts/status_feed.py` (check, main). season/daily for the replay and the floor's basis (fetched 2026-12-15).

**Method and verification:** red-first tests, then the change. The full suite was run. The floor was replayed on
every status file on season/daily. The real 12-10 afternoon (commit 82e5ebc6) was rebuilt with the new deck code.

**Headline:** the afternoon page's Today's games table now lists the 3 PM roster: a player added after 5 AM appears
with today's game, a player moved to IL after 5 AM leaves the table, and the record names him (`refresh.to_il`). The
status gate now fails a file with fewer than 10 rows; all 105 status files on season/daily pass it.

## 1. D-HO-1: the afternoon table

| | Before | After |
|---|---|---|
| Source of the 3 PM table | the 5 AM brief's `today` rows | `today_now`, built in `build()` from the 3 PM roster (phase pm only) |
| Player added after 5 AM | missing | a row built the brief's way: team from the roster, today's game from the dated schedule ("@ H" / "vs V"), games left from today to the week's end (`co_gm.games_left`, `co_gm.week_of`) |
| Player moved to IL after 5 AM | still listed | left out, as the brief leaves IL slots out; named in `refresh.to_il` |
| Player dropped after 5 AM | listed, marked by the gone chip | unchanged (the brief row is kept so the chip still marks it) |
| Morning page | brief rows | unchanged: no `today_now` key, the page reads `b.today` |

The status on each row still comes from this build's status file (`avail_now`, owner 2026-12-14), as before.

**Replay (EVIDENCE):** the 12-10 afternoon rebuilt at season/daily 82e5ebc6 with the new `season_deck.py` printed
`SEASON DECK: PASS — 2026-12-10 (afternoon refresh) … render: 7 tabs, 0 page errors`. The brief's 13 rows held Ty
Jerome and not Jaden McDaniels. `today_now` holds 13 rows: McDaniels `MIN @ SAC`, games left 2, and no Ty Jerome.
`refresh.to_il` = `["Ty Jerome"]`. The schedule row is `2026-12-10,7,MIN,SAC`.

**Tests:** `AfternoonRefresh` gained a 3 PM fixture and 3 tests.
- Two were red on the old code: the data test failed and the render test errored.
- The morning test is a guard, not red-first. The old code had no `today_now` either.
- The fixture first broke the morning test, because a morning build refuses a rostered player who is not on the
  board. That test now builds from the plain fixture.

## 2. D-HO-2: the floor

- `status_feed.MIN_ROWS = 10`. `gate(rows)` = the floor, then the existing receipt `check(rows)`. `main --check` now calls `gate`.
- Basis: the 104 files of 10-15 to 12-14 hold 16 to 53 rows (OPEN.md D-HO-2). The replay on 2026-12-15 read 105
  files (the 12-15 morning file included): `105 STATUS GATE: PASS`.
- Tests: class `Floor`, 5 tests, red before the change (errors=5).
- The existing ledger test wrote a 0-row file and expected PASS. That is the case the floor now refuses, so its
  fixture now holds 10 dated rows; what it tests (one ledger row when run alone) is unchanged.
- **Runner impact:** the morning "status feed" step is fatal. A pull that returns fewer than 10 status rows now stops
  the morning run instead of reading every player healthy. The afternoon's check is non-fatal, so there it reports a
  FAIL.

## 3. Two follow-on changes the first full suite asked for

The first full run read 1,407 tests with 2 failures. Both test files pass on clean main, so both failures were this
change's:

| Failure | Cause | Change |
|---|---|---|
| `test_constants_registry` LiveEngine | `status_feed.MIN_ROWS` is a new live constant, not registered | registry row: status `uncalibrated`, decision D-HO-2, basis above; a gate, not read by the simulator, so no title band |
| `test_redteam_avail` A12 "no table row" | the test emptied the brief to empty the table; the 3 PM table now reads the roster | the test also puts the owner's players in IL slots. The A-12 checker (`scripts/redteam/avail_consistency.py`) now reads `today_now` when the page carries it, so it judges the rows the page shows |

The checker change is a blocking dependency, not an extra. Without it, A-12 would judge a 3 PM page's "has a game
today" against the 5 AM rows the page no longer shows.

## 4. Bounds

- **Out of scope by design:** the 3 PM lineup, waiver pairs and title odds stay the 5 AM run's (owner 2026-10-28).
  Only the Today's games table changed.
- **In scope and unverified:** the threshold of 10 is the owner's pick, set under the smallest file seen (16). A
  real league day with under 10 flagged players would now stop the morning run. That case was not seen in 105 files
  (NOT-ATTEMPTED beyond that record).

## 5. Decisions for the owner

None new. The merge is by the owner's word, per the merge law.

## 6. Provenance

The main session of 2026-12-15, session model A. Replay worktree at season/daily 82e5ebc6, in scratch, not committed.

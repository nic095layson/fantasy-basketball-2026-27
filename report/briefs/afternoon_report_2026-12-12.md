# Afternoon check — 2026-12-12

- T0 2026-12-12T23:13:30Z. Branch: season/daily reset to origin; merge of origin/main already up to date; no stash.
- Flaim: 12 of 12 rosters returned data, each called on its own, one at a time; no retries; FantasyBot not needed.
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-12_pm.json; 6 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kris Murray (SNOWTIME WHITE WALKERS, SG), Charles Bassey (Podz save the league, C), Caleb Martin (Podz save the league, IL), Ousmane Dieng (MAXEYDRIVERBMYSHRINK4THEHR, SF), Danny Wolf (MAXEYDRIVERBMYSHRINK4THEHR, BN), Matisse Thybulle (John's Cool Team, SG)
- League moves since the morning state (LEAGUE MOVES: PASS — 1 team(s) changed, 2 move(s)): Thompson Telepathy added Kevin Porter Jr., dropped Egor Demin.
- Injury status (not roster), morning status_2026-12-12.json vs status_2026-12-12_pm.json, by row tier:
  - Your players: Tyrese Haliburton, Kyrie Irving and Neemias Queta are each newly flagged questionable (no row in the morning file).
  - ROOKS FTW: Draymond Green questionable to out; Paul George newly flagged questionable.
  - Elsewhere: Paul Reed questionable to out; Norman Powell newly out; Collin Murray-Boyles, Terrence Shannon Jr, Trey Murphy III newly questionable.
- STATUS GATE: PASS — status_2026-12-12_pm.json: 33 flagged row(s), each tiered with a dated receipt
- SEASON DECK: PASS — 2026-12-12 (afternoon refresh): report/season/deck_2026-12-12_pm.html (7 panes, 317 board rows, 33 status rows; record deck_record_2026-12-12_pm.json pins 21 inputs; render: 7 tabs, 0 page errors; lineup side refreshed (week_matchup_2026-12-12_pm.json)). Waiver pairs and title odds are the morning run's.
- Publish: v141 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; built bytes found in the live page.
- The owner-composed trade offer (Lendeborg, Bridges, White for Mobley, Bane) is still not on the rosters: all five players remain on their original teams.
- **Process error (disclosed):** I discarded this run's report/run-ledger.jsonl edits with `git checkout` before committing. That habit belongs to the after-report branch; it does not apply here. To get genuine rows back, I reran `league_live.py` and `status_feed.py --check` at 23:16:01Z. The ledger now holds those two rerun rows: league_live PASS and status_feed --check PASS. The league_live rerun is not idempotent. Its rewrite of data/league_state.json and data/news/league_moves_2026-12-12_pm.json found 0 moves and no MPJ team update, because it diffed against the state the first run had just written. Both files were restored byte-for-byte from the first run's backup, and those first-run files are what is committed. The pull, the transcribed CSV and team_changes.jsonl came out identical on the rerun.
- Stash: none.

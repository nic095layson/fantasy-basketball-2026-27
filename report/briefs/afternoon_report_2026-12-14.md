# Afternoon check — 2026-12-14

- T0 2026-12-14T23:13:43Z. Branch: season/daily reset to origin; merge of origin/main brought in new main commits (PR #328 sunday-bench-log, weekly_preview changes, scripts/test_records_merge_check.py; 16 files), no conflict; no stash.
- Flaim: 12 of 12 rosters returned data, each called on its own, one at a time (teams 1–4 before a context compaction, 5–12 after; the transcript holds all 12 after T0); no retries; FantasyBot not needed.
- LEAGUE INTAKE: PASS — 12 teams, 173 players, 173 of 173 resolved; 4 unpooled; 2 NBA-team disagreement(s) with the pool; wrote data/league_state.json
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-14_pm.json; 4 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Charles Bassey (Podz save the league, BN), Danny Wolf (MAXEYDRIVERBMYSHRINK4THEHR, PF), Ja'Kobi Gillespie (MAXEYDRIVERBMYSHRINK4THEHR, BN), Matisse Thybulle (John's Cool Team, SG)
- League moves since the morning state (LEAGUE MOVES: PASS — 3 team(s) changed, 7 move(s)):
  - SNOWTIME WHITE WALKERS added Kingston Flemings, dropped Jamal Shead.
  - ANONG NANGIANNIS?!: Terrence Shannon Jr off IL.
  - MAXEYDRIVERBMYSHRINK4THEHR added Goga Bitadze and Ja'Kobi Gillespie, dropped Ousmane Dieng and Tobias Harris.
- Injury status (not roster), morning status_2026-12-14.json vs status_2026-12-14_pm.json, by row tier:
  - Your players: Neemias Queta out to no tag; Tyrese Haliburton out to questionable; Kyrie Irving doubtful to out.
  - John's Cool Team (this week's opponent): Jayson Tatum newly out.
  - Elsewhere: newly out — VanVleet, Jaquez, RJ Barrett, Trey Murphy III; Shannon questionable to out; Harper, Hartenstein, Keegan Murray out to questionable; Sengun newly questionable; Embiid newly probable; Norman Powell and Paul George tags cleared.
- STATUS GATE: PASS — status_2026-12-14_pm.json: 42 flagged row(s), each tiered with a dated receipt
- SEASON DECK: PASS — 2026-12-14 (afternoon refresh): report/season/deck_2026-12-14_pm.html (7 panes, 316 board rows, 42 status rows; record deck_record_2026-12-14_pm.json pins 21 inputs; render: 7 tabs, 0 page errors; lineup side refreshed (week_matchup_2026-12-14_pm.json)). Waiver pairs and title odds are the morning run's.
- Publish: v145 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; built bytes found in the live page.
- Note for the morning's waiver read (add Caruso, drop Queta, +1.6): it was scored while Queta was tagged out; his tag has since cleared. The pair is not rescored this afternoon (record only).
- Note: Tobias Harris (dropped by MAXEYDRIVERBMYSHRINK4THEHR) is off every roster in this pull. Not scored.
- Trade offer (Lendeborg, Bridges, White for Mobley, Bane): still not on the rosters (all five on their original teams).

## Decision for David

1. **Hold the Caruso-for-Queta add until tomorrow's morning run rescores it with Queta active (Recommended).** The +1.6 was computed with Queta out.
2. Make the add now on the morning figure.
3. Drop the waiver idea for this week.

- Failures: none. Stash: none.

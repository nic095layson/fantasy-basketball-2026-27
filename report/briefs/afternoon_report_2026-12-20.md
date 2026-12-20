# Afternoon report — 2026-12-20

**LEAGUE LIVE halted: Yahoo now shows a status code ("OFS", on Goga Bitadze) that the kit has no tier for. The afternoon rosters were not used. The deck rebuilt on this morning's rosters with afternoon ESPN status and was published.**

- T0 2026-12-20T23:03:57Z. KIT was present; origin/main merged in ("Already up to date"). No stash.
- This was a fresh container: /home/user/yahoo-fantasy-basketball (the deck engine) was missing, so the first league_live and season_deck runs failed with `ModuleNotFoundError: No module named 'verify_rosters'` / `'hoops'`. I cloned it publicly with full history (morning step 1c; HEAD 4fcd92b) and reran.
- Flaim: 12 of 12 roster calls returned data, one at a time, no retries. FantasyBot not called (the prompt calls it only when Flaim is incomplete).
- LEAGUE LIVE: Flaim pull not used — Yahoo status letter(s) the kit does not tier: OFS on Goga Bitadze (MAXEYDRIVERBMYSHRINK4THEHR) — add to status_feed.TIERS on the record, do not guess; trying FantasyBot
- LEAGUE LIVE: HALT — no get_my_roster response in the pull; league_state.json not touched (last paste stands)
- League moves since the morning: no record (league_moves_2026-12-20_pm.json was not written because of the halt).
- Injury status (yours and John's Cool Team), status_2026-12-20_pm.json against status_2026-12-20.json: no tier change. Both files have 42 flagged rows.
  - Caveat: the afternoon status file read rosters and Yahoo tags from the morning league_state.json, because league_live halted. The afternoon Flaim pull shows Yahoo changes that file does not carry. On your team Kyrie Irving went O→Q; he has no game today. On John's team Brandon Ingram went Q→P, Thybulle O→Q and Bones Hyland none→Q.
- STATUS GATE: PASS — status_2026-12-20_pm.json: 42 flagged row(s), each tiered with a dated receipt
- SEASON DECK: PASS — 2026-12-20 (afternoon refresh): report/season/deck_2026-12-20_pm.html (7 panes, 316 board rows, 42 status rows; record deck_record_2026-12-20_pm.json pins 21 inputs; render: 7 tabs, 0 page errors; lineup side refreshed (week_matchup_2026-12-20_pm.json)); absent: yahoo_pull
- Deck: v157 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Built bytes found in the live page. Rosters on it are the morning's.
- Failures: LEAGUE LIVE HALT (above). Nothing in the engine was changed.

## Decision for David

The kit cannot use a Yahoo pull that has "OFS" (Yahoo's tag, probably "out for season") until someone adds that code to the status tiers in `scripts/status_feed.py`. That is an engine constant, so this run left it alone. Until then, every run will halt the same way while Bitadze is on a roster.
1. (Recommended) Ask MAIN to add OFS to status_feed.TIERS on the record (most likely as out, 0.00), with a test and a corrections-log row.
2. Let the runs fall back to FantasyBot. That means changing the stored prompts so they call FantasyBot's 13 roster calls whenever LEAGUE LIVE rejects the Flaim pull.
3. Leave it. Mornings and afternoons keep halting on rosters until Bitadze's tag changes or he is dropped.

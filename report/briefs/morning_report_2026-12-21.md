# Morning report — 2026-12-21 (Monday)

**MORNING: PASS — 2026-12-21: 27 steps; brief report/briefs/brief_2026-12-21.md; record report/briefs/morning_2026-12-21.json**

**LEAGUE LIVE halted for the third run in a row because of Yahoo's "OFS" tag on Goga Bitadze. Every roster-based figure below uses the 12-20 rosters and Yahoo tags.**

- T0 2026-12-21T12:40:52Z. Step 4 ran `morning.py --since 2026-12-21T12:40:52Z`.
- Repos: kit already attached; deck repo present (pulled, full history). Branch reset to origin/season/daily, origin/main merged ("Already up to date"). No stash.
- Flaim: tools present; league 478.l.36464. 12 of 12 roster calls returned data, one at a time, no retries. Matchups (week 9), last week's matchups (week 8, all final), free agents (100), standings, and the dated team-11 roster for 2026-12-20 all returned. Flaim complete.
- FantasyBot: get_matchup_outlook returned data (1 call). The 13 roster calls were not made because Flaim was complete.
- LEAGUE LIVE (non-fatal FAIL):
  - LEAGUE LIVE: Flaim pull not used — Yahoo status letter(s) the kit does not tier: OFS on Goga Bitadze (MAXEYDRIVERBMYSHRINK4THEHR) — add to status_feed.TIERS on the record, do not guess; trying FantasyBot
  - LEAGUE LIVE: HALT — no get_my_roster response in the pull; league_state.json not touched (last paste stands)
- League moves: no record (league_moves_2026-12-21.json not written because of the halt).
- WEEK MATCHUP: PASS — 2026-12-21: week 9 vs Cade n em; to date from Yahoo (rebuild agrees); to date 0 day(s), 0 missing; projected 3-6-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-21.json
- MATCHUP LIVE: PASS — week 9, games left 30 mine / 35 Cade n em; wrote data/news/matchup_live_2026-12-21.json
- TAG OUTCOMES: PASS — 2026-12-20: 42 flagged player(s) 14 no game, 5 played, 22 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-21: 340 players, 306 with games; ratio >= 1.10 for 11, <= 0.90 for 22; 35 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- Monday season sweep: SWEEP: 6,000 seasons x seeds [2026, 2027] on deck 4fcd92b; MC SE 0.54; baseline within 3 SE of the 10k reference: {'2026': True, '2027': True}
- Manager log: frozen (owner 2026-12-07).
- SCOREBOARD INTAKE (week 8): SCOREBOARD INTAKE: PASS — week 8: 6 matchups, 12 team lines; you 2-7-0 vs John's Cool Team (won FT%, BLK); team_weeks.csv updated; ledger exit 0: scored week 8: {'won': ['BLK', 'FT%'], 'cats_won': 2, 'brier_cats': 0.25618393, 'brier_matchup': 0.35313306249999993}; week score scored, 7 mornings / 63 forecasts, Brier 0.277 vs lead-to-date 0.452; accuracy week 8: 246 players, points 12.83 projected / 12.30 actual; 6 league matchup(s) scored (Brier 0.322); fit through week 8, weeks [1, 2, 3, 4, 5, 6, 7, 8], 96 team-weeks; shock 0.2202 ± 0.0207, level-relative 0.1861 (live 0.11); level (actual/model) 1.183; in-week factor F 2.75 (df 11, 84); availability 0.00: 0.14 ± 0.02 (n 225), 0.65: 0.60 ± 0.02 (n 941), 0.79: 0.69 ± 0.06 (n 55), 0.80: 0.75 ± 0.00 (n 7967); board comparison mild 0.92 ± 0.08 vs deck 0.85 / sim 0.9875 / kit 0.8249, risk 0.80 ± 0.02 vs deck 0.78 / sim 0.8125 / kit 0.9036; proposal; proposes only; categories flat 324 forecasts over 6 week(s), Brier 0.217, favourite right 209 of 320; real games 324, Brier 0.214
- Deck: v158 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Built bytes found in the live page; the builder reports 7 tabs, 0 page errors.
- WROTE: 50 path(s).
- Title: 21.9% ± 0.6 (was 21.0% on 12-20; +1.0 against ±0.8, MOVED). TITLE WATCH says "no kit merge and no roster move found between the two runs: unexplained", which is expected while rosters are frozen at 12-20. Structural bands from today's sweep: TEAM_WEEK_SHOCK is FRAGILE: +4.9 / +3.2 / −1.6; weekly_availability is FRAGILE: −0.1 / +0.0 / −3.2 / +2.0. If IL players return on ESPN's dates ≈26.9% (scenario, not a forecast).
- Brief lineup (daily-fill rule, on 12-20 tags): PG Cam Spencer, SF Jaden McDaniels, PF Miles Bridges, C Kel'el Ware. No game today: White, Durant, Lendeborg, Queta, Collins, Irving.
  - Caveat: Yahoo now shows Tobias Harris with no tag; the kit still has him O (SAS plays MIL today). Yahoo also has Queta now O and Kyrie now Q. Yahoo currently starts Gillespie (O) at SG and Ty Jerome (O) at G.
- Top waiver pair: add Alex Caruso (OKC), drop Tobias Harris: +0.030 cats/week; title 22.7% (+0.8) [inside sampling error]. O today (yahoo), ESPN's earliest return 2026-12-22, check before claiming.
- Waiver scan status: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (Out, espn, ESPN's earliest return 2027-03-02), Cason Wallace (O, yahoo, ESPN's earliest return 2027-03-02), Ajay Mitchell (OFS, yahoo, ESPN's earliest return 2027-10-01), Justin Champagnie (Out, espn, ESPN's earliest return 2027-02-25), Bradley Beal (Out, espn, ESPN's earliest return 2026-12-31), Joan Beringer (O, yahoo, ESPN's earliest return 2026-12-25; out since 2026-12-17, so not a short absence).
- Season lines movers: 311 at threshold 0.25. Rostered players with games but no pool line: Charles Bassey, Matisse Thybulle. 175 unpooled with games league-wide.
- Failures: LEAGUE LIVE (non-fatal, above). No stash.

## Decisions for David

1. Yahoo "OFS" tag (it has now blocked three runs):
   - (Recommended) Ask MAIN to add OFS to status_feed.TIERS on the record (likely as out, 0.00), with a test and a corrections-log row.
   - Change the stored prompts to fall back to FantasyBot's 13 roster calls when LEAGUE LIVE rejects the Flaim pull.
   - Leave it; roster updates stay frozen while Bitadze or Ajay Mitchell carry the tag.
2. Tonight's lineup: check Tobias Harris on Yahoo. He has no tag there now and SAS plays tonight; the kit's lineup leaves him out on yesterday's O tag.
   - (Recommended) Start Harris in place of Gillespie or Jerome (both O) if he is active.
   - Leave the lineup as it is.
3. Waiver, Caruso for Harris: +0.8, inside sampling error.
   - (Recommended) Hold.
   - Add Caruso for Harris.

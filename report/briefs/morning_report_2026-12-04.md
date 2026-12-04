# Morning run 2026-12-04

**MORNING: PASS — 2026-12-04: 24 steps; brief report/briefs/brief_2026-12-04.md; record report/briefs/morning_2026-12-04.json**

- **Schedule:** T0 2026-12-04T12:41:10Z. Path: `morning.py --since <T0>`. Friday: no sweep, no scoreboard intake.
- **Repos:** the kit was already attached and the deck repo was pulled. season/daily was at ed3b1ee; the merge of origin/main said "Already up to date". Tree clean, no stash.
- **Flaim:** tools present; league 478.l.36464. Everything returned with no errors and no retries:
  - 12 of 12 rosters, one call at a time;
  - matchups;
  - 100 available players;
  - standings;
  - 12 of 12 dated lineups for 2026-12-03;
  - transactions (100 rows, possibly truncated).
- **FantasyBot:** tools present; outlook only (1 call, because Flaim was complete).

## Step lines

- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-04.json; 5 not in the deck pool (Kris Murray, Charles Bassey, Caleb Martin, Ousmane Dieng, Matisse Thybulle), each simulated from an auto row.
- MATCHUP LIVE: PASS — week 7, games left 29 mine / 29 ROOKS FTW.
- BOX PULL: PASS — 2026-12-03: 3 games, 78 player lines. Two outlets: 78 matched, 0 disputed cells.
- MANAGER LOG: PASS — 2026-12-03: 12 lineups, 0 starts lost league-wide; 1 new move, 247 on record. The stored-prompt rerun found 0 new.
- TAG OUTCOMES: PASS — 2026-12-03: 39 flagged players: 32 no game, 1 played, 5 sat, 1 unresolved.
- MINUTES LINE: PASS — 2026-12-04: 343 players, 306 with games; ratio >= 1.10 for 9, <= 0.90 for 21; 37 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv.
- LINEUP LOG: PASS — 2026-12-03: agreed.
- SEASON LINES: PASS — 309 lines moved by 0.25+; 5 auto rows; 165 unpooled players with games; 1 tag override.
- THREES LINE / SEASON BOARD: PASS.
- STATUS GATE: PASS — status_2026-12-04.json: 35 flagged rows, each tiered with a dated receipt.
- TRANSACTIONS: PASS — 4 feed items. One trade names two rostered players: Jalen Green (John's Cool Team) to Phoenix, Dejounte Murray (Booker T Floppers) to New Orleans.
- LEAGUE PAIRINGS / IL RETURN: PASS.
- DECISION LOG: PASS R-2026-12-04-01 add_drop Alex Caruso for Neemias Queta; moves: nothing new.
- TITLE WATCH: PASS — title 17.1% (was 17.5%), −0.4 against a band of ±0.7: within the band.
- WEEK MATCHUP: PASS — to date from Yahoo, 4 days, 0 missing. The rebuild differs from Yahoo on 1 stat: ROOKS FTW steals, 15 vs 16. **Projected 6-3-0.**
- DECISION CARD: PASS — 2 pairs; the order changes between the worlds; the top pair holds in 4 of 4 variants.
- LEAGUE TABLE: PASS — power #1 SNOWTIME WHITE WALKERS (0.583), **you #6 (0.530)**; Yahoo W-L-T matches the kit's finished weeks for 12 teams.
  - Yesterday you were #2 (0.568).
  - **Checked:** the power score is the all-play win rate, and it includes the week in progress. This week's Yahoo tally moved from 7-2 to 6-3, so your actual record moved from 40-23 to 39-24.
  - The rank drop is that daily movement, not a change in the finished weeks.
- FORM BOARD: PASS.
- SEASON DECK: PASS — 7 panes, 317 board rows, 35 status rows; render: 7 tabs, 0 page errors.

## Week 7 vs ROOKS FTW

- **Score:** Yahoo has you up 6-3 after 4 days. The kit projects 6-3-0: 5.0 expected categories, 66% to win 5+.
  - Yesterday's projection was 4-5-0.
- **Remaining days:** 12-10 to 12-13. No game for any of David's players today.
- **Lineup today (daily-fill rule):** nobody on David's roster plays today.

## League moves (rosters 12-03 to 12-04)

- **Looking Cool Joker!** — added Jaxson Hayes, dropped Jaylen Wells (on waivers until 12-05).
- **David's roster:** unchanged.
  - Tyrese Haliburton and Kawhi Leonard are O on Yahoo, both in IL slots.
  - **ESPN's earliest return for both is now 2026-12-07.**

## Waivers and title

- **Waiver scan:** 8 of 520 pairs are positive. The top 2 were checked in the simulator (±0.7 sampling error):
  - Add **Alex Caruso** (OKC), drop Neemias Queta: +0.034 cats/week; title 17.9% (+0.8).
  - Add **Julian Champagnie** (SAS), drop Collin Gillespie: +0.032 cats/week; title 18.3% (+1.2).
  - The scan cannot rank the two adds.
- **Status line as the brief prints it:** "Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (Out, espn, ESPN's earliest return 2027-03-02), Cason Wallace (O, yahoo, ESPN's earliest return 2027-03-02), Tobias Harris (O, yahoo, ESPN's earliest return 2026-12-13), Justin Champagnie (O, yahoo, ESPN's earliest return 2027-02-25), Bradley Beal (Out, espn, ESPN's earliest return 2026-12-06; out since 2026-11-27 or earlier, so not a short absence)."
- **Decision card:**

  | Pair | Title change, injured stay out | Title change, IL back on ESPN's dates | This week |
  |---|---|---|---|
  | Caruso for Queta | +0.8 | +1.3 | −0.08 categories |
  | Champagnie for Gillespie | +1.2 | +1.2 | −0.02 categories |

- **Title:** 17.1% ± 0.5 (2 runs × 10,000 seasons). Playoffs 99.6%.
  - Structural band (sweep of 2026-11-30): no FRAGILE constant in the headline. TEAM_WEEK_SHOCK is SENSITIVE: +1.7 / +0.5 / −0.3.
  - If IL players return on ESPN's dates: ≈20.1%. This is a scenario, not a forecast, at ±0.52. **ROOM_RULE_ON is FRAGILE there: +3.9 with the rule off.**
- **Adds this week:** 0 of 4 used.

## Deck

- Read before publishing: the live page was Version 124 (1796339689-0243), this session's 12-03 afternoon publish.
- Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe as Version 125 (1796388320-811c).
- The 805,624 built bytes are contained in the 806,170-byte live page, which renders 7 tabs with 0 page errors.
- **WROTE:** 46 paths (morning.py).

## Decision for David

Haliburton and Kawhi now both have an ESPN earliest return of 12-07, inside this week's window. Your next games are 12-10 to 12-13. Neither waiver pair clears the noise by much.

1. **No move today; re-check tomorrow's run (Recommended).** Nobody on your roster plays until 12-10. The IL returns on 12-07 may change who should be dropped. Waiting costs nothing.
2. **Add Champagnie, drop Gillespie.** It holds +1.2 in both worlds, has the smaller cost this week, and Champagnie is a free agent today.
3. **Add Caruso, drop Queta.** This is the better pair only if IL players return on time, and Queta has started 16 straight.

Also open: the rebuild still differs from Yahoo on 1 stat (ROOKS FTW steals).

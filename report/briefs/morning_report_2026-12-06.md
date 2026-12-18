# Morning run 2026-12-06

**MORNING: PASS — 2026-12-06: 25 steps; brief report/briefs/brief_2026-12-06.md; record report/briefs/morning_2026-12-06.json**

- **Schedule:** T0 2026-12-06T12:40:50Z. Path: `morning.py --since <T0>` (its `--help` lists `--since`). Sunday: next week forecasts ran; no Monday matchup call, sweep or scoreboard intake.
- **Repos:** the kit was already attached (origin github.com/nic095layson/fantasy-basketball-2026-27); the deck repo pulled cleanly. season/daily was at 7a66325; the merge of origin/main said "Already up to date". Tree clean, no stash.
- **Flaim:** tools present; league ANTI MARTIN MARTIN CLUB is 478.l.36464. Everything returned with no errors and no retries:
  - league info;
  - 12 of 12 rosters, one call at a time;
  - matchups;
  - 100 available players;
  - standings;
  - 12 of 12 dated lineups for 2026-12-05;
  - transactions (100 rows, marked possibly truncated).
- **FantasyBot:** tools present; outlook only (1 call, because Flaim was complete).
- **LINEUP GAPS:** PASS — week 7 (2026-11-30..2026-12-13), days before yesterday checked: none. Nothing backfilled.

## Step lines

- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-06.json; 5 not in the deck pool (Kris Murray, Charles Bassey, Caleb Martin, Ousmane Dieng, Matisse Thybulle), each simulated from an auto row.
- MATCHUP LIVE: PASS — week 7, games left 29 mine / 29 ROOKS FTW (Yahoo's week card shows 27 / 29).
- BOX PULL: PASS — 2026-12-05: 2 games, 52 player lines. Two outlets: 52 matched, 0 disputed cells.
- MANAGER LOG: PASS — 2026-12-05: 12 lineups, 0 starts lost league-wide; 0 new moves, 248 on record. Outside IL, Cade Cunningham, Damian Lillard and Jrue Holiday had a team game and no box line.
- TAG OUTCOMES: PASS — 2026-12-05: 35 flagged player(s) 29 no game, 5 sat, 1 unresolved.
- MINUTES LINE: PASS — 2026-12-06: 343 players, 306 with games; ratio >= 1.10 for 9, <= 0.90 for 20; 37 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv.
- LINEUP LOG: PASS — 2026-12-05: agreed.
- SEASON LINES: PASS — 309 lines moved by 0.25+; 5 auto rows; 165 unpooled players with games; 1 tag override.
- THREES LINE / SEASON BOARD: PASS.
- STATUS GATE: PASS — status_2026-12-06.json: 30 flagged rows, each tiered with a dated receipt.
- TRANSACTIONS: PASS — 0 feed items 2026-12-04 to 2026-12-06.
- LEAGUE PAIRINGS / IL RETURN: PASS.
- NEXT WEEK FORECASTS: WEEKLY PREVIEW: PASS — week 8.
- DECISION LOG: PASS R-2026-12-06-01 add_drop **Julian Champagnie for Neemias Queta**; moves: nothing new.
- TITLE WATCH: PASS — title 17.7% (was 17.1%), +0.6 against a band of ±0.7: within the band.
- WEEK MATCHUP: PASS — to date from Yahoo, 6 days, 0 missing. The rebuild differs from Yahoo on 1 stat: ROOKS FTW steals, 16 vs 17. **Projected 7-2-0.**
- DECISION CARD: PASS — 2 pairs; same order in both worlds; the top pair holds in 4 of 4 variants.
- LEAGUE TABLE: PASS — power #1 SNOWTIME WHITE WALKERS (0.606), you #3 (0.544); Yahoo W-L-T matches the kit's finished weeks for 12 teams.
- FORM BOARD: PASS.
- SEASON DECK: PASS — 7 panes, 316 board rows, 30 status rows; render: 7 tabs, 0 page errors.

## Correction: Cup-window games the brief cannot see

**Yesterday's report was wrong that no one on David's roster played on 12-05.** It was also wrong that nobody plays until 12-10.

| Day | NBA games (ESPN scoreboard, read this run) | David's players |
|---|---|---|
| 12-05 (played) | BOS@DET, MEM@POR | Spencer, Jerome, White, Queta, Collins |
| **12-06 (today)** | 7: PHX@HOU, MIL@UTA, ORL@CLE, WSH@NY, LAC@MIN, LAL@OKC, SAC@DEN | **Durant, Gillespie, Bridges, Ware, McDaniels** |
| 12-07 | MIA@IND, CHA@TOR, BKN@CHI, GS@NO | Lendeborg (and Haliburton's IND, if he returns) |
| 12-08 | BOS@ATL, SA@MEM | White, Queta, Spencer, Jerome |
| 12-09 | none | — |

- **Cause:** these are NBA Cup-window games (window 12-04 to 12-11). The kit's dated schedule does not hold them.
  - The week card adds each team's undated games on 12-10 and 12-11 (PR #310). That is why its remaining days read 12-10 to 12-13.
  - The brief's "today" column reads only the dated schedule. Today it again says "No game today" for all 13 players.
- **Today's Yahoo lineup is fine.** All five of David's players with a game today are in active slots (Durant SG, Gillespie G, McDaniels SF, Bridges PF, Ware C). The three on the bench (Jerome, Washington, Lendeborg) have no game today.
- Recorded in report/corrections-log.md.
- **Out of scope, flagged, not touched:**
  - The brief's today/lineup column misses Cup-window games.
  - The week card may count a second undated game for teams that have already played one (MEM, BOS, DET and POR played on 12-05). I did not check this.
  - Fixing either is an engine change and waits on David's word.

## Week 7 vs ROOKS FTW

- **Score:** Yahoo has you up 5-4 after 6 days. The kit projects 7-2-0: 6.1 expected categories, 92% to win 5+.
  - Yesterday's projection was 6-3-0 (5.1 expected, 69%).
  - The jump comes largely from the 12-05 games that are now in Yahoo's totals.
  - The remaining-games count rests on the Cup placement above, so treat the level with that caveat.

  | Cat | Leader now | Projected leader | P(you win) |
  |---|---|---|---|
  | FG% | ROOKS | you | 75% |
  | FT% | ROOKS | you | 77% |
  | 3PTM | you | you | 69% |
  | PTS | you | you | 90% |
  | REB | you | you | 97% |
  | AST | you | you | 96% |
  | ST | you | you | 57% |
  | BLK | ROOKS | ROOKS | 9% |
  | TO | ROOKS | ROOKS | 45% |

## League moves (rosters 12-05 to 12-06)

- **John's Cool Team** — Jalen Green to IL; Brandon Ingram off IL.
- **David's roster:** unchanged.
  - Tyrese Haliburton and Kawhi Leonard are O on Yahoo, both in IL slots.
  - ESPN's earliest return: Haliburton 2026-12-07, Kawhi 2026-12-13.

## Waivers and title

- **Waiver scan:** 8 of 520 pairs are positive. The top 2 were checked in the simulator (±0.8 sampling error). **Both now name Neemias Queta as the drop:**
  - Add **Julian Champagnie** (SAS), drop Neemias Queta: +0.054 cats/week; title 19.1% (+1.4).
  - Add **Alex Caruso** (OKC), drop Neemias Queta: +0.046 cats/week; title 18.6% (+0.9).
  - The scan cannot rank the two adds.
- **Status line as the brief prints it:** "Status from Yahoo and ESPN. Set aside as Out: Jalen Williams (Out, espn, ESPN's earliest return 2027-03-02), Cason Wallace (O, yahoo, ESPN's earliest return 2027-03-02), Tobias Harris (O, yahoo, ESPN's earliest return 2026-12-08; out since 2026-11-29 or earlier, so not a short absence), Justin Champagnie (O, yahoo, ESPN's earliest return 2027-02-25), Bradley Beal (Out, espn, ESPN's earliest return 2026-12-10; out since 2026-11-29 or earlier, so not a short absence), Dean Wade (O, yahoo, ESPN's earliest return 2026-12-12; out since 2026-12-01, so not a short absence)."
- **Decision card:**

  | Pair | Title change, injured stay out | Title change, IL back on ESPN's dates | This week |
  |---|---|---|---|
  | Champagnie for Queta | +1.4 | +1.4 | +0.08 categories |
  | Caruso for Queta | +1.0 | +1.3 | +0.07 categories |

- **Hold check:** Queta has started his last 17 games (HOLD?).
- **Title:** 17.7% ± 0.5 (2 runs × 10,000 seasons). Playoffs 99.6%.
  - Structural band (sweep of 2026-11-30): no FRAGILE constant in the headline. TEAM_WEEK_SHOCK is SENSITIVE: +1.7 / +0.5 / −0.3.
  - If IL players return on ESPN's dates: ≈21.0%. This is a scenario, not a forecast, at ±0.53. **ROOM_RULE_ON is FRAGILE there: +3.4 with the rule off.**
- **Adds this week:** 0 of 4 used.

## Deck

- Read before publishing: the live page was Version 128 (1796512469-37d2), this session's 12-05 afternoon publish.
- Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe as Version 129 (1796561200-a97c).
- The 802,033 built bytes are contained in the 802,579-byte live page, which renders 7 tabs with 0 page errors.
- **WROTE:** 56 paths (morning.py).

## Decision for David

Both pairs now drop Queta, and Champagnie leads in both worlds by about 0.4 points, inside the ±0.8 noise. Champagnie (SAS) and Queta (BOS) next play on 12-08. A swap made at tomorrow's run would cover the same games as one made today. Caruso's OKC plays tonight.

1. **No move today; decide at tomorrow's run (Recommended).** For the Champagnie pair this costs no games, since neither player plays before 12-08. Haliburton's 12-07 return (IND plays 12-07) would need a roster spot anyway, which may change the drop.
2. **Add Champagnie, drop Queta, today.** It leads in both worlds and is positive this week. Queta has started 17 straight.
3. **Add Caruso, drop Queta, today.** It picks up tonight's OKC game, but trails Champagnie in both worlds.

Also open: the rebuild still differs from Yahoo on 1 stat (ROOKS FTW steals), plus the two Cup-window flags above.

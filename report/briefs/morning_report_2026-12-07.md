# Morning run 2026-12-07

**MORNING: PASS — 2026-12-07: 28 steps; brief report/briefs/brief_2026-12-07.md; record report/briefs/morning_2026-12-07.json**

- **Schedule:** T0 2026-12-07T12:41:10Z. Path: `morning.py --since <T0>`. Monday: the season sweep ran inside the morning run.
- **Repos:** season/daily was at a903e02; the merge of origin/main said "Already up to date". Tree clean, no stash. The deck repo pulled cleanly. LINEUP GAPS before the pulls: PASS, none.
- **Session note:** the session context was compacted after the Flaim and FantasyBot pulls and before `morning.py`. The plan-gate governor was reloaded before the next step. No owner objections were open.
- **Flaim:** everything returned with no errors and no retries:
  - league info (current week 7);
  - 12 of 12 rosters, one call at a time;
  - matchups for week 7 and week 6;
  - 100 available players;
  - standings;
  - 12 of 12 dated lineups for 2026-12-06;
  - transactions (100 rows, possibly truncated).
- **FantasyBot:** outlook only (1 call, because Flaim was complete).

## Step lines

- LEAGUE LIVE: PASS — pinned data/source/flaim/pull_2026-12-07.json; 4 not in the deck pool (Charles Bassey, Caleb Martin, Ousmane Dieng, Matisse Thybulle), each simulated from an auto row. Kris Murray left the list (dropped).
- MATCHUP LIVE: PASS — week 7, games left 23 mine / 22 ROOKS FTW.
- BOX PULL: PASS — 2026-12-06: 7 games, 180 player lines; two outlets: 177 matched, 3 players with 4 disputed cells (ESPN's value kept).
- MANAGER LOG: PASS — 2026-12-06: 12 lineups, 0 starts lost league-wide; 1 new move (249 on record). Outside IL, Evan Mobley, LaMelo Ball and OG Anunoby had a team game and no box line. The separate re-run after the morning run: same line, 0 new moves.
- TAG OUTCOMES: PASS — 2026-12-06: 30 flagged: 17 no game, 2 played, 10 sat, 1 unresolved.
- LINEUP LOG: PASS — 2026-12-06: agreed.
- SEASON LINES / MINUTES LINE / THREES LINE / SEASON BOARD: PASS — 309 lines moved by 0.25+; 4 auto rows; 1 tag override.
- STATUS GATE: PASS — status_2026-12-07.json: 30 flagged rows, each tiered with a dated receipt.
- TRANSACTIONS: PASS — 0 feed items 2026-12-05 to 2026-12-07.
- **SEASON SWEEP:** PASS — 6,000 seasons × seeds 2026 and 2027 on deck 4fcd92b; MC SE 0.54; baseline within 3 SE of the 10k reference for both seeds.
- LEAGUE PAIRINGS / IL RETURN: PASS.
- DECISION LOG: PASS R-2026-12-07-01 add_drop **Julian Champagnie for Neemias Queta**; moves: nothing new.
- DECISION GRADES: PASS — 64 rows, 6 new final, 35 pending.
- WEEKLY PREVIEW (staleness): PASS — week 7: 1 move line since the preview's rosters.
- DRAFT CHECK: PASS — rank agreement 0.76; ranked 1 on draft day, 2nd now (33-21-0).
- TITLE WATCH: PASS — **title 16.8% (was 17.7%), −0.9 against a band of ±0.7: MOVED.** Two teams changed rosters: SNOWTIME WHITE WALKERS (added Alex Caruso, dropped Kris Murray, Jrue Holiday to IL, RJ Barrett off IL) and ANONG NANGIANNIS?! (OG Anunoby to IL, Collin Murray-Boyles off IL).
- WEEK MATCHUP: PASS — to date from Yahoo, 7 days, 0 missing; the rebuild differs on 1 stat (ROOKS FTW steals, 28 vs 29). **Projected 4-5-0** (see the caveat below).
- DECISION CARD: PASS — 1 pair; same order in both worlds; holds in 4 of 4 variants.
- LEAGUE TABLE: PASS — power #1 SNOWTIME WHITE WALKERS (0.614), you #5 (0.532); Yahoo W-L-T matches the kit's finished weeks for 12 teams.
- FORM BOARD / SEASON DECK: PASS — 7 panes, 316 board rows, 30 status rows; render: 7 tabs, 0 page errors.
- LINEUP GAPS (after): PASS — none.
- **SCOREBOARD INTAKE: PASS on the intake, FAIL on the ledger.** Command: `scoreboard_intake.py --week 6 --from-pull data/source/flaim/pull_2026-12-07.json`. The append-only guard refused: week 6 was already scored on 2026-11-30, with its accuracy grade and fit. **Week 7 runs two weeks (11-30 to 12-13), so no week finished last night.** The intake did rewrite one line of data/weeks/week_6.json and team_weeks.csv: Thompson Telepathy's week 6 totals as Yahoo shows them now (FG% .5360→.5356, 3PTM 62→63, PTS 653→658, REB 292→294, AST 162→170, ST 37→38, BLK 37→38, TO 88→91). I restored both files to the committed 11-30 record, so the scored week and its inputs still agree. See the decision below.

## Week 7 vs ROOKS FTW (week runs 11-30 to 12-13)

- **Score:** Yahoo has you up 5-4 after 7 days. The kit projects 4-5-0 (4.8 expected categories, 59% to win 5+). Yesterday it projected 7-2-0.
- **Why it fell:**
  - On 12-06 your side added 4 counted games to ROOKS' 8.
  - Yesterday's card also counted more remaining games than Yahoo did (31 vs 33 started, against Yahoo's 27 vs 29). Today's count of 21 vs 23 sits close to Yahoo's 22 vs 23.
- **Caveat: the card's per-player counts still differ from ESPN's scoreboard (read this run, 12-07 to 12-13).**

  | Player | Card | ESPN team games |
  |---|---|---|
  | Yaxel Lendeborg (GSW) | 2 | 3 |
  | Collin Gillespie (PHX) | 1 | 2 |
  | Neemias Queta (BOS) | 1 | 2 |
  | Draymond Green (GSW, ROOKS) | 1 | 3 |

  - Gillespie's and Queta's gaps may be the daily-fill cap (bench games not started). I did not check that.
  - The card's remaining days read 12-11 to 12-13. ESPN has games on 12-07 (4), 12-08 (2) and 12-10 (13). So the GSW gap is likely the Cup-window placement already flagged on 12-06. Treat 4-5-0 as soft in both directions.

  | Cat | Now (you–ROOKS) | Leader now | Projected leader | P(you win) |
  |---|---|---|---|---|
  | FG% | .495–.500 | ROOKS | you | 68% |
  | FT% | .824–.873 | ROOKS | ROOKS | 48% |
  | 3PTM | 63–55 | you | ROOKS | 41% |
  | PTS | 532–484 | you | ROOKS | 38% |
  | REB | 187–125 | you | you | 98% |
  | AST | 132–94 | you | you | 92% |
  | ST | 34–28 | you | ROOKS | 40% |
  | BLK | 11–21 | ROOKS | ROOKS | 2% |
  | TO | 68–54 | ROOKS | you | 52% |

## Who plays (ESPN scoreboard, read this run)

| Day | NBA games | David's players |
|---|---|---|
| **12-07 (tonight)** | MIA@IND, CHA@TOR, BKN@CHI, GS@NO | Lendeborg; **Haliburton (IND), if he is out of the IL slot** |
| 12-08 | BOS@ATL, SA@MEM | White, Queta, Spencer, Jerome |
| 12-09 | none | — |
| 12-10 | 13 games | most of the roster, McDaniels (MIN@SAC) included |

- The brief again says "No game today" for all 13 players. It reads only the dated schedule; this is the Cup-window gap flagged on 12-06, not fixed.

## David's roster (Yahoo, this morning)

- **Changed since yesterday afternoon:** Lendeborg moved to SF and McDaniels to the bench. Haliburton was not moved.
- **Jaden McDaniels:** Q on Yahoo, bench, IL-eligible. ESPN: day-to-day (illness), ruled out 12-06, earliest return 12-10. Minnesota's next game is 12-10.
- **Tyrese Haliburton:** IL slot, **no Yahoo flag and no IL eligibility**; ESPN's injury feed has no entry for him. Indiana plays tonight at 00:00Z.
- **Kawhi Leonard:** O, IL slot. ESPN: out, earliest return 12-13.
- Other moves in the league: SNOWTIME WHITE WALKERS added Alex Caruso and dropped Kris Murray (12-06), so **Caruso is no longer a free agent**.

## Waivers and title

- **Waiver scan:** 4 of 520 pairs are positive (base 4.939). The one checked in the simulator:
  - Add **Julian Champagnie** (SAS), drop Neemias Queta: +0.050 cats/week; title 18.2% (+1.4).
- **Decision card:**

  | Pair | Title change, injured stay out | Title change, IL back on ESPN's dates | This week |
  |---|---|---|---|
  | Champagnie for Queta | +1.4 | −0.2 | +0.14 categories (P 5+ 59%→63%) |

  - In the return world the change is −0.2, inside the ±0.5 noise. Under the four weekly-availability variants it stays +0.95 to +1.44.
- **Hold check:** Queta has started his last 17 games (HOLD?).
- **Title:** 16.8% ± 0.5 (2 runs × 10,000 seasons). Playoffs 99.6%.
  - Structural band (today's sweep): no FRAGILE constant in the headline. weekly_availability is SENSITIVE: −0.2 / +0.2 / −1.9 / +1.2.
  - If IL players return on ESPN's dates: ≈14.1%. This is a scenario, not a forecast, at ±0.52. **ROOM_RULE_ON is FRAGILE there: −5.9 with the rule off.**
  - The scenario lists Haliburton as "no ESPN date, never", because he sits in IL with no ESPN entry. I did not check whether the headline also leaves him out.
- **Adds this week:** 0 of 4 used.

## Deck

- Read before publishing: the live page was Version 130 (1796598877-4e9b), this session's 12-06 afternoon publish.
- Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe as Version 131 (1796647669-8e14).
- The 804,116 built bytes are contained in the 804,662-byte live page, which renders 7 tabs with 0 page errors.
- **WROTE:** 57 paths (morning.py).

## Decisions for David

**1. Haliburton and McDaniels (before Indiana tips at 00:00Z tonight)**

1. **Swap them: McDaniels to IL, Haliburton onto the active roster (Recommended).** No drop is needed. Haliburton (PG/SG) can take a guard or Util slot from anyone with no game tonight (only Lendeborg and Haliburton play tonight). McDaniels cannot play before 12-10, and he will need a roster spot back then.
2. **Do the swap and also add Champagnie for Queta.** Both play on 12-08 (SA@MEM, BOS@ATL), so tomorrow's run can make this call with the same games still ahead.
3. **Leave it.** Haliburton misses tonight's game, and he stays in an IL slot he is no longer eligible for.

- Not checked: whether Yahoo blocks adds and drops while Haliburton sits in IL without IL eligibility.

**2. The week 6 numbers in the kit**

Yahoo now shows Thompson Telepathy's week 6 line a little higher than the kit recorded on 11-30. The week score, accuracy grade and fit rest on the 11-30 numbers.

1. **Keep the 11-30 record as it is (Recommended).** It's one team's line in a week already scored, and it doesn't change your result (you won 6-3).
2. **Record Yahoo's current line as a correction note, without rewriting the scored week.** The note would sit beside the scored week.
3. **Rewrite week 6 with Yahoo's line.** The ledger would then disagree with its own inputs until re-scored, and re-scoring is refused today.

**Out of scope, flagged, not touched:**
- The brief's today column misses Cup-window games.
- The week card's remaining days skip 12-07, 12-08 and 12-10, so some per-player counts differ from ESPN.
- On a Monday mid-way through the two-week week 7, the stored prompt's "intake week N−1" re-reads an already scored week.

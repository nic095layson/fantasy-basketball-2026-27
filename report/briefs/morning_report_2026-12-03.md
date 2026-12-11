# Morning run 2026-12-03

**MORNING: PASS — 2026-12-03: 24 steps; brief report/briefs/brief_2026-12-03.md; record report/briefs/morning_2026-12-03.json**

- **Schedule:** T0 2026-12-03T12:41:16Z. Path: `morning.py --since <T0>`. Thursday: no sweep, no scoreboard intake.
- **Repos:** season/daily was at 3b9ac7d; the merge of origin/main said "Already up to date". Tree clean, no stash. The deck repo was up to date.
- **Session note:** the session context was compacted after `morning.py` and before the manager-log step. The governors were reloaded before the remaining steps. No owner objections were open.
- **Flaim:** all calls returned with no errors and no retries:
  - 12 of 12 rosters, one call at a time;
  - matchups;
  - 100 available players;
  - standings;
  - 12 of 12 dated lineups for 2026-12-02;
  - transactions (100 rows, possibly truncated).
- **FantasyBot:** outlook only (1 call).

## Lineup backfill (new step 3a, first run)

- Before the pulls: `LINEUP GAPS: PASS — week 7 (2026-11-30..2026-12-13)`, with `BACKFILL 2026-11-30 teams 1,2,3,4,5,6,7,8,9,10,11,12`.
- Pulled: 12 of 12 dated lineups for 2026-11-30 (`get_roster` as_of_date, one at a time, no retries).
- After the run: `LINEUP GAPS: PASS — week 7 (2026-11-30..2026-12-13), days before yesterday checked: none`.
- MANAGER LOG for the backfilled day: PASS — 2026-11-30: 12 lineups, 1 start lost league-wide; profile 2026-10-22..2026-12-02 (41 days); 0 new moves, 246 on record.
- **Effect on the week card:** the rebuild now reads Yahoo lineups for all 3 days, for both sides.
  - It disagrees with Yahoo on **1 stat**: ROOKS FTW steals, 12 on Yahoo vs 13 rebuilt.
  - On 12-02, before the backfill, it disagreed on 11.
  - The card uses Yahoo's numbers either way.

## Step lines

- LEAGUE LIVE: PASS — pinned data/source/flaim/pull_2026-12-03.json; 5 not in the deck pool (Kris Murray, Charles Bassey, Caleb Martin, Ousmane Dieng, Matisse Thybulle), each simulated from an auto row.
- MATCHUP LIVE: PASS — week 7, games left 29 mine / 32 ROOKS FTW.
- BOX PULL: PASS — 2026-12-02: 11 games, 282 player lines. Two outlets: 281 matched; 1 player with 2 disputed cells (flagged, ESPN's value kept).
- MANAGER LOG: PASS — 2026-12-02: 12 lineups, 1 start lost league-wide; 2 new moves, 246 on record. The stored-prompt rerun found 0 new.
- TAG OUTCOMES: PASS — 34 flagged: 9 no game, 6 played, 17 sat, 2 unresolved.
- LINEUP LOG: PASS — 2026-12-02: agreed.
- SEASON LINES / MINUTES LINE / THREES LINE / SEASON BOARD: PASS — 309 lines moved by 0.25+; 5 auto rows.
- STATUS GATE: PASS — status_2026-12-03.json: 39 flagged rows, each tiered with a dated receipt.
- TRANSACTIONS: PASS — Utah signed Cam Thomas and waived Tony Bradley (neither is rostered).
- LEAGUE PAIRINGS / IL RETURN: PASS.
- DECISION LOG: PASS R-2026-12-03-01 add_drop Alex Caruso for Neemias Queta; moves: nothing new.
- TITLE WATCH: PASS — title 17.5% (was 17.3%), +0.2 against a band of ±0.7: within the band.
- WEEK MATCHUP: PASS — to date from Yahoo, 3 days, 0 missing; **projected 4-5-0** (see below).
- DECISION CARD: PASS — 2 pairs; **the order changes between the worlds**; the top pair holds in 4 of 4 variants.
- LEAGUE TABLE: PASS — power #1 SNOWTIME WHITE WALKERS (0.587), you #2 (0.568); Yahoo W-L-T matches the kit's finished weeks for 12 teams.
- FORM BOARD: PASS.
- SEASON DECK: PASS — 7 panes, 317 board rows, 39 status rows; render: 7 tabs, 0 page errors.

## Week 7 vs ROOKS FTW — the projection turned

| | 12-02 morning | 12-02 afternoon (Cup code) | 12-03 morning |
|---|---|---|---|
| Yahoo score to date | 6-3 | — | 7-2 |
| Projected final | 7-2-0 | 4-5-0 | **4-5-0** |
| Expected categories | 5.6 | 4.8 | 4.3 |
| Chance of 5+ categories | 82% | — | 45% |
| Remaining days counted | 12-02, 12-03, 12-12, 12-13 | adds **12-10, 12-11** | 12-03, **12-10, 12-11**, 12-12, 12-13 |

- **What changed:** the remaining-days list gained 12-10 and 12-11. These are NBA Cup knockout days, which the cup-games change merged on 12-02 (PR #310) now counts.
- ROOKS FTW has played far less so far (234 points to David's 375), so the extra days favor them. Kit games left: 29 mine, 32 theirs; Yahoo shows 30 and 34.
- Categories the kit now projects lost despite leading today: 3PTM, PTS, AST, ST, BLK.
  - PTS (46%) and ST (41%) are near coin flips.
  - 3PTM (15%) and BLK (12%) are clear.
- **Checked:** the turn came with the Cup code, not with today's results.
  - The 12-02 afternoon card, the first run on PR #310's code (`add_cup_undated`, window 12-04..12-11), already projected 4-5-0 (4.82 expected) and counted 12-10 and 12-11.
  - That afternoon's report did not mention the turn; this one does.
- No player of David's has a game today (12-03).

## League moves (rosters 12-02 to 12-03)

- **Looking Cool Joker!** — added Kyle Kuzma.
- **John's Cool Team** — added Bones Hyland, dropped Precious Achiuwa; Brandon Ingram to IL, Matisse Thybulle off IL.
- **ANONG NANGIANNIS?!** — Collin Murray-Boyles to IL; Trey Murphy III off IL.
- **MISSI ELLIOTT** — Joel Embiid to IL; Yves Missi off IL.
- **David's roster:** unchanged.
  - Tyrese Haliburton is still O on Yahoo, in an IL slot.

## Waivers and title

- **Waiver scan:** 8 of 520 pairs are positive. Both pairs checked in the simulator name **Neemias Queta** as the drop (±0.7 sampling error):
  - Add **Alex Caruso** (OKC; now a free agent): +0.036 cats/week; title 18.1% (+0.6), inside sampling error.
  - Add **Julian Champagnie** (SAS; no longer flagged Q): +0.034 cats/week; title 18.3% (+0.8).
  - The scan cannot rank the two adds.
- **Decision card:**
  - If injured players never return, Champagnie leads (+0.8).
  - If IL players return on ESPN's dates, Caruso leads (+1.4 vs +1.0).
  - This week: Caruso is −0.08 expected categories and Champagnie is +0.03.
- **Hold check:** Queta has started his last 16 games, which would put a free player on the starts watch.
- **Title:** 17.5% ± 0.5 (2 runs × 10,000 seasons). Playoffs 99.7%.
  - Return scenario (IL players back on ESPN's dates): ≈20.0%. This is a scenario, not a forecast.
- **Adds this week:** 0 of 4 used.

## Deck

- Read before publishing: the live page was Version 122 (1796253321-b576), this session's 12-02 afternoon publish.
- Published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe as Version 123 (1796302073-1cfd).
- The 809,384 built bytes are contained in the 809,930-byte live page, which renders 7 tabs with 0 page errors.
- **WROTE:** 46 paths (morning.py).

## Decision for David

The drop the kit names has moved from Washington to Queta, and both adds are within sampling error of each other. Haliburton is still O, so his IL slot costs nothing today.

1. **Make no move today; re-check at the afternoon run (Recommended).** Neither add clears the ±0.7 noise by much. The named drop, Queta, has started 16 straight. Nobody on David's roster plays today, so waiting costs nothing.
2. **Add Champagnie, drop Queta.** This is the better pair if injured players stay out, and the only one positive for this week's matchup.
3. **Add Caruso, drop Queta.** This is the better pair if IL players return on ESPN's dates, but it costs a little this week.

Also open:
- The week projection turned to 4-5-0 when the Cup code began counting each team's undated Cup games (see above). That code is the owner-approved PR #310; this report records the effect and changes nothing.
- The rebuild still differs from Yahoo on 1 stat (ROOKS FTW steals).

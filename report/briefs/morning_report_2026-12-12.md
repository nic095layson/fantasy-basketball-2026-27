# Morning report — 2026-12-12

**MORNING: PASS — 2026-12-12: 23 steps; brief report/briefs/brief_2026-12-12.md; record report/briefs/morning_2026-12-12.json**

- T0 2026-12-12T12:40:39Z; step-4 path: `--since` (morning.py lists it).
- Repos: kit already attached; deck repo pulled, already up to date. Branch: season/daily reset to origin; merge of origin/main "Already up to date"; no stash.
- Flaim: tools present; league 478.l.36464. 12/12 rosters (called one at a time), matchups (week 7), available players (100), standings: all returned data, no retries. Dated call team 11 as_of 2026-12-11: returned data. FantasyBot: outlook only (1 call, data).
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-12.json; 6 not in the deck pool: Kris Murray, Charles Bassey, Caleb Martin, Ousmane Dieng, Danny Wolf, Matisse Thybulle
- WEEK MATCHUP: PASS — 2026-12-12: week 7 vs ROOKS FTW; to date from Yahoo (rebuild differs on 20 stat(s)); to date 12 day(s), 0 missing; projected 6-3-0; pickups ran (drop PJ Washington, 79 free agents scored from the Yahoo list)
- League moves (12-11 to 12-12): SNOWTIME WHITE WALKERS: Dylan Harper to IL, Jrue Holiday off IL. Nothing else.
- Matchup live: games left 11 mine / 11 ROOKS FTW. Yahoo to date: 6-3 your way.
- TAG OUTCOMES: PASS — 2026-12-11: 25 flagged player(s) 22 no game, 2 played, 1 unresolved
- MINUTES LINE: PASS — 2026-12-12: 344 players, 308 with games; ratio >= 1.10 for 11, <= 0.90 for 22; 38 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines)
- Box scores 12-11: 1 game, single-source (ESPN only), labelled in data/actuals/2026-12-11.json.
- Transactions feed: one NBA deal on 12-11 names rostered players (Michael Porter Jr., Looking Cool Joker!; Trey Murphy III, ANONG NANGIANNIS?!). Read from ESPN's transactions feed [SINGLE-SOURCE].
- Manager log: frozen (owner 2026-12-07).
- Deck: v140 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; built bytes found in the live page; 7 tabs present.
- WROTE: 43 path(s).
- Lineup (daily-fill rule): PG Gillespie, SG Spencer, SF Lendeborg, PF Bridges, F McDaniels, C Ware; no game today: Haliburton, Queta, White, Irving, Collins, Durant, Washington.
- Top waiver pair: add Alex Caruso, drop Neemias Queta, +0.051 cats/week, title 24.3% (+1.2) against ±0.8 sampling error; Champagnie for Queta +1.3; the two are inside sampling error of each other. Queta has started 19 in a row (hold check).
- Waiver scan status: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams, Cason Wallace, Tobias Harris, Justin Champagnie, Bradley Beal, Dean Wade, Luguentz Dort.
- Title: 23.1% ± 0.6 (+0.2, within the ±0.8 band). Band: no FRAGILE constant; weekly_availability SENSITIVE −1.9 / +1.2. IL-return scenario ≈21.1%; ROOM_RULE_ON is FRAGILE: +5.3 (rule off). Method line: deck engine not readable (shallow deck clone; see PR #327 D2).
- Season-line movers: 310 lines moved by 0.25+; unpooled with games: 166.
- Failures: none. Stash: none.

## Decision for David
1. **No move today (Recommended)**: the waiver gain (+1.2 to +1.3) sits just above the ±0.8 noise and the scan cannot rank the two adds.
2. Add Caruso, drop Queta.
3. Add Champagnie, drop Queta.

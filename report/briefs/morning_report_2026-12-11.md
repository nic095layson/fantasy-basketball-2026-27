# Morning report — 2026-12-11

**MORNING: PASS — 2026-12-11: 23 steps; brief report/briefs/brief_2026-12-11.md; record report/briefs/morning_2026-12-11.json**

- T0 2026-12-11T12:41:23Z; step-4 path: `--since` (morning.py lists it).
- Repos: kit already attached (origin nic095layson/fantasy-basketball-2026-27); deck repo pulled, already up to date. Branch: season/daily reset to origin, merge of origin/main "Already up to date"; no stash.
- Flaim: tools present; league ANTI MARTIN MARTIN CLUB = 478.l.36464; 12/12 rosters, matchups (week 7), available players (100), standings — no retries. Dated call team 11 as_of 2026-12-10: returned data. FantasyBot: outlook only (1 call, data); 13 roster calls not needed (Flaim complete).
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-11.json; 6 not in the deck pool (simulated once the season lines give an auto row, 3+ games): Kris Murray, Charles Bassey, Caleb Martin, Ousmane Dieng, Danny Wolf, Matisse Thybulle
- WEEK MATCHUP: PASS — 2026-12-11: week 7 vs ROOKS FTW; to date from Yahoo (rebuild differs on 2 stat(s)); to date 11 day(s), 0 missing; projected 7-2-0; pickups ran (drop PJ Washington, 80 free agents scored from the Yahoo list)
- League moves (2026-12-10 → 12-11): MISSI ELLIOTT added Danny Wolf, dropped Jordan Poole and Yves Missi, Joel Embiid off IL; yours: Ty Jerome to IL, Jaden McDaniels off IL.
- Matchup live: games left 12 mine / 12 ROOKS FTW. Yahoo to date: 6-3 your way.
- TAG OUTCOMES: PASS — 2026-12-10: 31 flagged player(s) 4 no game, 8 played, 18 sat, 1 unresolved
- MINUTES LINE: PASS — 2026-12-11: 344 players, 308 with games; ratio >= 1.10 for 11, <= 0.90 for 22; 38 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines)
- Manager log: frozen (owner 2026-12-07). No manager-log step ran in morning.py today (PR #321 quieted it).
- Deck: v138 published to https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe; built bytes found in the live page; 7 tabs present.
- WROTE: 44 path(s).
- Lineup: no game today for any of your 13 actives (brief, daily-fill rule).
- Top waiver pair: add Julian Champagnie, drop Neemias Queta, +0.052 cats/week, title 24.0% (+1.2) against ±0.8 sampling error; Caruso for Queta +1.1; the two are inside sampling error of each other. Hold check flags Queta (18 straight starts).
- Waiver scan status: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams, Cason Wallace, Tobias Harris, Justin Champagnie, Bradley Beal, Dean Wade, Luguentz Dort.
- Title: 22.8% ± 0.6 (MOVED +1.8 vs 21.0%). Band: no FRAGILE constant; weekly_availability SENSITIVE −1.9 / +1.2. IL-return scenario ≈20.3%; ROOM_RULE_ON is FRAGILE: +4.0 (rule off).
- Season-line movers: 310 lines moved by 0.25+ (SEASON LINES); unpooled with games: 166 players; 6 rostered get auto rows.
- Noted: the brief's method line reads "deck engine not readable". This is new and expected: PR #322 (F2) makes the fingerprint answer 'not readable' on the shallow (depth-1) deck clone. The band check still reads CURRENT.
- Failures: none. Stash: none.

## Decision for David
1. **No move today (Recommended)**: the waiver gain is +1.1 to +1.2 title points, only just above the ±0.8 noise, and none of your players have a game today.
2. Add Champagnie, drop Queta, if you want the small steady gain; the hold check notes Queta has started 18 in a row.
3. Add Caruso, drop Queta: the same size of gain; the scan cannot rank 2 vs 3.

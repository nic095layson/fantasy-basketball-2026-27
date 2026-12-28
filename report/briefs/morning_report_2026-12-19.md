# Morning report — 2026-12-19

MORNING: PASS — 2026-12-19: 23 steps; brief report/briefs/brief_2026-12-19.md; record report/briefs/morning_2026-12-19.json

- T0 2026-12-19T12:40:43Z. Step 4 path: `--since` (morning.py lists it).
- Repos: kit already attached; deck repo pulled (`--ff-only`), not shallow. Branch reset to origin/season/daily; merge of origin/main already up to date. No stash.
- Flaim: tools present; league 478.l.36464 found. 12 of 12 roster calls returned data, called one at a time. Matchups, the 100-player available list, league info and standings all returned. The dated team-11 roster (as_of 2026-12-18) returned. No retries.
- FantasyBot: tools present. get_matchup_outlook returned (1 call). Roster calls not needed (Flaim complete).
- LEAGUE LIVE: PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-19.json; 3 not in the deck pool: Charles Bassey, Danny Wolf, Matisse Thybulle.
- MATCHUP LIVE: PASS — week 8, games left 9 mine / 11 John's Cool Team; wrote data/news/matchup_live_2026-12-19.json
- WEEK MATCHUP: PASS — 2026-12-19: week 8 vs John's Cool Team; to date from Yahoo (rebuild differs on 12 stat(s)); to date 5 day(s), 0 missing; projected 3-6-0; pickups: no finished low-value player; pool pool_season.csv; wrote report/briefs/week_matchup_2026-12-19.json
- League moves (data/news/league_moves_2026-12-19.json):
  - KEL'EL YAXEL HALQUETA (you): added Tobias Harris, dropped PJ Washington; Tyrese Haliburton to IL; Ty Jerome off IL.
  - John's Cool Team: Aaron Gordon to IL; Bones Hyland off IL.
  - ANONG NANGIANNIS?!: added Quentin Grimes, dropped Scoot Henderson.
  - Looking Cool Joker!: added Pelle Larsson, dropped T.J. McConnell.
- BOX PULL: PASS — 2026-12-18: 12 games, 300 player lines; two outlets, 296 matched, 4 disputed cells (ESPN's value kept).
- TAG OUTCOMES: PASS — 2026-12-18: 41 flagged player(s) 9 no game, 7 played, 24 sat, 1 unresolved; data/status/tag_outcomes.jsonl
- MINUTES LINE: PASS — 2026-12-19: 341 players, 307 with games; ratio >= 1.10 for 11, <= 0.90 for 22; 36 unscaled (no preseason mpg); full candidate from the blend (PTS/REB/AST switched in season lines), wrote pool_season_mt.csv, projections_season_mt.csv
- STATUS GATE: PASS — status_2026-12-19.json: 43 flagged row(s), each tiered with a dated receipt
- Season lines: 312 lines moved by 0.25+ (full list in report/season/board_2026-12-19.md). Auto rows for 3 rostered unpooled players (Bassey, Wolf, Thybulle). 81 unpooled player lines in yesterday's box scores.
- Manager log: frozen (owner 2026-12-07).
- Deck: v154 at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Built bytes found in the live page. 7 tabs (render check in SEASON DECK).
- WROTE: 44 path(s).
- **Title: 19.4% ± 0.5, down from 25.7% (−6.3; the band is ±0.8, so this is MOVED).**
  - TITLE WATCH names what changed without splitting the move between the causes:
    - 3 kit merges: #327, #334 (title-jump method fixes) and #343.
    - Your roster: +Harris, −Washington; Haliburton to IL; Jerome off IL.
    - 3 other teams' moves.
  - IL-return scenario: ≈23.9% (+0.9).
  - Structural bands, from the sweep of 2026-12-14: TEAM_WEEK_SHOCK is FRAGILE, +5.3 / +3.2 / −0.6. weekly_availability is FRAGILE, −0.3 / +0.2 / −2.3 / +2.2.
  - Caveat: that sweep predates the #334 merge.
- Brief lineup: none today. The brief says none of your players has a game today (Kyrie Irving plays but is Out). The matchup-live record gives each starter 1 game left (Sunday). I didn't check the NBA schedule directly.
- Top waiver pair: add Alex Caruso (OKC), drop Tobias Harris. +0.030 cats/week; title 20.3% (+0.9), against a ±0.8 noise band. Caruso is Q today (Yahoo); ESPN's earliest return is 2026-12-20.
- Waiver status line: Status from Yahoo and ESPN. Set aside as Out: Jalen Williams, Cason Wallace, PJ Washington (ESPN's earliest return 2026-12-26), Justin Champagnie, Bradley Beal, Joan Beringer.
- Trade offer (Lendeborg, Bridges, White for Mobley, Bane): still not on the rosters.
- Failures: none. Stash: none.

## Decisions for David

Title drop (−6.3):
1. **Ask MAIN for a short trace that splits the −6.3 between the #334 method change and the roster moves before acting on it (Recommended).** The kit names the causes but doesn't split them.
2. Take it as is. Today's figures already run on the merged method.

Waiver:
1. **Hold; recheck tomorrow when Caruso's status clears (Recommended).** He is Q today, and the +0.9 sits just past the noise band.
2. Add Caruso for Harris now.

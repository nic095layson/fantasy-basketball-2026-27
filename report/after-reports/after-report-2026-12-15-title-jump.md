# Why the title share moved from 22.6% to 27.1% overnight (2026-12-14 to 2026-12-15)

Pull window: 2026-12-15 → 2026-12-15 (no pull: records branch season/daily, morning-run commits 68f7b2c (12-14) and 69de01f (12-15), deck main 4fcd92b4, read only).

**Owner's request (2026-12-15).** "Provide a report on why title share jumped from 22.6 to 27 overnight and provide data support for this - or identify if this was a mistake and what proposed fix."

**Method up front.** Stated to the owner before the runs: rebuild the 12-14 title share on the 12-14 morning-run inputs, then replace one input at a time with the 12-15 file, same seeds (2026, 2027) and run counts (10,000 seasons each) as the brief, through the brief's own calls (`co_gm.rosters`, `co_gm.run_league_sim`; `title_run.py` beside this report). Three inputs differ between the two commits: `data/league_schedule.json`, `data/league_state.json`, `data/season/pool_season.csv`. The simulator's code does not (`git diff --quiet 68f7b2c 69de01f -- scripts/co_gm.py scripts/daily_brief.py`; the deck was 4fcd92b4 both days). All eight combinations were run; the split below is each input's average marginal over the six orders (Shapley), which sums to the observed move exactly. Record: `title-jump-2026-12-15/trace.json`.

**Verdict. The +4.5 is real arithmetic on three input changes, with no code change in the simulator: rosters +2.1, season lines +1.7, week 7's final +0.7 (sum 4.46, observed 4.46). Two of those three carry a method defect. (1) Week 7's result (your 8-1 over ROOKS FTW) should already have been in Monday's 22.6: on Mondays the schedule's played weeks are rebuilt before that morning's scoreboard intake writes the finished week, so every Monday title share re-simulates a week already final, and Tuesday's absorbs it. (2) 1.8 of the roster part is one rival, SNOWTIME WHITE WALKERS, moving Luka Doncic and RJ Barrett to IL slots; both are Day-To-Day on ESPN with an expected return of 2026-12-16, but the headline plays every IL player as absent for the rest of the season. In the brief's own "IL players return on ESPN's date" world the move is +2.0 (19.5% to 21.5%), not +4.5.** (EVIDENCE: the runs below, this session; ESPN rows from `data/status/espn_injuries_2026-12-15.json`; the IL-return figures from `report/il_return/il_return_2026-12-14.json` and `_2026-12-15.json`.)

Runner impact: none (a report; nothing in the runs changes).

Pool rows touched: none

## 1. The runs (owner's title share, %, seeds 2026 / 2027, 10,000 seasons each)

| Inputs from 12-15 | seed 2026 | seed 2027 | mean | vs 12-14 |
|---|---|---|---|---|
| none (12-14 as run) | 22.56 | 22.67 | 22.62 | — (the brief's own 22.56 / 22.67: reproduced exactly) |
| schedule only | 22.89 | 23.52 | 23.20 | +0.58 |
| rosters only | 25.30 | 25.69 | 25.50 | +2.88 |
| lines only | 25.07 | 24.76 | 24.91 | +2.29 |
| schedule + rosters | 26.02 | 26.66 | 26.34 | +3.72 |
| schedule + lines | 25.87 | 26.23 | 26.05 | +3.43 |
| rosters + lines | 26.47 | 26.62 | 26.55 | +3.93 |
| all three (12-15 as run) | 27.27 | 26.89 | 27.08 | +4.46 (the brief's own 27.27 / 26.89) |

Split over the six orders: **rosters +2.10, lines +1.66, schedule (week 7 final) +0.70**; sum +4.46.

Rosters, one team's 12-15 roster at a time (others as on 12-14): SNOWTIME WHITE WALKERS +1.83 (Luka Doncic and RJ Barrett to IL; Dylan Harper and Jrue Holiday off IL; Kingston Flemings for Jamal Shead); MAXEYDRIVERBMYSHRINK4THEHR +0.90 (Goga Bitadze for Tobias Harris); ANONG NANGIANNIS?! +0.22 (Terrence Shannon Jr off IL); John's Cool Team +0.15 (Jayson Tatum to IL, ESPN: rest, Day-To-Day; Jalen Green off IL); Looking Cool Joker! -0.10 (Payton Pritchard to IL, Jaren Jackson Jr. off).

Lines, split: your players' 12-15 lines alone +1.05 (small gains after the 12-14 games: Collin Gillespie +0.6 pts, Kevin Durant, Miles Bridges, Jaden McDaniels, Neemias Queta +0.3 pts each; John Collins -0.4); the rivals' lines alone +0.84.

Sampling error: each mean is two runs of 10,000 seasons; the brief's band for a one-day comparison is ±0.8 (its own title-watch line). The two seeds' differences agree in sign for every input. Structural band, as the 12-15 brief prints it from the 12-14 sweep: TEAM_WEEK_SHOCK is FRAGILE (+5.3 / +3.2 / -0.6), weekly_availability is FRAGILE (-2.3 / +2.2), ROOM_RULE_ON is FRAGILE (-8.0). That sweep ran on the 12-14 schedule, which also lacked week 7 (defect 1).

## 2. The two defects

**D1, the Monday lag (a timing bug).** `morning.py` runs `league_pairings.py` (which compiles `played` from `data/weeks/week_N.json`) before the brief, but on Mondays `scoreboard_intake.py`, which writes `week_N.json`, runs after `morning.py` (Runner prompt step 4). EVIDENCE: `week_7.json` was committed by the 12-14 morning run (68f7b2c), but that run's LEAGUE PAIRINGS line says "6 week(s) played" and the 12-15 line "7 week(s) played"; `data/league_schedule.json` changed only on Tuesdays (11-17, 11-24, 12-01, 12-15) since 11-10. Effect here +0.6 to +0.8 (0.58 alone; 0.70 in the split). It is small this time because the model already expected you to win week 7; a close week would move it more. The Monday season sweep reads the same stale schedule.

**D2, Day-To-Day IL moves read as season-long (a model assumption, documented).** The headline plays an IL player as absent for every remaining week (D-IS-8, owner 2026-10-20); the brief's IL-return section gives the "return on ESPN's date" world beside it. A rival's short IL stash therefore moves your headline as if the player were lost for the season. Here that is +1.8 of the +4.5, on two players ESPN lists Day-To-Day with a 12-16 return. Checked: on the 12-15 inputs with SNOWTIME's 12-14 roster put back (Doncic and Barrett active, Harper and Holiday on IL, 13 active, legal), your share reads 25.41% (25.37 / 25.44), 1.67 below 27.08. A first try that moved both to the bench without a drop gave SNOWTIME 15 active players, over the limit of 13; that run was discarded unquoted (the 2026-11-24 corrections-log lesson).

Not a defect: the line update (+1.7) is the season lines absorbing 12-14's games (11 games), and Tobias Harris leaving a rival (+0.9) is a real roster move.

## 3. Bounds

Out of scope by design: building either fix (the owner decides below); re-running the 12-14 sweep with week 7 in; the 12-15 waiver figures (Caruso for Queta) beyond noting they sit on the same inputs.

In scope and unverified: which two players SNOWTIME will move when Doncic and Barrett come back (the reversal above assumes its 12-14 roster); the line split's interaction (own +1.05 and rivals +0.84 alone sum to 1.89 against 2.29 together; not split further).

## 4. Next steps (owner decisions)

1. D1: compile the finished week before the brief on Mondays. (a) Recommended: `morning.py` runs the scoreboard intake for last week right after league live on a Monday, before league pairings, and the Runner's separate step 4 call goes (code plus a Runner paste, read back). (b) Have `league_pairings.py` read last week's finals straight from the day's Flaim pull. (c) Leave it and read Monday's figure as one week behind.
2. D2: (a) Recommended: keep the headline as is, but print the IL-return ("on ESPN's date") figure beside it in the title line and the title watch, so a stash move is read against both. (b) A method change: play an IL player whose ESPN return is within 7 days as active in the headline (red-first, sweep, Monday). (c) Leave it.

## 4b. Provenance

Session of 2026-12-15 (session model A, the MAIN session; branch `claude/title-jump-2026-12-15`). Re-verify: on worktrees of 68f7b2c with the named files from 69de01f, `python3 -I report/after-reports/title-jump-2026-12-15/title_run.py <root> 10000` (a deck checkout beside the root).

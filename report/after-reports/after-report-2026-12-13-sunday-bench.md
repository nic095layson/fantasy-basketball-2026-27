# Week 7, last day: bench every player with a game (2026-12-13)

Pull window: 2026-12-13 → 2026-12-13 (no pull: the morning run's records on season/daily 7fb5c079, read only; league settings read once through Flaim).

**Owner's request (2026-12-13).** "I want to secure as many category wins today- who should I start or intentionally bench to statistically secure wins". Then, after the decision: "Yes log it and the results of your decision today".

**Method up front.** Stated to the owner before the run: per-game lines from the 12-13 season pool (`data/season/pool_season.csv` on season/daily); counts Poisson per game, makes binomial on Poisson attempts at each player's season percentage; the opponent's two Q players (George, Wembanyama) play with probability 0.5; my Q players (Queta, Haliburton) scored as playing (sitting equals benching); 40,000 draws for each of the 32 start/bench sets. Robustness: two seeds, a fatter-tailed variant (negative binomial, dispersion 0.25), and both opponent Q players certain to play. Week totals to date are Yahoo's from the morning pull (through 12-12).

**Verdict. Bench all five of my players with a game (White, Haliburton, Durant, Collins, Queta): 7.92 expected categories against 7.06 starting all five; the best set in all 8 runs (EVIDENCE: `sunday-bench-2026-12-13/sunday_sim.py`, output in section 1).**

Runner impact: none (a record; nothing the Runner runs or reads changes).

Pool rows touched: none

## 1. Results (base model, seed 1; 40,000 draws)

| Category | Bench all 5 | Start all 5 | Basis |
|---|---|---|---|
| TO | 1.00 | 0.13 | Me 103, them 104 to date: their count only rises, so adding none locks it (arithmetic, not the model) |
| FT% | 0.92 | 0.68 | .840 vs .834 to date |
| FG% | 1.00 | 0.99 | .500 vs .483 |
| BLK | 0.00 | 0.26 | 25 vs 29 to date |
| 3PTM, PTS, REB, AST, ST | 1.00 | 1.00 | Leads of 20 to 101 |
| Expected categories | 7.916 | 7.058 | |

One starter alone, against benching all: White −0.162, Haliburton −0.218, Collins −0.247, Durant −0.335, Queta −0.348.

Two error bars: sampling ±0.002 expected categories (seed 2 gave 7.917 / 7.059); structural band across the four variants 7.755 to 7.916 for benching all, 7.042 to 7.110 for starting all. The ranking held in every run.

## 2. The actual result

**Pending.** Tonight's games were not final when this was written. The week's final score and the four contested categories (FG%, FT%, BLK, TO) are in the 12-14 morning pull (`data/source/flaim/pull_2026-12-14.json`, `report/league/league_2026-12-14.json`); predicted 8–1 (BLK lost). Whether the owner benched all five is his record in Yahoo, not read here.

## 3. Bounds

Out of scope by design: season value (a bench day costs nothing in head-to-head standings); any add or drop.

In scope and unverified: a minimum-games rule — NOT-ATTEMPTED beyond the Flaim settings read, which lists none; not load-bearing (58 games already counted). Mid-day status changes after the 12:45Z status file — not checked; a Q player ruled out only makes benching him moot.

A session error on the way, logged in `report/corrections-log.md` (2026-12-13): the bench's three slots were read as a cap on who may sit. The owner corrected it before any lineup advice went out.

## 4. Next steps (owner decisions)

1. Merge this pull request on your word.
2. Whether the 12-14 actual result is appended to section 2 (the Monday check-in, or by hand).

## 5. Provenance

Session of 2026-12-13 (session model A, Main session; branch `claude/sunday-bench-log`). Inputs: `report/briefs/week_matchup_2026-12-13.json`, `data/status/status_2026-12-13.json`, `data/season/pool_season.csv` at season/daily 7fb5c079. Re-verify: `git show 7fb5c079:data/season/pool_season.csv > /tmp/pool.csv && python3 report/after-reports/sunday-bench-2026-12-13/sunday_sim.py /tmp/pool.csv`.

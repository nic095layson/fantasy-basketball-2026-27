# Forecast accuracy — week by week

Each finished week graded against the box scores and the final scores (`scripts/accuracy_week.py`; `report/accuracy.json` is the record, one row per week, never rewritten). Players with 2+ games in the week.

## Player lines: points per game (projected / actual, bias, MAE, rank correlation)

| week | players | preseason | bias | MAE | rank | in-season | bias | MAE | rank | minutes candidate | bias | MAE | rank |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 261 | 13.50 / 11.95 | 13.0% | 3.50 | 0.77 | no snapshot | | |  | no snapshot | | |  |
| 2 | 252 | 13.14 / 11.88 | 10.6% | 3.60 | 0.77 | 12.89 / 11.86 | 8.7% | 3.46 | 0.79 | 12.76 / 11.86 | 7.6% | 3.34 | 0.81 |
| 3 | 255 | 13.06 / 11.63 | 12.3% | 3.77 | 0.73 | 12.61 / 11.55 | 9.1% | 3.39 | 0.79 | 12.50 / 11.55 | 8.2% | 3.30 | 0.80 |
| 4 | 240 | 13.26 / 12.55 | 5.7% | 3.64 | 0.72 | 12.62 / 12.41 | 1.7% | 3.21 | 0.77 | 12.51 / 12.41 | 0.8% | 3.12 | 0.78 |
| 5 | 242 | 12.82 / 12.18 | 5.2% | 3.68 | 0.74 | 12.17 / 12.06 | 0.9% | 3.18 | 0.81 | 12.09 / 12.06 | 0.3% | 3.10 | 0.82 |
| 6 | 238 | 12.87 / 12.01 | 7.1% | 3.69 | 0.70 | 12.23 / 11.90 | 2.7% | 3.13 | 0.81 | 12.23 / 11.90 | 2.7% | 3.13 | 0.81 |
| 7 | 255 | 12.94 / 12.01 | 7.8% | 3.34 | 0.75 | 12.38 / 11.90 | 4.0% | 2.73 | 0.85 | 12.38 / 11.90 | 4.0% | 2.73 | 0.85 |
| 8 | 246 | 12.83 / 12.30 | 4.3% | 3.61 | 0.76 | 12.27 / 12.19 | 0.6% | 3.05 | 0.85 | 12.27 / 12.19 | 0.6% | 3.05 | 0.85 |
| 9 | 236 | 12.88 / 12.31 | 4.7% | 3.60 | 0.75 | 12.18 / 12.25 | -0.6% | 2.91 | 0.85 | 12.18 / 12.25 | -0.6% | 2.91 | 0.85 |

Switch rule (D-ML-1, pre-committed 2026-10-27): the minutes candidate replaces nothing until its MAE beats the in-season line's on PTS, REB and AST in 3 of 4 consecutive graded weeks, on the owner's word. Met in weeks 2, 3 and 4; switched on PTS, REB and AST on 2026-11-16 (owner: "Switch now"). From week 6 the in-season line carries it.

## Player lines: threes made per game (projected / actual, bias, MAE, rank correlation)

| week | players | in-season | bias | MAE | rank | threes-split candidate | bias | MAE | rank |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 261 | no snapshot | | |  | no snapshot | | |  |
| 2 | 252 | 1.42 / 1.37 | 3.3% | 0.67 | 0.68 | no snapshot | | |  |
| 3 | 255 | 1.39 / 1.28 | 9.1% | 0.61 | 0.76 | no snapshot | | |  |
| 4 | 240 | 1.39 / 1.46 | -4.6% | 0.61 | 0.74 | no snapshot | | |  |
| 5 | 242 | 1.35 / 1.40 | -3.2% | 0.61 | 0.76 | 1.38 / 1.40 | -1.5% | 0.61 | 0.76 |
| 6 | 238 | 1.37 / 1.32 | 4.4% | 0.61 | 0.69 | 1.39 / 1.32 | 5.7% | 0.62 | 0.69 |
| 7 | 255 | 1.36 / 1.34 | 1.0% | 0.54 | 0.80 | 1.37 / 1.34 | 2.1% | 0.54 | 0.80 |
| 8 | 246 | 1.37 / 1.40 | -2.6% | 0.56 | 0.81 | 1.38 / 1.40 | -1.9% | 0.56 | 0.81 |
| 9 | 236 | 1.37 / 1.41 | -2.8% | 0.54 | 0.76 | 1.37 / 1.41 | -2.4% | 0.54 | 0.77 |

Switch rule (D-TS-1, pre-committed 2026-11-12): the threes-split candidate replaces nothing until its MAE on threes made beats the in-season line's in 3 of 4 consecutive graded weeks, on the owner's word.

## Player lines: points per game, usage-share candidate (projected / actual, bias, MAE, rank correlation)

| week | players | in-season | bias | MAE | rank | usage-share candidate | bias | MAE | rank |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 261 | no snapshot | | |  | no snapshot | | |  |
| 2 | 252 | 12.89 / 11.86 | 8.7% | 3.46 | 0.79 | no snapshot | | |  |
| 3 | 255 | 12.61 / 11.55 | 9.1% | 3.39 | 0.79 | no snapshot | | |  |
| 4 | 240 | 12.62 / 12.41 | 1.7% | 3.21 | 0.77 | no snapshot | | |  |
| 5 | 242 | 12.17 / 12.06 | 0.9% | 3.18 | 0.81 | no snapshot | | |  |
| 6 | 238 | 12.23 / 11.90 | 2.7% | 3.13 | 0.81 | no snapshot | | |  |
| 7 | 255 | 12.38 / 11.90 | 4.0% | 2.73 | 0.85 | no snapshot | | |  |
| 8 | 246 | 12.27 / 12.19 | 0.6% | 3.05 | 0.85 | no snapshot | | |  |
| 9 | 236 | 12.18 / 12.25 | -0.6% | 2.91 | 0.85 | no snapshot | | |  |

Switch rule (D-US-1, pre-committed 2026-12-21): the usage-share candidate replaces nothing until its MAE on points beats the in-season line's in 3 of 4 consecutive graded weeks, on the owner's word.

## Availability: share of team games played, by the tier the simulator assumes

| week | tier | assumed | played / team games | share |
|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 / 22 | 0.00 |
| 1 | 0.75 | 0.75 | 55 / 96 | 0.57 |
| 1 | 0.79 | 0.79 | 4 / 5 | 0.80 |
| 1 | 0.88 | 0.88 | 670 / 809 | 0.83 |
| 2 | 0.00 | 0.00 | 0 / 26 | 0.00 |
| 2 | 0.75 | 0.75 | 59 / 111 | 0.53 |
| 2 | 0.79 | 0.79 | 6 / 6 | 1.00 |
| 2 | 0.88 | 0.88 | 727 / 918 | 0.79 |
| 3 | 0.00 | 0.00 | 3 / 29 | 0.10 |
| 3 | 0.75 | 0.75 | 69 / 119 | 0.58 |
| 3 | 0.79 | 0.79 | 7 / 8 | 0.88 |
| 3 | 0.88 | 0.88 | 774 / 1009 | 0.77 |
| 4 | 0.00 | 0.00 | 3 / 26 | 0.12 |
| 4 | 0.75 | 0.75 | 62 / 112 | 0.55 |
| 4 | 0.79 | 0.79 | 6 / 7 | 0.86 |
| 4 | 0.88 | 0.88 | 706 / 958 | 0.74 |
| 5 | 0.00 | 0.00 | 3 / 29 | 0.10 |
| 5 | 0.65 | 0.65 | 62 / 115 | 0.54 |
| 5 | 0.79 | 0.79 | 7 / 7 | 1.00 |
| 5 | 0.80 | 0.80 | 699 / 952 | 0.73 |
| 6 | 0.00 | 0.00 | 6 / 27 | 0.22 |
| 6 | 0.65 | 0.65 | 62 / 105 | 0.59 |
| 6 | 0.79 | 0.79 | 3 / 6 | 0.50 |
| 6 | 0.80 | 0.80 | 664 / 898 | 0.74 |
| 7 | 0.00 | 0.00 | 10 / 37 | 0.27 |
| 7 | 0.65 | 0.65 | 114 / 164 | 0.70 |
| 7 | 0.79 | 0.79 | 4 / 9 | 0.44 |
| 7 | 0.80 | 0.80 | 990 / 1388 | 0.71 |
| 8 | 0.00 | 0.00 | 7 / 29 | 0.24 |
| 8 | 0.65 | 0.65 | 79 / 119 | 0.66 |
| 8 | 0.79 | 0.79 | 1 / 7 | 0.14 |
| 8 | 0.80 | 0.80 | 740 / 1035 | 0.71 |
| 9 | 0.00 | 0.00 | 6 / 29 | 0.21 |
| 9 | 0.65 | 0.65 | 66 / 109 | 0.61 |
| 9 | 0.79 | 0.79 | 0 / 7 | 0.00 |
| 9 | 0.80 | 0.80 | 708 / 1001 | 0.71 |

## Forecasts

| week | your P(win) | result | daily card Brier vs lead | league matchups scored | league Brier (real games, primary) | league Brier (flat 3.5, shadow) |
|---|---|---|---|---|---|---|
| 1 | 0.606 | 3 cats | 0.034 vs 0.174 | 0 | – | – |
| 2 | 0.576 | 7 cats | 0.145 vs 0.294 | 0 | – | – |
| 3 | 0.847 | 7 cats | 0.124 vs 0.155 | 6 | 0.191 | 0.222 |
| 4 | 0.410 | 4 cats | 0.134 vs 0.176 | 6 | 0.163 | 0.217 |
| 5 | 0.759 | 6 cats | 0.123 vs 0.230 | 6 | 0.144 | 0.162 |
| 6 | 0.583 | 6 cats | 0.202 vs 0.329 | 6 | 0.281 | 0.297 |
| 7 | 0.619 | 8 cats | 0.161 vs 0.264 | 6 | 0.280 | 0.279 |
| 8 | 0.594 | 2 cats | 0.277 vs 0.452 | 6 | 0.420 | 0.322 |
| 9 | 0.280 | 4 cats | 0.043 vs 0.206 | 6 | 0.187 | 0.237 |

Switch rule (D-RG-1, pre-committed 2026-10-27): the real-games forecast replaces the flat one only after a lower Brier over at least 4 consecutive graded weeks, on the owner's word. D-RG-1 met over weeks 3-6 (validation report 2026-12-10); switched on the owner's word 2026-12-10 ("Switch now"). Your P(win) is on real games from the first week whose ledger row says method "real games"; the flat forecast is kept beside it as a shadow.

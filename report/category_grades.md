# Category grades — every matchup's pre-week category forecast against the finals

Each recorded chance that a team wins a category, scored on the week's final line (`scripts/category_grade.py`; rebuilt from the forecast records and `data/weeks` on every run). Brier: 0 is perfect, 0.25 is a coin flip. Favourite right: of the forecasts that favoured a side in an untied category, how many that side won, beside the mean chance the kit gave it.

| category | flat: n | Brier | favourite right | stated | real games: n | Brier | favourite right | stated |
|---|---|---|---|---|---|---|---|---|
| FG% | 42 | 0.229 | 28 of 42 | 0.66 | 42 | 0.230 | 28 of 42 | 0.66 |
| FT% | 42 | 0.186 | 29 of 42 | 0.68 | 42 | 0.183 | 28 of 42 | 0.68 |
| 3PTM | 42 | 0.228 | 26 of 41 | 0.73 | 42 | 0.225 | 27 of 41 | 0.76 |
| PTS | 42 | 0.236 | 24 of 42 | 0.62 | 42 | 0.221 | 22 of 42 | 0.66 |
| REB | 42 | 0.215 | 29 of 42 | 0.66 | 42 | 0.216 | 30 of 42 | 0.66 |
| AST | 42 | 0.197 | 29 of 42 | 0.69 | 42 | 0.176 | 32 of 42 | 0.67 |
| ST | 42 | 0.212 | 28 of 41 | 0.64 | 42 | 0.234 | 25 of 41 | 0.66 |
| BLK | 42 | 0.205 | 26 of 39 | 0.67 | 42 | 0.197 | 26 of 39 | 0.69 |
| TO | 42 | 0.230 | 27 of 42 | 0.63 | 42 | 0.217 | 26 of 42 | 0.64 |
| **all** | 378 | 0.215 | 246 of 373 | 0.66 | 378 | 0.211 | 244 of 373 | 0.68 |

flat: weeks 3, 4, 5, 6, 7, 8, 9.
real games: weeks 3, 4, 5, 6, 7, 8, 9.

Small samples: one week is 54 forecasts, 6 per category. Read a category as weak only when it stays above the coin flip over several weeks.

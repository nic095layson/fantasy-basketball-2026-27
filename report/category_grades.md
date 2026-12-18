# Category grades — every matchup's pre-week category forecast against the finals

Each recorded chance that a team wins a category, scored on the week's final line (`scripts/category_grade.py`; rebuilt from the forecast records and `data/weeks` on every run). Brier: 0 is perfect, 0.25 is a coin flip. Favourite right: of the forecasts that favoured a side in an untied category, how many that side won, beside the mean chance the kit gave it.

| category | flat: n | Brier | favourite right | stated | real games: n | Brier | favourite right | stated |
|---|---|---|---|---|---|---|---|---|
| FG% | 30 | 0.221 | 22 of 30 | 0.66 | 30 | 0.222 | 22 of 30 | 0.66 |
| FT% | 30 | 0.176 | 20 of 30 | 0.69 | 30 | 0.173 | 20 of 30 | 0.68 |
| 3PTM | 30 | 0.214 | 20 of 29 | 0.76 | 30 | 0.202 | 21 of 29 | 0.78 |
| PTS | 30 | 0.223 | 20 of 30 | 0.65 | 30 | 0.196 | 18 of 30 | 0.67 |
| REB | 30 | 0.212 | 21 of 30 | 0.68 | 30 | 0.205 | 23 of 30 | 0.67 |
| AST | 30 | 0.218 | 18 of 30 | 0.68 | 30 | 0.195 | 22 of 30 | 0.66 |
| ST | 30 | 0.195 | 22 of 29 | 0.65 | 30 | 0.214 | 19 of 29 | 0.67 |
| BLK | 30 | 0.224 | 18 of 28 | 0.67 | 30 | 0.202 | 19 of 28 | 0.69 |
| TO | 30 | 0.232 | 19 of 30 | 0.63 | 30 | 0.223 | 17 of 30 | 0.64 |
| **all** | 270 | 0.213 | 180 of 266 | 0.67 | 270 | 0.204 | 181 of 266 | 0.68 |

flat: weeks 3, 4, 5, 6, 7.
real games: weeks 3, 4, 5, 6, 7.

Small samples: one week is 54 forecasts, 6 per category. Read a category as weak only when it stays above the coin flip over several weeks.

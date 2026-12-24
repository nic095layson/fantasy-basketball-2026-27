# Category grades — every matchup's pre-week category forecast against the finals

Each recorded chance that a team wins a category, scored on the week's final line (`scripts/category_grade.py`; rebuilt from the forecast records and `data/weeks` on every run). Brier: 0 is perfect, 0.25 is a coin flip. Favourite right: of the forecasts that favoured a side in an untied category, how many that side won, beside the mean chance the kit gave it.

| category | flat: n | Brier | favourite right | stated | real games: n | Brier | favourite right | stated |
|---|---|---|---|---|---|---|---|---|
| FG% | 36 | 0.227 | 24 of 36 | 0.66 | 36 | 0.229 | 24 of 36 | 0.66 |
| FT% | 36 | 0.183 | 25 of 36 | 0.67 | 36 | 0.181 | 24 of 36 | 0.67 |
| 3PTM | 36 | 0.231 | 22 of 35 | 0.74 | 36 | 0.231 | 23 of 35 | 0.77 |
| PTS | 36 | 0.234 | 21 of 36 | 0.63 | 36 | 0.226 | 18 of 36 | 0.66 |
| REB | 36 | 0.213 | 25 of 36 | 0.66 | 36 | 0.219 | 26 of 36 | 0.67 |
| AST | 36 | 0.199 | 24 of 36 | 0.69 | 36 | 0.180 | 27 of 36 | 0.67 |
| ST | 36 | 0.218 | 24 of 35 | 0.64 | 36 | 0.246 | 20 of 35 | 0.66 |
| BLK | 36 | 0.220 | 22 of 34 | 0.67 | 36 | 0.204 | 23 of 34 | 0.70 |
| TO | 36 | 0.228 | 22 of 36 | 0.63 | 36 | 0.214 | 21 of 36 | 0.64 |
| **all** | 324 | 0.217 | 209 of 320 | 0.67 | 324 | 0.214 | 206 of 320 | 0.68 |

flat: weeks 3, 4, 5, 6, 7, 8.
real games: weeks 3, 4, 5, 6, 7, 8.

Small samples: one week is 54 forecasts, 6 per category. Read a category as weak only when it stays above the coin flip over several weeks.

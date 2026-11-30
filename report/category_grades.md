# Category grades — every matchup's pre-week category forecast against the finals

Each recorded chance that a team wins a category, scored on the week's final line (`scripts/category_grade.py`; rebuilt from the forecast records and `data/weeks` on every run). Brier: 0 is perfect, 0.25 is a coin flip. Favourite right: of the forecasts that favoured a side in an untied category, how many that side won, beside the mean chance the kit gave it.

| category | flat: n | Brier | favourite right | stated | real games: n | Brier | favourite right | stated |
|---|---|---|---|---|---|---|---|---|
| FG% | 24 | 0.240 | 17 of 24 | 0.65 | 24 | 0.239 | 17 of 24 | 0.65 |
| FT% | 24 | 0.177 | 15 of 24 | 0.69 | 24 | 0.174 | 15 of 24 | 0.68 |
| 3PTM | 24 | 0.207 | 17 of 23 | 0.76 | 24 | 0.187 | 18 of 23 | 0.80 |
| PTS | 24 | 0.220 | 17 of 24 | 0.65 | 24 | 0.183 | 15 of 24 | 0.68 |
| REB | 24 | 0.213 | 16 of 24 | 0.68 | 24 | 0.193 | 19 of 24 | 0.67 |
| AST | 24 | 0.221 | 14 of 24 | 0.68 | 24 | 0.192 | 17 of 24 | 0.67 |
| ST | 24 | 0.201 | 19 of 24 | 0.66 | 24 | 0.225 | 16 of 24 | 0.68 |
| BLK | 24 | 0.244 | 16 of 24 | 0.68 | 24 | 0.220 | 16 of 24 | 0.70 |
| TO | 24 | 0.243 | 14 of 24 | 0.64 | 24 | 0.228 | 13 of 24 | 0.66 |
| **all** | 216 | 0.218 | 145 of 215 | 0.68 | 216 | 0.204 | 146 of 215 | 0.69 |

flat: weeks 3, 4, 5, 6.
real games: weeks 3, 4, 5, 6.

Small samples: one week is 54 forecasts, 6 per category. Read a category as weak only when it stays above the coin flip over several weeks.

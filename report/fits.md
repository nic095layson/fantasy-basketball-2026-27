# Fits of the hand-set constants — proposals only

Each Monday the finished weeks are fitted (`scripts/fit_constants.py`); a record is never rewritten. A proposal needs 4 finished weeks. Nothing here changes the engine or the registry: the owner decides any swap.

## TEAM_WEEK_SHOCK (shared weekly games swing)

| through week | weeks | team-weeks | live | measured | SE | status |
|---|---|---|---|---|---|---|
| 1 | 1 | 12 | 0.06 | no shock detectable at this sample (excess variance 0.00438 ± 0.00226, not 2 SE clear of 0) | – | too few weeks to propose (1 of 4) |
| 2 | 1,2 | 24 | 0.06 | 0.0973 | 0.0134 | too few weeks to propose (2 of 4) |
| 3 | 1,2,3 | 36 | 0.06 | 0.1117 | 0.0153 | too few weeks to propose (3 of 4) |
| 4 | 1,2,3,4 | 48 | 0.06 | 0.1069 | 0.0132 | proposal |
| 5 | 1,2,3,4,5 | 60 | 0.11 | 0.1166 | 0.0134 | proposal |
| 6 | 1,2,3,4,5,6 | 72 | 0.11 | 0.1232 | 0.0111 | proposal |
| 7 | 1,2,3,4,5,6,7 | 84 | 0.11 | 0.2319 | 0.0226 | proposal |
| 8 | 1,2,3,4,5,6,7,8 | 96 | 0.11 | 0.2202 | 0.0207 | proposal |
| 9 | 1,2,3,4,5,6,7,8,9 | 108 | 0.11 | 0.1229 | 0.0105 | proposal |

## weekly_availability (share of team games played, by assumed tier)

| through week | tier (live) | measured | SE | n | live within 2 SE |
|---|---|---|---|---|---|
| 1 | 0.00 | 0.000 | 0.000 | 22 | yes |
| 1 | 0.75 | 0.573 | 0.050 | 96 | no |
| 1 | 0.79 | 0.800 | 0.179 | 5 | yes |
| 1 | 0.88 | 0.828 | 0.013 | 809 | no |
| 2 | 0.00 | 0.000 | 0.000 | 48 | yes |
| 2 | 0.75 | 0.551 | 0.035 | 207 | no |
| 2 | 0.79 | 0.909 | 0.087 | 11 | yes |
| 2 | 0.88 | 0.809 | 0.009 | 1727 | no |
| 3 | 0.00 | 0.039 | 0.022 | 77 | yes |
| 3 | 0.75 | 0.561 | 0.027 | 326 | no |
| 3 | 0.79 | 0.895 | 0.070 | 19 | yes |
| 3 | 0.88 | 0.793 | 0.008 | 2736 | no |
| 4 | 0.00 | 0.058 | 0.023 | 103 | no |
| 4 | 0.75 | 0.559 | 0.024 | 438 | no |
| 4 | 0.79 | 0.885 | 0.063 | 26 | yes |
| 4 | 0.88 | 0.779 | 0.007 | 3694 | no |
| 5 | 0.00 | 0.068 | 0.022 | 132 | no |
| 5 | 0.65 | 0.555 | 0.021 | 553 | no |
| 5 | 0.79 | 0.909 | 0.050 | 33 | no |
| 5 | 0.80 | 0.770 | 0.006 | 4646 | no |
| 6 | 0.00 | 0.094 | 0.023 | 159 | no |
| 6 | 0.65 | 0.561 | 0.019 | 658 | no |
| 6 | 0.79 | 0.846 | 0.058 | 39 | yes |
| 6 | 0.80 | 0.765 | 0.006 | 5544 | no |
| 7 | 0.00 | 0.128 | 0.024 | 196 | no |
| 7 | 0.65 | 0.588 | 0.017 | 822 | no |
| 7 | 0.79 | 0.771 | 0.061 | 48 | yes |
| 7 | 0.80 | 0.754 | 0.005 | 6932 | no |
| 8 | 0.00 | 0.142 | 0.023 | 225 | no |
| 8 | 0.65 | 0.597 | 0.016 | 941 | no |
| 8 | 0.79 | 0.691 | 0.062 | 55 | yes |
| 8 | 0.80 | 0.749 | 0.005 | 7967 | no |
| 9 | 0.00 | 0.150 | 0.022 | 254 | no |
| 9 | 0.65 | 0.598 | 0.015 | 1050 | no |
| 9 | 0.79 | 0.613 | 0.062 | 62 | no |
| 9 | 0.80 | 0.745 | 0.005 | 8968 | no |

## board comparison (realized ratio to healthy, beside each instrument's discount)

| through week | tier | measured | SE | n | deck board | simulator | kit board | within 2 SE (deck / sim / kit) |
|---|---|---|---|---|---|---|---|---|
| 2 | mild | 1.124 | 0.108 | 11 | 0.85 | 0.898 | 0.825 | no / no / no |
| 2 | risk | 0.681 | 0.043 | 207 | 0.78 | 0.852 | 0.904 | no / no / no |
| 3 | mild | 1.128 | 0.089 | 19 | 0.85 | 0.898 | 0.825 | no / no / no |
| 3 | risk | 0.707 | 0.035 | 326 | 0.78 | 0.852 | 0.904 | no / no / no |
| 4 | mild | 1.136 | 0.081 | 26 | 0.85 | 0.898 | 0.825 | no / no / no |
| 4 | risk | 0.718 | 0.031 | 438 | 0.78 | 0.852 | 0.904 | yes / no / no |
| 5 | mild | 1.181 | 0.066 | 33 | 0.85 | 0.988 | 0.825 | no / no / no |
| 5 | risk | 0.721 | 0.028 | 553 | 0.78 | 0.812 | 0.904 | no / no / no |
| 6 | mild | 1.106 | 0.076 | 39 | 0.85 | 0.988 | 0.825 | no / yes / no |
| 6 | risk | 0.733 | 0.026 | 658 | 0.78 | 0.812 | 0.904 | yes / no / no |
| 7 | mild | 1.022 | 0.081 | 48 | 0.85 | 0.988 | 0.825 | no / yes / no |
| 7 | risk | 0.779 | 0.023 | 822 | 0.78 | 0.812 | 0.904 | yes / yes / no |
| 8 | mild | 0.922 | 0.083 | 55 | 0.85 | 0.988 | 0.825 | yes / yes / yes |
| 8 | risk | 0.797 | 0.022 | 941 | 0.78 | 0.812 | 0.904 | yes / yes / no |
| 9 | mild | 0.823 | 0.083 | 62 | 0.85 | 0.988 | 0.825 | yes / yes / yes |
| 9 | risk | 0.803 | 0.021 | 1050 | 0.78 | 0.812 | 0.904 | yes / yes / no |

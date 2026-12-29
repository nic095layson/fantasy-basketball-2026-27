# Season sweep and title odds on the active-spot settings (2026-12-28, for Monday 2027-01-04)

**Why it exists.** Deck pull request 148 sets the simulator's availability from players in active roster spots: healthy
0.75 -> 0.89, injury risk 0.59 -> 0.78, minor knock 0.64 kept (`OPEN.md` D-AV-2). This is what those settings do to the
owner's odds, and how far each hand-set number can move them. A first version on 0.85 / 0.77 was withdrawn on 2026-12-29:
its count missed eleven players' games (after-report 2026-12-28-january-fixes, §2).

| Input | Value |
|---|---|
| rosters, season lines, schedule | the 2026-12-28 morning's, with week 9 counted; byte for byte `../redteam-2026-12-28-season-real/` |
| engine | deck 8a69c60 (pull request 148) |
| title odds | 10,000 seasons x 16 seeds (2026-2041), sampling error 0.1 |
| sweep | 6,000 seasons x 2 seeds, sampling error 0.54; baseline within 3 SE of its 10,000-season reference on both seeds |

**The settings, like for like** (`title_ab.json`):

| Healthy / injury risk / minor knock | Title | Reach the final |
|---|---|---|
| 0.75 / 0.59 / 0.64 (live) | 20.9% | 36.3% |
| **0.89 / 0.78 / 0.64 (this change)** | **16.8%** | **31.0%** |
| 0.89 / 0.78 / 0.82 (the owner's October rule for minor knock) | 20.1% | 35.0% |

The owner stays first of 12 on all three; Cade n em is next at 15.9% on the new settings. The gap between the last two rows
is Kyrie Irving, the owner's only player in the minor-knock group.

Where the four points come from (`title_ab.json`, `walk`: 8 seeds, sampling error 0.2; title / final): everyone up by the same
ratio 20.9 / 36.6; then injury risk at its measured share 19.0 / 33.7; then minor knock kept at 0.64, 16.8 / 31.0.

**What else moves the owner's title share** (`sweep.json`, points; each band is one setting moved, the rest held):

| Constant | Size | Shifts |
|---|---|---|
| `weekly_availability` | SENSITIVE | +1.9 (risk at its 95% low 0.73) / -0.9 (risk at its 95% high 0.83) / -0.2 (healthy 0.87) / +0.6 (healthy 0.91) |
| `TEAM_WEEK_SHOCK` | SENSITIVE (was FRAGILE) | +1.6 (no shared shock) / +0.7 (the old 0.06) / -0.6 (0.13) |
| `PCT_MIX_INFL` | SENSITIVE | +0.8 (binomial floor only) / -1.4 (1.30) |
| `GAMES_PER_WEEK`, `BENCH_WEIGHT` | ROBUST | under 1 |

No swept constant is FRAGILE (2 points or more) on these settings. The minor-knock value, which the sweep does not move, is: +3.3
points at 0.82, -2.9 at 0.48. Headline: 16.8 +/- 0.1 (sampling), 14.0 to 20.1 over the bands above.

**If the shares are read 0 to 8 weeks past each Sunday** instead of the next week (`../january-fixes-2026-12-28/ahead.json`;
`title_ab.json`, `ahead`: 8 seeds, sampling error 0.1):

| Healthy / injury risk / minor knock | Title | Reach the final | What it is |
|---|---|---|---|
| 0.89 / 0.76 / 0.64 | 17.3% | 31.7% | injury risk at its nine-distance ratio to healthy |
| 0.89 / 0.78 / 0.48 | 14.0% | 27.5% | the same for minor knock: both players were out in December |
| 0.846 / 0.718 / 0.64 | 17.9% | 32.6% | plain averages, as if no manager replaced a lost player; team output says they do |

A share is comparable with another only on the same settings (`RULES.md` rule 12): the page will drop by about four points on
2027-01-05 without anything happening to the team.

**Since added to Monday's set** (owner 2026-12-29, D-NK-1): the simulator counted Jusuf Nurkic (ROOKS FTW) as never playing, because
his preseason tag still said "recovery". With him in the injury-risk group the owner's title share is 15.3% and the final 29.0%:
`../redteam-2026-12-29-nurkic-tag/`, which carries the headline. The figures on this page are the settings alone. (`title_ab.json`,
`nurkic`, is the 8-seed estimate the owner decided on: 15.4% and 29.1%.)

Made by the main session, 2026-12-28 and 29, session model A:
`python3 scripts/redteam/sweep.py --season league_state.json pool_season.csv --real-schedule league_schedule.json --out sweep.json`
(run from the kit, the three files here) and `../redteam-2026-12-28-mild64/title_ab.py <checkout> 10000 <seed> [patch]`.

# Season sweep and title odds on the active-spot settings (2026-12-28, for Monday 2027-01-04)

**Why it exists.** Deck pull request 148 sets the simulator's availability from players in active roster spots: healthy
0.75 -> 0.85, injury risk 0.59 -> 0.77, minor knock 0.64 kept (`OPEN.md` D-AV-2). This is what those settings do to the
owner's odds, and how far each hand-set number can move them.

| Input | Value |
|---|---|
| rosters, season lines, schedule | the 2026-12-28 morning's, with week 9 counted; byte for byte `../redteam-2026-12-28-season-real/` |
| engine | deck 56be768 (pull request 148; values set in 440697f) |
| title odds | 10,000 seasons x 16 seeds (2026-2041), sampling error 0.1 |
| sweep | 6,000 seasons x 2 seeds, sampling error 0.54; baseline within 3 SE of its 10,000-season reference on both seeds |

**The settings, like for like** (`title_ab.json`):

| Healthy / injury risk / minor knock | Title | Reach the final |
|---|---|---|
| 0.75 / 0.59 / 0.64 (live) | 20.9% | 36.3% |
| **0.85 / 0.77 / 0.64 (this change)** | **16.7%** | **30.9%** |
| 0.85 / 0.77 / 0.80 (the owner's October rule for minor knock) | 19.7% | 34.4% |

The owner stays first of 12 on all three; Cade n em is next at 15.1% on the new settings. The gap between the last two rows
is Kyrie Irving, the owner's only player in the minor-knock group.

Where the four points come from (`title_ab.json`, `walk`: 8 seeds, sampling error 0.2; title / final): everyone up by the same
ratio 20.7 / 36.2; then injury risk at its measured share 18.2 / 32.7; then minor knock kept at 0.64, 16.7 / 30.9.

**What else moves the owner's title share** (`sweep.json`, points; each band is one setting moved, the rest held):

| Constant | Size | Shifts |
|---|---|---|
| `weekly_availability` | SENSITIVE | +1.3 (risk at its 95% low 0.70) / -1.1 (risk at its 95% high 0.82) / -0.4 (healthy 0.81) / +0.4 (healthy 0.88) |
| `TEAM_WEEK_SHOCK` | SENSITIVE (was FRAGILE) | +1.1 (no shared shock) / +0.7 (the old 0.06) / -0.1 (0.13) |
| `PCT_MIX_INFL`, `GAMES_PER_WEEK`, `BENCH_WEIGHT` | ROBUST | under 1 |

No swept constant is FRAGILE (2 points or more) on these settings. The minor-knock value, which the sweep does not move, is: +3.0
points at 0.80, -2.7 at 0.48. Headline: 16.7 +/- 0.1 (sampling), 14.0 to 19.7 over the bands above.

**If the shares are read 0 to 8 weeks past each Sunday** instead of the next week (`../january-fixes-2026-12-28/ahead.json`;
`title_ab.json`, `ahead`: 8 seeds, sampling error 0.1):

| Healthy / injury risk / minor knock | Title | Reach the final | What it is |
|---|---|---|---|
| 0.85 / 0.75 / 0.64 | 17.2% | 31.6% | injury risk at its nine-distance ratio to healthy |
| 0.85 / 0.77 / 0.48 | 14.0% | 27.5% | the same for minor knock: both players were out in December |
| 0.785 / 0.695 / 0.64 | 18.1% | 32.7% | plain averages, as if no manager replaced a lost player; team output says they do |

A share is comparable with another only on the same settings (`RULES.md` rule 12): the page will drop by about four points on
2027-01-05 without anything happening to the team.

Made by the main session, 2026-12-28, session model A:
`python3 scripts/redteam/sweep.py --season league_state.json pool_season.csv --real-schedule league_schedule.json --out sweep.json`
(run from the kit, the three files here) and `../redteam-2026-12-28-mild64/title_ab.py <checkout> 10000 <seed> [patch]`.

# Notes and clubs corrected, and a daily warning (2026-12-29, for Monday 2027-01-04)

**Why it exists.** The player pool's notes and NBA clubs were typed by hand in October, and nothing read them again. The integrity
check of 2026-12-29 found three more players noted as never playing who were playing (the first, Jusuf Nurkic, was corrected the
night before, D-NK-1), five unsigned players counted as playing, and eleven on an old club, with a twelfth on the Board alone. The
owner's pick the same day ("1", fix plus warning, D-FC-1) corrects them and adds a check that names the next ones.

## What was wrong and what it is now

| Player | The tool said | Now | Two sources (`data/source/notes-clubs-2026-12-29/`) |
|---|---|---|---|
| Donte DiVincenzo | never plays | injury risk | ESPN and Basketball-Reference: 2 games, 12-25 (24 minutes) and 12-28 (21) |
| Max Strus | never plays | injury risk | the same two: 25 games since 11-02 |
| Cam Thomas | never plays, no club | healthy, UTA | signed 11-30 (Basketball-Reference); 12 games since 12-01 on both |
| John Konchar, Bruce Brown, Ochai Agbaji, Jeremy Sochan, Tony Bradley | playing | unsigned | on none of ESPN's 30 rosters; waived (Basketball-Reference) |
| Poole, Murphy III, Mann, Gordon, Dunn | the club before their trade | BKN, BKN, NOP, LAC, DEN | ESPN's trade items of 12-11 and 12-17; ESPN's rosters; box scores |
| Kevin Porter Jr., Trent Jr., Vincent, Knecht, Broome | the club before they were waived, or none | ORL, POR, SAC, NYK, MIN | Basketball-Reference's signings; ESPN's rosters; box scores |
| Michael Porter Jr. | BKN on the Board, NOP elsewhere | NOP in both | the team-changes ledger had it; the Board's file spells him without the period |

- The corrections stand in `data/tag_overrides.csv` and the new `data/club_overrides.csv`, one row each with its receipt. The
  October files are not edited.
- A corrected note now also reaches the Board. Nurkic's, built the night before, had not: the Board leaves out a player with 25
  games or fewer, and nothing raised his 25. He, DiVincenzo and Strus now carry 60, the usual number of their group, Cam Thomas 68.
- **Two counts:** the Cup final of 12-11 no longer counts in the draft check, the decision grades and the Monday settings fit (its
  shared-shock estimate moves from 0.1300 to 0.1308, error 0.011). Bennett Stirtz's games before he joined the pool
  now count in his line (9.6 to 10.5 points); so do two of Mo Bamba's and Trevon Brazile's.

## The daily warning on the past (`replay.py`, `replay.json`)

The check ran over all 73 saved mornings, 2026-10-17 to 12-29, each on its own files and with none of the corrections above.

| It names | When | Who, and from which morning |
|---|---|---|
| a "never plays" player who played | in the last 7 days | Strus 11-03, Nurkic 11-28, Cam Thomas 12-02, DiVincenzo 12-26; nobody else |
| a club that is not the one he last played for | his latest game | 13 players, each from the morning after his first game for the new club; nobody else |
| a player counted on who is not playing | no game in 30 days, his club played 10 or more, not on ESPN's list in 7 days | 11 players, all out of the league or out of a rotation |

- **The windows hardly matter.** The first line gives the same four names and first mornings at 3, 5, 10 and 14 days. The third gives
  9 names at 21 days, 12 at 25 and 9 at 40; 12, 12 and 11 at 6, 8 and 12 club games.
- As first built the third line also named six players just back from an injury (Ingram, Strawther, Raynaud, Schroder, Bronny James,
  Kawhi Leonard). It now reads ESPN's list back over 7 days, and none of them is named.
- On the corrected files of 2026-12-29 it names nobody.
- It would have raised false alarms on the All-Star games, which ESPN files as regular season under made-up teams (STARS, WORLD).
  A team the season schedule does not list is now no club to it, and since the same evening no part of the kit counts those
  games (next section).
- ESPN's feed was not saved before 2026-10-28, so the third line starts there.

## Title odds: unchanged (`title_ab.json`)

| Owner's team, Monday's full set, 12-28 rosters | Title | Final |
|---|---|---|
| before these corrections | 15.27% | 29.04% |
| after | 15.28% | 29.06% |
| change on the same 16 seeds | +0.02 +/- 0.02 | +0.01 +/- 0.02 |

10,000 seasons a seed, sampling error 0.1; the structural band of `../redteam-2026-12-29-nurkic-tag/` (12.6 to 18.4, minor knock
FRAGILE) stands. Of the players whose note or line changed, only Stirtz is on a roster (seat 1). Murphy III and Gordon are rostered
too, but only their club changed, and the simulator gives every NBA club 3.5 games a week, so a corrected club does not reach it. It
does reach the week card, the Sunday forecast and the pickup lists.

## What the pickup list will say about DiVincenzo (`divincenzo.py`, `divincenzo.json`)

With his note corrected and Monday's settings, the tool puts him first on 2026-12-29's inputs (for Derik Queen). It forecasts 27 of
his 30 October minutes for his points, rebounds and assists, and keeps his threes, steals and blocks at October's rate. He plays
21 to 24.

| Minutes a game | DiVincenzo for Queen | Place on the list |
|---|---|---|
| as the tool has him | +0.05 | 1 |
| 22.5 (as now) | -0.06 | 27 |
| 25 | -0.02 | 4 |
| 27 | +0.01 | 4 |
| 28.5 | +0.04 | 1 |
| 30.4 (his October line) | +0.07 | 1 |

Categories a week, held all season. He is worth the spot from about 27 minutes a game.

## The All-Star games, found on the way and fixed the same day (D-ASG-1; `allstar.py`, `allstar.json`)

ESPN files the All-Star games as regular season, as it does the Cup final, and `scripts/box_pull.py` took its word. The kit's
schedule has no games from 2027-02-19 to 02-24. Owner, 2026-12-29: "Yes proceed with the fixes". `box_pull._season_type` now
files them as "all_star" when ESPN's competition type is ALLSTAR or the game's note says All-Star. Everything that counts a
season's or a week's games takes type 2 only, so the box scores stay on file and count nowhere.

| Check | Before | After |
|---|---|---|
| The box scores of 2026-02-15 put into this season as one more day: points forecasts that move the next morning | 25 players, by -17% on average (Kevin Durant 22.3 to 18.3, Kawhi Leonard 22.8 to 18.2) | nobody; all 383 lines the same in every column |
| The 11 All-Star games of 2021 to 2026 | regular season | All-Star, all 11 |
| Every other game ESPN files as regular season, 2025-26 and this season's schedule through February (2,146) | 2,144 regular, 2 Cup finals | the same |
| The 5 AM run after an All-Star Sunday, beside the same run after a day without games | not run | 21 steps PASS each, the same 31 files but for times and hashes |

- Each of the 11 carries both signs, through four formats, and either one is enough.
- **If ESPN drops both signs next February** the games would count again. The morning's box pull would then name them on a line of
  its own ("SCHEDULE CHECK: not on the schedule file: STARS at STRIPES", seen on the old code with the games of 2026-02-15);
  the run watch would not raise its alert, because the schedule lists no game that day.

## Not covered

- The warning reads what the tool holds: the notes and clubs of the players in the pool. It does not judge a line's minutes, and
  it does not see a trade before the player's first game for the new club.
- 7, 30 and 10 are hand-set and registered (`scripts/redteam/constants_registry.json`, uncalibrated, D-FC-1).

Made by the main session, 2026-12-29, session model A.

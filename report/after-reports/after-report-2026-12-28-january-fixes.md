# After-report 2026-12-28: the January fixes (two settings, three guards, one score, old notes and clubs, one daily warning, the All-Star games), for Monday 2027-01-04

Pull window: 2026-12-28 → 2026-12-29 (ESPN's injury feed and scoreboard, read in a scratch copy for the rehearsals and not
committed; three pages on Jusuf Nurkic, fetched 2026-12-29 03:44Z to 03:45Z, committed in `data/source/nurkic-2026-12-29/`; 44
pages, ESPN's 30 rosters among them, on eighteen players' notes and clubs, fetched 17:25Z to 17:33Z, committed as extracts in
`data/source/notes-clubs-2026-12-29/`; ESPN's scoreboards of the last six All-Star Sundays and of twelve months, 23:19Z and 23:24Z, by
hash in `notes-clubs-2026-12-29/allstar.json`). Kit main 57162b7f, deck main b61863f4, season/daily cc78202c, 7020b226 for the additions
of 2026-12-29's afternoon and 7e6dc134 for that evening's.

Runner impact: code-only. Neither stored prompt changes. From 2027-01-05 the 5 AM page shows a lower title share on the new
settings; a box-score day short of a game prints a SCHEDULE CHECK line and raises the run's alert; the 3 PM run writes
`data/status/tips_<date>_pm.json`, which its commit step already covers. From 2027-01-11 Monday's grading writes weeks 1-10 a
second time, recounted, inside week 11's row of `report/accuracy.json`. The 5 AM run gains one step, "fact check" (it cannot stop the
run), and one file, `data/season/fact_check_<date>.json`, which its commit step already covers. What it names stands at the end of
the waiver scan's status line, a line the 5 AM prompt already tells the run to quote (both stored prompts read 2026-12-29).

Pool rows touched: none

(No projection file changes. Notes move through `data/tag_overrides.csv` and clubs through the new `data/club_overrides.csv`, which
the season lines read.)

**Request (owner, 2026-12-28, typed "1"):** option 1 of the Runner-and-main report: "Fix for Monday, January 4. One pull
request covers both settings and the three gaps, and you merge it after Monday's grading. Week 10 stays on one set of rules."
It takes two linked pull requests, because the settings live in the deck repository: deck #148 merges first, then this one.

**Added (owner, 2026-12-29, typed "Yes add both and provide after report"):** Nurkic's tag (D-NK-1) and the fix to Monday's
projection score (D-SP-1). Both were found while building the first five and left for the owner to decide.

**Added (owner, 2026-12-29, typed "1" to the integrity report):** "Fix plus warning. I correct the notes, clubs, Cup game and Stirtz
in Monday's set, and log my mistakes. Each morning run then names any note or club that disagrees with the box scores." (D-FC-1;
the warning is new and was okayed under the feature freeze of 2026-12-21.)

**Added (owner, 2026-12-29, typed "Yes proceed with the fixes"):** the All-Star games out of the season averages, with Monday's set
(D-ASG-1).

**Method, stated to the owner before the build (22:56Z):** availability is the share of his club's games played by a player in
an active roster spot, weeks 1-9 (the Sunday snapshots with the box scores). Return rates use every morning file from
2026-10-21 to 12-27: each later game of the same fantasy week on or after ESPN's date, by that morning's letter. Past mornings
are replayed on their own committed inputs. A fix that makes past forecasts worse comes out. For the two additions, stated
on 2026-12-29 before the first write: Nurkic moves to injury risk on two outlets' game logs; the score counts a player's games
under every spelling, keeps its 2-games minimum, and recounts weeks 1-10 beside the old rows without rewriting them. For D-FC-1, stated
at 17:37Z: a note or club changes only on two sources; the warning looks for games in the last 7 days, for 30 days without a game and
for 10 or more club games, and is replayed on the saved mornings.

**Headline.** On the 12-28 rosters the owner's title share reads **15.3%** and the chance to reach the final **29.1%** with
Monday's full set, against 20.9% and 36.3% on the live page's settings. The owner's team did not change. The settings take the
title share to 16.8%: about half of that because injury-risk players play nearly as often as healthy ones, about half because Kyrie
Irving stays at 0.64 while everyone else moves up (§4). Nurkic's tag takes it to 15.3%, because since his return on 2026-11-27 the
simulation had ROOKS FTW one man short (5.4% -> 14.2%). The other corrected notes and clubs do not move it (+0.02).
**The lead is thin:** the owner is first of 12, but Cade n em (14.7%), ROOKS (14.2%) and Podz (13.1%) are within about two points,
and the order changes inside the bands of §4. In weeks 1-9 teams produced 1.00 times what the new settings give them, against 1.20
times on the live ones, and the week card's forecasts improve on past mornings (category miss score 0.145 -> 0.131).

**Corrected before the merge (2026-12-29).** The first version of the two settings, 0.85 and 0.77, was wrong. The count behind
it looked players up by the exact spelling of their names, and the box scores spell eleven of them another way (§2). The
right values are 0.89 and 0.78. Everything below was rerun on them.

## 1. What changes

| Piece | Before | After |
|---|---|---|
| Title odds: healthy player's share of games | 0.75, from every player in the preseason pool | **0.89**, from players in active roster spots |
| Title odds: injury-risk player | 0.59, the same | **0.78** |
| Title odds: minor knock (Irving, Lillard) | 0.64 | 0.64 (measured 0.636); kept on the owner's card of 2026-12-29, §8 |
| A listed player from ESPN's return date on | counted in every game | counted at 40% (Out, Doubtful), 65% (Questionable), 87% (Probable) |
| Sunday's next-week forecast, a player listed Out | every game from ESPN's date | 40% of them |
| A saved box-score day short of a game | saved as complete, nothing said | named, and the run's alert goes up; none saved is a FAIL |
| ESPN's file with blank return dates | read as normal | a warning when fewer than 80% of rows carry a date |
| 3 PM page, a game already started | could name a pickup or lineup move in it | reads ESPN's tip times and leaves it out; says so if they can't be read |
| Monday's grade of the settings | every preseason player | players in active roster spots, counted under every spelling, from week 11 (2027-01-11) |
| Jusuf Nurkic (ROOKS FTW) in the title odds | never plays, on an October tag | **injury risk**, like everyone else in that group |
| Monday's score of our projections, and its whole-pool share of games | left out 8 to 11 players a week whose names the box scores spell another way | counts them from week 11; weeks 1-10 recounted beside the old rows |
| DiVincenzo, Strus, Cam Thomas (free agents) | never play, so no list named them | injury risk, injury risk, healthy |
| Five unsigned players | counted as playing | set aside |
| Eleven players' NBA club (a twelfth on the Board alone) | the club of October | the club they play for, so the game counts are right |
| The Board, for a player whose note is corrected | still left him out | shows him at the usual games count of his new group |
| The Cup final of 12-11 in the draft check, the decision grades and the settings fit | counted as a regular game | left out |
| Bennett Stirtz's games before his pool row | left out of his line | counted: 10.5 points, was 9.6 |
| The All-Star games (break of 2027-02-19 to 02-24), which ESPN files as regular season | would count: 25 stars' points forecasts down 17% on average | on file, counted nowhere |
| **A note or club that the box scores contradict** | nothing said | named each morning in the brief, on the Today tab and in the run's message |

## 2. The measurements (EVIDENCE: `january-fixes-2026-12-28/`, made by `evidence.py` from the saved records)

| Share of club games played | Share | 95%, by player | Games | Players |
|---|---|---|---|---|
| Healthy, active spot (`active_share.json`) | 0.894 | 0.87 to 0.91 | 4,330 | 190 |
| Injury risk, active spot | 0.783 | 0.73 to 0.83 | 437 | 22 |
| Minor knock, active spot | 0.636 | two players | 55 | 2 |
| From ESPN's date on, listed Out or Doubtful (`return_rate.json`) | 0.400 | 0.34 to 0.48 | 1,324 | 135 |
| From ESPN's date on, Questionable | 0.653 | 0.59 to 0.72 | 828 | 137 |
| From ESPN's date on, Probable | 0.867 | 0.78 to 0.94 | 105 | 43 |

**The counting fault.** The box pull files a line under the season pool's spelling ("Michael Porter Jr", "Cam Johnson"), while
rosters carry Yahoo's ("Michael Porter Jr.", "Cameron Johnson"). A lookup by exact spelling read eleven active players as never
playing.

| | As first counted | Under every spelling |
|---|---|---|
| Healthy, active spot | 0.846 | **0.894** |
| Injury risk, active spot | 0.767 | **0.783** |
| Healthy / injury risk, whole pool (what the live settings rest on) | 0.745 / 0.597 | 0.777 / 0.607 |
| Team output over the model on the shares above (`level.json`) | 1.05 | **1.00** |

- The players: Cameron Johnson, Darius Acuff Jr., Herbert Jones, Jabari Smith Jr., Jaime Jaquez Jr., Jaren Jackson Jr., Kelly
  Oubre Jr., Kevin Porter Jr., Michael Porter Jr., Mikel Brown Jr., Wendell Carter Jr.: 211 games played of 220.
- It was found because a list of rostered players showed "0 of 33 games" for Michael Porter Jr. The first cross-check had used
  the same lookup, so it agreed with the mistake.
- The corrected count is checked two ways. A second count, from every raw box line and with another join, gives the same 4,263
  games of 4,844 over all groups, with nobody left out. And team output, which uses no availability count at all, matches the
  model at 1.00.
- It is the second time: the corrections log of 2026-11-16 has the same fault and the rule against it. A test holds it now.
- The return rates do not have the fault: they are joined on ESPN's own names.

**Nurkic (D-NK-1).** The note on his tag (D-1008-1, 2026-10-09) says to move him to a risk group when two outlets show him back:

| Source (fetched 2026-12-29, `data/source/nurkic-2026-12-29/`) | What it shows |
|---|---|
| ESPN's game log | 12 games, 2026-11-27 to 12-23, 17 to 26 minutes |
| [Basketball-Reference's](https://www.basketball-reference.com/players/n/nurkiju01/gamelog/2027) | the same 12 games |
| the kit's own box scores | the same 12, of Utah's 14 since his first |
| ESPN's injury feed | day-to-day with the same right foot, estimate 2026-12-30: he **missed 12-26 and 12-27** |

So injury risk (78% of games) and not healthy. He is the only player in an active spot whom the simulator counted as never playing.
The first version of this fix reached the title odds and not the Board, which leaves out a player with 25 games or fewer; found by the
integrity check of 2026-12-29 and fixed with D-FC-1.

**The other notes and clubs, and the warning (D-FC-1):** each correction with its two sources, the replay and the title odds are in
`notes-clubs-2026-12-29/README.md`. In short:

| | Result |
|---|---|
| The warning run over all 73 saved mornings, none of the corrections applied | Strus from 11-03, Nurkic 11-28, Cam Thomas 12-02, DiVincenzo 12-26, 13 old clubs from the morning after each first game, 11 players who had stopped playing; nobody who was right |
| The same with other windows (3 to 14 days; 21 to 40; 6 to 12 club games) | the same four notes on the same mornings; 9 to 12 players who had stopped playing |
| On the corrected files of 2026-12-29 | nobody |
| Title share and final on 16 seeds | 15.28% and 29.06%; without these corrections 15.27% and 29.04% |

**Monday's projection score (D-SP-1), weeks 1-9 recounted (`score.json`):**

| | As first graded | Recounted |
|---|---|---|
| Players graded a week | 236 to 261 | 246 to 270 |
| Typical miss on points, draft-day line (average of the weeks) | 3.601 | 3.607 |
| Typical miss on points, current line (weeks 2-9) | 3.133 | 3.135 |
| Whole pool, healthy players' share of games, by week | 0.71 to 0.83 | 0.74 to 0.86 |
| Weeks in which the minutes line beat the then-current line (3 of 4 needed) | 2, 3, 4, 5: switched 2026-11-16 | the same four (and week 7 by a rounding, §6), so the switch stands |
| Weeks in which the threes line beat it | none | week 8 only: still not met |

- Twelve players over the season: the eleven above and Gary Trent Jr.
- A second count joined on ESPN's athlete number, not on names, gives the same players, the same misses in all seven counting
  categories and the same whole-pool games for every week and line. With the old lookup put back, it disagrees, as it should.
- Week 7 recounted leaves out 2026-12-11: the Cup final, filed as a regular-season day until 2026-12-22 (bb5ca2f).

Other checks:

- Before ESPN's date a player listed Out played 4.6% of his club's games, so counting him as absent until then stands.
- Rostered players and free agents play at close rates (Out 38% and 43%), so one set of rates serves both.
- Saved games match the schedule on all 64 days with games (477 of 477, `box_games.json`). ESPN filled in a return date on at
  least 98.9% of rows in all 122 feeds since 2026-10-28 (`return_dates_filled.json`).

## 3. Do past forecasts get better? (EVIDENCE)

Miss score = the average squared miss of the category chances; lower is better.

| Replay | Old | New | Change | Better in |
|---|---|---|---|---|
| Week card, 62 mornings, 2026-10-27 to 12-27 (`morning_replay.json`) | 0.1449 | 0.1310 | -0.0118 +/- 0.0100, week by week | 4 of 8 weeks |
| The same, chance of 5+ categories | 0.120 | 0.084 | | |
| Sunday forecast, weeks 3-9, 42 matchups (`sunday_backtest.json`) | 0.2089 | 0.2037 | -0.0051 +/- 0.0033 | 5 of 7 weeks |
| The return rates alone, same Sundays | 0.2089 | 0.2031 | -0.0057 +/- 0.0032 | 6 of 7 weeks |
| 3 PM card, 51 afternoons: a started game named in the top eight pickups or the lineup moves (`afternoon_replay.json`) | 13 | 0 | the forecast itself never moves | |

- **The title settings on past forecasts:** on their own they move Sunday's miss score by +0.0006 (+/- 0.0010, the difference of
  the two Sunday rows; worse in 4 of 7 weeks): no measurable difference, so the plan's rule ("a fix that makes past forecasts
  worse comes out") does not remove them. Weekly results can hardly tell the two sets apart, because both teams move together.
  The level can: in weeks 1-9 teams produced 1.20 times what the model gave their Sunday rosters on the old settings, and 1.00
  times on the new ones (`level.json`, the Monday fit's own measure; 1.00 is a match).
- The best pickup named by the morning card differs on 11 of 62 mornings, the best 3 PM add on 5 of 51 afternoons.

**Do the shares hold to March?** They were measured one week ahead, while title odds run to the end of the season, so each
Sunday's active players and their teams were followed for 0 to 8 weeks (`ahead.json`).

| Weeks after the Sunday | 0 | 2 | 4 | 6 | 8 |
|---|---|---|---|---|---|
| Healthy player's share of games, whatever became of him | 0.89 | 0.85 | 0.83 | 0.80 | 0.77 |
| Injury-risk player's share | 0.78 | 0.70 | 0.67 | 0.76 | 0.65 |
| Team output over the model, live settings | 1.20 | 1.21 | 1.20 | 1.22 | 1.07 |
| **Team output over the model, new settings** | **1.00** | **1.01** | **1.01** | **1.02** | **0.90** |

- **The level holds.** A single player plays less as the weeks pass (hurt, dropped, moved to IL), but his team does not produce
  less, because managers replace him. Week 8 rests on one Sunday.
- **The injury-risk ratio holds among players:** 0.81 to 0.95 of a healthy player's share at every distance (new 0.88, live 0.79).
  Read over all nine distances it would be 0.76, and the title share about half a point higher. Team results cannot tell the two
  ratios apart (0 backs the new one, 1 the live one: +1.1, 95% by team -2.3 to +6.6).
- **Minor knock does not hold:** both players were out in December, so over all nine distances they read 0.48 (§4).

## 4. Title odds and what moves them (EVIDENCE: `redteam-2026-12-29-nurkic-tag/`; the settings alone: `redteam-2026-12-28-active-slots/`)

| Healthy / injury risk / minor knock | Title | Reach the final |
|---|---|---|
| 0.75 / 0.59 / 0.64 (live), October tag on Nurkic | 20.9% | 36.3% |
| 0.89 / 0.78 / 0.64, October tag | 16.8% | 31.0% |
| 0.89 / 0.78 / 0.64 and Nurkic at injury risk | 15.3% | 29.0% |
| **The same with the other corrected notes, clubs and Stirtz's games (Monday's set)** | **15.3%** | **29.1%** |
| Monday's set with minor knock at 0.82 (October's rule) | 18.4% | 32.7% |
| Monday's set with minor knock at 0.48 (read 0 to 8 weeks ahead) | 12.6% | 25.6% |

10,000 seasons x 16 seeds each (8 for the last two), sampling error 0.1 to 0.2. The settings step by step (8 seeds): everyone up
by the same ratio, 20.9%; then injury risk at its measured share, 19.0%; then minor knock kept at 0.64, 16.8%.

**First of 12, narrowly.** Title share by team, one setting moved at a time:

| Team | Monday's set | Minor knock 0.82 | Minor knock 0.48 | No shared shock |
|---|---|---|---|---|
| Owner | **15.3** | 18.4 | 12.6 | 15.3 |
| Cade n em | 14.7 | 14.1 | 15.0 | 14.8 |
| ROOKS FTW | 14.2 (5.4 with the October tag) | 13.9 | 14.6 | 18.7 |
| Podz | 13.1 | 12.8 | 13.6 | 15.5 |
| Owner's rank | 1 | 1 | 4 | 3 |

ROOKS' jump is the size of one regular: counted as never playing, Vucevic, Black or Boozer costs them as much (14.5% to 5.4%, 3.5%
and 3.2%). The simulator gives an absent player's spot to nobody.

The structural band is wider than the sampling error:

- **Minor knock is the FRAGILE one:** +3.1 points at 0.82 instead of 0.64, -2.8 at 0.48 (same seeds), all of it Irving.
- `weekly_availability` is SENSITIVE: +1.5 (risk at its 95% low 0.73) / -1.0 (risk at its 95% high 0.83) / -0.2 (healthy 0.87)
  / +0.5 (healthy 0.91).
- `PCT_MIX_INFL` (+0.7 / -0.9), `TEAM_WEEK_SHOCK` (-0.3 / -0.2 / +0.1) and `GAMES_PER_WEEK` (+0.3 at most) are ROBUST for the
  owner's figure. The shock was SENSITIVE before the tag (+1.6 / -0.6). Checked on 8 seeds of 10,000: the change is real. With less
  chance in a week the strongest teams gain, and with the tag that is ROOKS (+4.4), not the owner (-0.1 +/- 0.2).

Headline 15.3 +/- 0.1 (sampling), 12.6 to 18.4 over those bands (measured before D-FC-1, which moves the title share by 0.02). The 12
standing attacks were rerun on deck 8a69c60, A-12 once more after D-FC-1, and all 12 are CURRENT; the known-answer checks (A-1,
A-2, A-7, A-9, A-10, A-12) pass. The standing advice checks do not flip: Jalen Johnson for Durant stays positive in every
variant, and the drop order of 11-12 keeps its best two pairs.

**What the return rates do to this week's card (12-28, old and new code on the same inputs):**

| Expected categories | Old | New | New, rates at the low / high end of their 95% | Best pickup |
|---|---|---|---|---|
| 5 AM card | 6.29 | 6.29 | 6.31 / 6.26 | the same |
| 3 PM card | 5.78 | 6.11 | 6.17 / 6.05 | the same, worth +0.22 instead of +0.25 |

The best pickup is Reed Sheppard for Yaxel Lendeborg. At 3 PM ESPN had moved Kyrie Irving's date to 01-01 and left Stephen
Curry's, on the other team, at 12-30. The old rule then counted Curry in every game from 12-30. The season pickup list keeps
the same three pairs in the same order on the new settings (John Collins for Derik Queen first: title +0.5 -> +0.1, inside the
run-to-run band of 0.8). With Nurkic's tag it keeps the first two (Collins for Queen -0.2, still inside that band) and drops the
third, Jordan Goodwin for Queen, which was worth 0.0006 of a category a week. The best pickup of the week does not change.

**From 2027-01-05 the season pickup list can show Donte DiVincenzo at or near the top, and that is a watch, not a pickup.** On the
12-29 morning's inputs he comes first for Derik Queen at +0.05 categories a week, because the tool forecasts 27 of his 30 October minutes
and keeps his threes and steals at October's rate. He plays 21 to 24. At 22.5 minutes the swap loses 0.06; it breaks even near 27
(`notes-clubs-2026-12-29/`).

## 5. Tests and rehearsals (EVIDENCE)

| Check | Result |
|---|---|
| 97 new tests run on the old code | 95 fail (one of them needs the season's real box scores and was run on them); the other two check that old pages and old cards still read as they did |
| 52 more for the notes, clubs, Cup final, Stirtz and the warning, run on the code before them (ea5f511) | all 52 fail |
| 2 more for the All-Star games, on ESPN's own scoreboards of 2021 to 2026, run on the code before them (a581ee3) | both fail |
| Full kit suite, constants, attacks | the pull request's `gates.json` |
| Deck suites | deck pull request 148's own page |
| 5 AM run on 12-28's inputs, this branch merged into season/daily | PASS: 24 of 24 steps, 2 tag overrides applied; title 15.3% on its two seeds, and the title watch names the settings as the cause |
| 3 PM run on 12-28's inputs with ESPN's live scoreboard (2026-12-29 00:43Z) | PASS: 4 games read, one under way (New Orleans at Toronto), none of its players named; page built, 0 page errors |
| 3 PM run again with both additions (2026-12-29 04:04Z, all four games started) | PASS: page built, 7 tabs, 0 page errors |
| 3 PM run on merge day itself: the new kit with the deck code still from that morning (rerun with both additions, 04:09Z) | PASS: page built, 7 tabs, 0 page errors, the same card |
| Monday runs: week 10 graded by today's code, the merge, weeks 11 and 12 by the new code (stand-in results: weeks 8 and 9 moved on 14 and 21 days) | PASS: week 10's row carries no active-spot rows, week 11's carries all 11 weeks and weeks 1-10 recounted, week 12's no second recount, and rows 1-10 are unchanged; the level reads 1.01 |
| The page with weeks 1-10 recounted (week 11's stand-in record), at desktop and phone width | PASS: 7 tabs, 0 page errors, the first count one tap below; the page grows from 0.89 to 0.98 MB |
| 5 AM run on 12-29's inputs with everything in (this branch in season/daily 7020b22; four fetches skipped) | PASS: 21 steps; the fact check names nobody; title 14.7% +/- 0.5 on its two seeds; page 7 tabs, 318 Board rows, 0 page errors |
| 5 AM run on 12-29's inputs with the All-Star games of 2026-02-15 as the day before, beside the same run after a day without games (season/daily 7e6dc13; four fetches skipped) | PASS: 21 steps each, and the 31 files the two runs write are the same but for times and hashes |
| The page with 22 names, with 4 names and with no record of the check, at desktop and phone width | PASS each time: a small table, one line when the check did not run |
| Sunday forecast on the new code (week 12) | PASS, method "real games, injury tags, measured returns" |

**The rehearsal found one real fault, fixed here.** The Runner's branch rewrote the box pull's PASS line on 2026-12-02
(92b6224) and that change never reached main. The first version of the schedule check edited the same line, so Tuesday's 5 AM
merge would have stopped on a conflict. The check now prints a line of its own, and the merge is clean.

## 6. Found on the way, not fixed (each is the owner's call)

- **The minutes test line still has the spelling fault:** `scripts/minutes_line.py` looks minutes up under a line's own spelling, so
  its file leaves the same twelve players unscaled. No figure depends on it: the current line has carried the right minutes for all
  of them since 2026-11-16. It only makes week 7's recount read as a win for the test line by 0.001 of a point.
- **The tool does not know a minutes limit.** A player back from a long injury is counted near his October minutes until his own
  games pull the forecast down (October's minutes weigh as much as three games). DiVincenzo is today's case (§4).
- **The automatic trade ledger misses most moves.** It wrote 6 this season; 11 more needed a hand row. It acts only when Yahoo's club
  differs and an ESPN item names the player as arriving, so it does not read a signing, a player named after "in exchange for" or a
  name spelled another way ("Kriss Dunn"). The new warning now names such a player the morning after his first game. Letting the
  box scores move a club by themselves would close it: a new automatic change, not built.
- **The threes and usage test lines read a player's games by the pool's name alone,** so they miss Stirtz's first games as the live
  line did. No figure depends on them.
- **Code that lives only on the Runner's branch:** the box-score disagreement flag and `scripts/lineup_gaps.py` (owner picks of
  2026-12-02, in the Runner's conversation). Main never got them, so a main change to the same lines conflicts (D-RB-1).
- **Four kit test classes fail on the Runner's branch, before and after this change:** they read the live rosters with the
  preseason player list, which has no Bennett Stirtz (`test_season_cv`, `test_real_games` x 2, `test_daily_brief`). The runs use
  the season's list, so no page is affected; the suite passes on main and on this branch.
- **Monday's fit understates its error for these shares:** it treats games as independent. Counted by player, the error is
  2.0 times wider for healthy players and 1.3 times for injury risk.

## 7. What this does not cover

- Out of scope by design: the simulator keeps 3.5 games a week until the January 11 build, and an injured player's return is
  only in the separate "if injured players return" figure (18.3% with Monday's set in the 5 AM rehearsal; the 12-28 page read 25.7%
  on the settings before that day's merges).
- Out of scope by design: week 10 is graded on 2027-01-04 by today's code, so its first row has the fault and is recounted a week
  later. The week-11 snapshot is taken on 2027-01-03, before the merge, so that week's table still lists Nurkic as "Out" (and
  DiVincenzo, Strus and Cam Thomas in its whole-pool rows).
- Out of scope by design: past records keep the Cup final, Stirtz's short line and the old clubs; nothing already written is changed.
- The warning compares notes and clubs with the box scores. It cannot see a trade before the player's first game for the new club,
  and it does not judge his minutes.
- In scope and not settled: the minor-knock value rests on two players and 55 games.
- In scope and not settled: whether Nurkic stays healthy. He missed his last two games, and ESPN's estimate is 2026-12-30. If ROOKS
  move him to IL or drop him, he leaves their odds by himself; nothing has to be undone.
- The 3 PM card's rule that a player locks when his game starts matches Yahoo's help pages, quoted by a web search on 2026-12-29
  because help.yahoo.com refuses this container (`OPEN.md` D-TIP-1). One edge is cautious: a benched player can still be dropped
  after his tip, and the card counts that swap from tomorrow.
- The attacker's copy of the settings (A-9) was edited by this session, so its independence is not fresh for that line.

## 8. Decisions for the owner

1. **Whether to take the title settings at all.** For: they match how often active players really play, and the model's team
   totals then match what teams produce, up to six weeks ahead. Against: past Sunday forecasts are no better for them.
2. **The merge,** Monday 2027-01-04 after that morning's grading: the records pull request, then deck #148, then this one.

Decided since the first version of this report (2026-12-29): Nurkic's tag, the projection score, the corrected notes and clubs with the
daily warning, and the All-Star games, all built here. **Minor knock stays at 0.64** (the owner's card, "Keep 64% (Recommended)"; the
other two were 0.82, title 18.4%, and 0.48, title 12.6%). Through 12-28 Irving had played 20 of Dallas's 30 games and Lillard 18 of
Portland's 32. Look again after 30 more games of the two (`OPEN.md` D-AV-2).

## 9. On merge day

1. Grade week 10 with today's code (the 5 AM run does it). Then the records pull request, then deck #148 as a merge commit, then
   this one right after it.
2. Re-run the season sweep on the new settings the same day (`RULES.md`, "Flag it and re-sweep"), so the page's bands are not
   marked stale.
3. Tuesday's page drops by about five and a half points. The title watch names the settings, not the team; Nurkic's part shows in its
   "lines file" step, without his name.
4. The 3 PM page of merge day says that notes and clubs were not checked: that morning ran the old code. The first check runs on Tuesday
   2027-01-05. The draft check and the decision grades run on Mondays, so their corrected counts first show on 2027-01-11.

## 10. Provenance

Main session, 2026-12-28 and 29, session model A. Evidence scripts and records: `january-fixes-2026-12-28/`,
`redteam-2026-12-28-active-slots/`, `redteam-2026-12-29-nurkic-tag/`, `notes-clubs-2026-12-29/`, `scripts/redteam/attacks.json`,
`data/source/nurkic-2026-12-29/`, `data/source/notes-clubs-2026-12-29/`.
Re-check a figure with `evidence.py STEP` on a checkout of season/daily.

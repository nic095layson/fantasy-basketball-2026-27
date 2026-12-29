# After-report 2026-12-28: the January fixes (two settings, three guards), for Monday 2027-01-04

Pull window: 2026-12-28 → 2026-12-29 (ESPN's injury feed and scoreboard, read in a scratch copy for the rehearsals; no pull
is committed). Kit main 57162b7f, deck main b61863f4, season/daily cc78202c.

Runner impact: code-only. Neither stored prompt changes. From 2027-01-05 the 5 AM page shows a lower title share on the new
settings; a box-score day short of a game prints a SCHEDULE CHECK line and raises the run's alert; the 3 PM run writes
`data/status/tips_<date>_pm.json`, which its commit step already covers.

Pool rows touched: none

**Request (owner, 2026-12-28, typed "1"):** option 1 of the Runner-and-main report: "Fix for Monday, January 4. One pull
request covers both settings and the three gaps, and you merge it after Monday's grading. Week 10 stays on one set of rules."
It takes two linked pull requests, because the settings live in the deck repository: deck #148 merges first, then this one.

**Method, stated to the owner before the build (22:56Z):** availability is the share of his club's games played by a player in
an active roster spot, weeks 1-9 (the Sunday snapshots with the box scores). Return rates use every morning file from
2026-10-21 to 12-27: each later game of the same fantasy week on or after ESPN's date, by that morning's letter. Past mornings
are replayed on their own committed inputs. A fix that makes past forecasts worse comes out.

**Headline.** On the 12-28 rosters the owner's title share reads **16.8%** and the chance to reach the final **31.0%** on the
new settings, against 20.9% and 36.3% on the live ones. Nothing about the team changed. About half of the drop comes from
injury-risk players playing nearly as often as healthy ones, and about half from Kyrie Irving staying at 0.64 while everyone
else moves up (§4). The team is still first of 12. In weeks 1-9 teams produced 1.00 times what the new settings give them,
against 1.20 times on the live ones, and the week card's forecasts improve on past mornings (category miss score 0.145 ->
0.131).

**Corrected before the merge (2026-12-29).** The first version of the two settings, 0.85 and 0.77, was wrong. The count behind
it looked players up by the exact spelling of their names, and the box scores spell eleven of them another way (§2). The
right values are 0.89 and 0.78. Everything below was rerun on them.

## 1. What changes

| Piece | Before | After |
|---|---|---|
| Title odds: healthy player's share of games | 0.75, from every player in the preseason pool | **0.89**, from players in active roster spots |
| Title odds: injury-risk player | 0.59, the same | **0.78** |
| Title odds: minor knock (Irving, Lillard) | 0.64 | 0.64 (measured 0.636); the owner's choice, §8 |
| A listed player from ESPN's return date on | counted in every game | counted at 40% (Out, Doubtful), 65% (Questionable), 87% (Probable) |
| Sunday's next-week forecast, a player listed Out | every game from ESPN's date | 40% of them |
| A saved box-score day short of a game | saved as complete, nothing said | named, and the run's alert goes up; none saved is a FAIL |
| ESPN's file with blank return dates | read as normal | a warning when fewer than 80% of rows carry a date |
| 3 PM page, a game already started | could name a pickup or lineup move in it | reads ESPN's tip times and leaves it out; says so if they can't be read |
| Monday's grade of the settings | every preseason player | players in active roster spots, counted under every spelling, from week 11 (2027-01-11) |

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
  Read over all nine distances it would be 0.76, and the title share 17.3%. Team results cannot tell the two ratios apart
  (0 backs the new one, 1 the live one: +1.1, 95% by team -2.3 to +6.6).
- **Minor knock does not hold:** both players were out in December, so over all nine distances they read 0.48 (§4).

## 4. Title odds and what moves them (EVIDENCE: `redteam-2026-12-28-active-slots/`)

| Healthy / injury risk / minor knock | Title | Reach the final |
|---|---|---|
| 0.75 / 0.59 / 0.64 (live) | 20.9% | 36.3% |
| **0.89 / 0.78 / 0.64 (this change)** | **16.8%** | **31.0%** |
| 0.89 / 0.78 / 0.82 (October's rule for minor knock) | 20.1% | 35.0% |

10,000 seasons x 16 seeds each, sampling error 0.1. Step by step (8 seeds, sampling error 0.2): everyone up by the same ratio,
20.9%; then injury risk at its measured share, 19.0%; then minor knock kept at 0.64, 16.8%. The structural band is wider:

- **Minor knock is the FRAGILE one:** +3.3 points at 0.82 instead of 0.64, -2.9 at 0.48 (the two players' share read 0 to 8
  weeks ahead: title 14.0%, final 27.5%), all of it Irving.
- `weekly_availability` is SENSITIVE: +1.9 (risk at its 95% low 0.73) / -0.9 (risk at its 95% high 0.83) / -0.2 (healthy 0.87)
  / +0.6 (healthy 0.91).
- `TEAM_WEEK_SHOCK`, FRAGILE until now, is SENSITIVE on these settings: +1.6 (no shared shock) / +0.7 (the old 0.06) / -0.6
  (0.13). `PCT_MIX_INFL` is SENSITIVE: +0.8 / -1.4.

Headline 16.8 +/- 0.1 (sampling), 14.0 to 20.1 over those bands. The 12 standing attacks were rerun on deck 8a69c60 and all 12
are CURRENT; the known-answer checks (A-1, A-2, A-7, A-9, A-10, A-12) pass. The standing advice checks do not flip: Jalen Johnson
for Durant stays positive in every variant, and the drop order of 11-12 keeps its best two pairs.

**What the return rates do to this week's card (12-28, old and new code on the same inputs):**

| Expected categories | Old | New | New, rates at the low / high end of their 95% | Best pickup |
|---|---|---|---|---|
| 5 AM card | 6.29 | 6.29 | 6.31 / 6.26 | the same |
| 3 PM card | 5.78 | 6.11 | 6.17 / 6.05 | the same, worth +0.22 instead of +0.25 |

The best pickup is Reed Sheppard for Yaxel Lendeborg. At 3 PM ESPN had moved Kyrie Irving's date to 01-01 and left Stephen
Curry's, on the other team, at 12-30. The old rule then counted Curry in every game from 12-30. The season pickup list keeps
the same three pairs in the same order on the new settings (John Collins for Derik Queen first: title +0.5 -> +0.1, inside the
run-to-run band of 0.8).

## 5. Tests and rehearsals (EVIDENCE)

| Check | Result |
|---|---|
| 86 new tests run on the old code | 85 fail; the other one checks that a card made before the active-spot rows still renders as it did |
| Full kit suite, constants, attacks | the pull request's `gates.json` |
| Deck suites | deck pull request 148's own page |
| 5 AM run on 12-28's inputs, this branch merged into season/daily | PASS: 24 of 24 steps; title 16.7% on its two seeds, and the title watch names the settings as the cause |
| 3 PM run on 12-28's inputs with ESPN's live scoreboard (2026-12-29 00:43Z) | PASS: 4 games read, one under way (New Orleans at Toronto), none of its players named; page built, 0 page errors |
| 3 PM run on merge day itself: the new kit with the deck code still from that morning | PASS: page built, 7 tabs, 0 page errors, the same card |
| Monday runs: week 10 graded by today's code, the merge, week 11 by the new code (stand-in results: weeks 8 and 9 moved on 14 days) | PASS: week 10's row carries no active-spot rows, week 11's carries all 11 weeks, and rows 1-10 are unchanged; the fit reads healthy 0.89 and a level of 1.01 |
| Sunday forecast on the new code (week 12) | PASS, method "real games, injury tags, measured returns" |

**The rehearsal found one real fault, fixed here.** The Runner's branch rewrote the box pull's PASS line on 2026-12-02
(92b6224) and that change never reached main. The first version of the schedule check edited the same line, so Tuesday's 5 AM
merge would have stopped on a conflict. The check now prints a line of its own, and the merge is clean.

## 6. Found on the way, not fixed (each is the owner's call)

- **Jusuf Nurkic (ROOKS FTW) is counted as never playing** in the title odds, because his preseason tag still says "recovery".
  The note beside it (D-1008-1, 2026-10-09) says to move him to the injury-risk group once he is cleared; nobody has. He has
  been in an active spot since week 7 and played 10 of 12 games. Counted as injury risk, ROOKS' title share goes from 5.4%
  to 14.3% and the owner's from 16.8% to 15.4% (final 31.0% to 29.1%); on the live settings the owner's goes from 20.9% to 19.4%.
  The kit has a place for the fix, one row in `data/tag_overrides.csv` (D-RR-1).
- **The spelling fault also sits in Monday's other scores:** the projection-error score leaves out about nine of some 260 players
  a week (twelve over the season: the eleven above and Gary Trent Jr.), and the whole-pool availability rows count them as
  absent. The active-spot rows do not have it.
- **Code that lives only on the Runner's branch:** the box-score disagreement flag and `scripts/lineup_gaps.py` (owner picks of
  2026-12-02, in the Runner's conversation). Main never got them, so a main change to the same lines conflicts (D-RB-1).
- **Four kit test classes fail on the Runner's branch, before and after this change:** they read the live rosters with the
  preseason player list, which has no Bennett Stirtz (`test_season_cv`, `test_real_games` x 2, `test_daily_brief`). The runs use
  the season's list, so no page is affected; the suite passes on main and on this branch.
- **Monday's fit understates its error for these shares:** it treats games as independent. Counted by player, the error is
  2.0 times wider for healthy players and 1.3 times for injury risk.

## 7. What this does not cover

- Out of scope by design: the simulator keeps 3.5 games a week until the January 11 build, and an injured player's return is
  only in the separate "if injured players return" figure (19.3% on these settings in the 5 AM rehearsal; the 12-28 page read 25.7%
  on the settings before that day's merges).
- In scope and not settled: the minor-knock value rests on two players and 55 games.
- The 3 PM card's rule that a player locks when his game starts matches Yahoo's help pages, quoted by a web search on 2026-12-29
  because help.yahoo.com refuses this container (`OPEN.md` D-TIP-1). One edge is cautious: a benched player can still be dropped
  after his tip, and the card counts that swap from tomorrow.
- The attacker's copy of the settings (A-9) was edited by this session, so its independence is not fresh for that line.

## 8. Decisions for the owner

1. **Minor knock:** 0.64 as measured (built), or 0.82 by October's rule (title 20.1%, final 35.0%). The data are two players, and
   the longer view points down, not up (0.48: title 14.0%).
2. **Whether to take the title settings at all.** For: they match how often active players really play, and the model's team
   totals then match what teams produce, up to six weeks ahead. Against: past Sunday forecasts are no better for them.
3. **Nurkic's tag** (§6): one row, so that ROOKS is no longer read too low.
4. **The merge,** Monday 2027-01-04 after that morning's grading: deck #148 first, then this pull request.

## 9. On merge day

1. Grade week 10 with today's code (the 5 AM run does it), then merge deck #148 as a merge commit, then this one right after it.
2. Re-run the season sweep on the new settings the same day (`RULES.md`, "Flag it and re-sweep"), so the page's bands are not
   marked stale.
3. Tuesday's page drops by about four points; the title watch names the settings, not the team.

## 10. Provenance

Main session, 2026-12-28 and 29, session model A. Evidence scripts and records: `january-fixes-2026-12-28/`,
`redteam-2026-12-28-active-slots/`, `scripts/redteam/attacks.json`. Re-check a figure with `evidence.py STEP` on a checkout of
season/daily.

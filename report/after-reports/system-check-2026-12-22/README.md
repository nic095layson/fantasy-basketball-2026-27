# System check: validation, integration, red team and integrity (2026-12-22)

*The text the owner was given on 2026-12-22, committed 2026-12-28 with the week's records. Two changes from it: this
note, and the details of the privacy finding, which are left out because this repository is public (the owner has them).
Findings 1 and 2 were fixed and merged the same day (kit #350, 05fe768). The figures are as of 2026-12-22.*

**You asked:** "Please conduct system wide validation, integration, red team, and integrity test. Provide thorough after report in plain language."

**Bottom line: the system is sound and safe to keep using, with two things to fix.** One is a gap that could give you badly wrong advice; it has never happened in 111 real roster pulls, but nothing would stop it if it did. The other is a small error already in your numbers: the kit counts the NBA Cup final, and Yahoo doesn't.

| Area | The question | Verdict |
|---|---|---|
| Validation | Does each part do what it's meant to? | **PASS** (part of one draft-deck suite not run) |
| Integration | Do the parts work together, on real data? | **PASS**, with one small data error (Finding 2) |
| Integrity | Are the records complete and unaltered? | **PASS**, with one privacy issue |
| Red team | Can bad data fool it? | **FAIL on one attack** (section 1) |
| Forecast quality | Does it predict well? | **Weak**, as covered on 12-21 |

**How this was done.** Everything ran in separate copies on 2026-12-22, 00:45 to 01:10 UTC, and nothing was changed or fixed. Versions tested: kit main bf85c320, daily records 77697b07, deck main 4fcd92b, and the 12-28 pair (kit #337 at 087b04b2, deck #147 at bf1e140).

---

## 1. What needs your attention

### Finding 1: a partly read roster would be trusted (serious, not yet happened)

Each run reads all 12 rosters from Yahoo. The check counts **teams**. It never counts **players**.

I damaged a real pull on purpose to see what would happen:

| Damage | Caught? | What followed |
|---|---|---|
| A rival's roster loses 6 players | **No** | Every step passed. The brief's top adds became **Luka Doncic, James Harden and Mikal Bridges** |
| One player on two teams | **No** | Every step passed |
| One rival's roster empty | Partly | The roster check passed; the brief and league table then stopped with errors |
| A whole team missing from the pull | Yes | Refused at once |
| An injury tag the kit doesn't know | Yes | Refused at once |
| All injury tags missing | Yes | Passed the roster check, stopped by the 10-row floor merged yesterday (#336) |

**Has it happened?** No. All 111 real pulls this season had 12 teams of 13 to 15 players and no duplicates.

**Why it matters:** you'd spot Doncic. You might not spot a mid-level player who is really on someone's team, and the title odds would be wrong too.

**The fix is small:** refuse a pull if any team has too few players or a player appears twice. It fits your feature freeze, because it prevents wrong advice.

### Finding 2: the NBA Cup final is counted, and it shouldn't be (small, already in your numbers)

The Cup final (Spurs at Celtics, December 11) doesn't count toward official stats, and Yahoo leaves it out. The kit counts it as a normal game. **None of our own tests caught this.** It only showed up against outside sources.

| | Kit | Kit without the final | Yahoo |
|---|---|---|---|
| Derrick White, points | 386 | 367 | **367** |
| Neemias Queta, points | 286 | 279 | **279** |
| Neemias Queta, rebounds | 196 | 191 | **190** |

**How much it matters:** little. Projections change for 16 players, all Celtics or Spurs, and none by more than 0.6 points a game. White drops from 15.1 to 14.9. Your weekly scores come from Yahoo, so your record and results aren't affected.

With the final left out, 154 of 165 season totals for your 15 players match Yahoo exactly. The other 11 are off by only 1 or 2, which looks like Yahoo's later stat corrections.

### Finding 3: a privacy finding (details left out of this public copy)

A personal contact detail stood in one old file; the file was corrected with this commit. No passwords or access keys
turned up in the current files of either repository.

### Finding 4: I've been breaking one of your own rules (minor)

Your rules say model names stay out of commits. Since 10-13, 147 commits on main carry a credit line that names the model, including mine from yesterday. I'll use a neutral credit line from now on. The old ones stay, because your rules also say history isn't rewritten.

---

## 2. Validation: does each part work?

| Check | Result |
|---|---|
| Kit tests on today's main | 1,456 of 1,456 passed |
| Kit tests on the 12-28 version | 1,462 of 1,462 passed (run 12-21) |
| Rules that guard merges and actions | 1,449 of 1,449 passed |
| Other guard tests | 67 of 68 passed, plus a test that breaks the guards on purpose to see if it's noticed (202 deliberate breaks, all noticed; I stopped it at my 100-second limit, so a few may not have run). The one failure comes from this workspace's file-deletion guard, not your system |
| Hand-set numbers against their register | 58 of 58 match |
| Standing red-team attacks | 12 of 12 up to date |
| Deck card and draft tests | 103 of 103 and 67 of 67, on both deck versions |
| Draft and season simulator tests | 6 of 6 groups passed |
| Draft page against the main engine | Exact match |

## 3. Integration: do the parts work together?

| Check | Result |
|---|---|
| **Full rehearsal of the next morning run**, on the merged code | All 24 steps passed, including the new usage line's first run |
| Same inputs, same answers? | Yes. All 340 player lines came out identical. Title odds were 22.0% against 21.9%, within normal variation |
| Saved rosters against live Yahoo | All 12 teams match. 176 of 178 players are in the model; the other two (Bassey, Thybulle) are already flagged by the kit |
| Injury tags against live Yahoo | 7 had changed in the two hours since the afternoon run, which is normal |
| Schedule against ESPN, next 28 days | All 208 games match |
| Games played against Basketball-Reference | 9,204 against 9,215. The 27 players we count fewer games for are nearly all end-of-bench. The 19 we count more for led to the Cup final error (Finding 2) |
| Your 15 players' season totals against Yahoo | 154 of 165 match once the Cup final is left out |
| Your record against Yahoo | 43 category wins in both |
| The 12-28 merges | Both merge cleanly, and #337's checks still pass |

## 4. Integrity: can the records be trusted?

| Check | Result |
|---|---|
| Decision, move and correction records | Nothing edited or removed in any saved version |
| Record files readable | 1,527 of 1,527 |
| Days covered since 10-21 | Every box-score day is present. One brief and one deck are missing (11-15, a morning that failed) |
| Morning runs | 62 of 64 passed (failures: 10-17, 11-15) |
| Your moves | The kit's log has 19 adds; Yahoo shows 21. The two missing are from the first days of the season (Black, Sexton) |
| Run log | 25 duplicated lines out of 3,889. Harmless |

## 5. Red team: how far can the numbers be trusted?

**The weekly forecast's math holds.** I rebuilt this week a different way, playing it out 100,000 times. Expected categories: **3.0 against the kit's 3.1**. Chance to win the week: 6% to 8% against 8%.

**That shows the math is right, not that the forecast is good.** Over 36 matchups between other teams, the forecasts did no better than a coin flip.

**Your title odds (22%) rest on two uncertain settings.** Each moves the figure by more than 2 points:

| Setting | What it means | Effect on title odds |
|---|---|---|
| TEAM_WEEK_SHOCK (FRAGILE) | How much a whole team's week swings together | +3.9 with none, −0.8 at the high end |
| weekly_availability (FRAGILE) | How often injury-prone players suit up | −2.3 to +1.8 |

The second one is what changes on 12-28. The ordinary sampling error is about ±0.5.

### Not covered
- **Any checks after the match test in the deck's gate suite.** That suite hit my 15-minute limit with its first 32 checks passed. I reran the match test alone and it passed: the draft page calculates the same as the main engine (exact match, 520 of your draft turns compared).
- **The live web page** wasn't compared again. I relied on the Runner's own check this afternoon.
- **The draft tools** got their tests only, no fresh attack.
- **The Runner's instructions** weren't tested, because I don't edit or run its tasks.
- **The damage tests** covered rosters and injury tags. Damaged box scores and schedules were not tried.

---

## 6. Decisions for you

| # | Decision | My recommendation |
|---|---|---|
| 1 | Add the player-count and duplicate check to the roster read | **Yes, now.** Small, prevents wrong advice, allowed under the freeze |
| 2 | Leave the Cup final out of the season stats | **Yes, with #1.** Small, and it corrects your numbers |
| 3 | One GitHub account setting | **Yes.** Only you can change that setting |
| 4 | Correct one line of an old file | **Yes, in this week's records batch** |
| 5 | Anything else | **Leave it.** Nothing else affects your advice |

---

*Sources: Yahoo through Flaim, ESPN's scoreboard, and Basketball-Reference, all read 2026-12-21 or 2026-12-22, plus the kit and deck repositories at the versions above. Produced by session model A. The simulator settings table comes from the season sweep in this check's rehearsal run (6,000 seasons, two seeds).*

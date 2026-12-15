# Old MAIN chat, 2026-12-14T15:47:13.700Z (verbatim)

Context: The owner picked: "Trace the week 7 shock jump first" (2026-12-14 15:46Z).

Extracted mechanically from the old MAIN session's transcript (message uuid `9a6cca43-a32f-483f-b7a8-989d64e8f978`); the text below the line is byte for byte what the session showed the owner, sha256 `13460b8897a59e5fec2c367b9d593b2ed5127a56a97031d2ba447ffd362c7d5c`. It is a chat answer, not a gated record: its numbers were not re-run for this copy. Known errors in it are listed in OPEN.md row D-CL-1, not fixed here.

---

**The week-7 shock jump is a measurement artifact, not a real change. Week 7 was a two-week matchup (11-30 to 12-13), but the Monday fit scored it against a one-week expectation. Put week 7 on the same footing as the other weeks and the fit drops back to 0.1175, close to the live 0.11.**

**What I checked:** I re-ran the fit's own code in a read-only copy of this morning's records. It gave back both recorded values exactly (0.1232 through week 6, 0.2319 through week 7). The factor below is each team's actual stats divided by what the model expected for the week.

| Week | Avg factor | Spread between teams | Days in the matchup |
|---|---|---|---|
| 1–6 | 0.98 to 1.18 (average 1.10) | 0.10 to 0.16 | 6–7 |
| **7** | **1.66** (every team between 1.40 and 1.96) | 0.15 | **14** |

**What the fit gives under each version:**

| Version | Fitted shock |
|---|---|
| As recorded, weeks 1–7 | **0.232** |
| Weeks 1–7, with week 7 put on the other weeks' level | **0.118** |
| Weeks 1–6 only | 0.123 |
| Only the spread within each week, weeks 1–7 | 0.087 |

- **Why the number jumped:** every team's week-7 total ran about 1.5× the model's one-week expectation. The model's "how much a team usually varies" check then read that gap as wild variation.
- **Teams within week 7 varied as much as in any other week** (0.15). The underlying shock didn't change.
- **This morning's stress test isn't affected.** Its bands were set from the 11-16 fit (0 / 0.06 / 0.13), not from the week-7 number. So the fragile rating on the shock is about the no-shock case, not this jump.

**Caveats:**
- I didn't count actual games played in week 7. The dated schedule shows 73 games over 12 days, and it misses some Cup games. It doesn't change the verdict: the 14-day window comes from the league record, and all 12 teams ran high.
- I didn't check whether the availability fit has the same problem. It measures each player's share of his team's games, which shouldn't depend on how long the week is.
- Side note (I haven't acted on it): even weeks 1–6 bounce between 0.98 and 1.18 from week to week. That swing makes up part of the 0.123 fit; the spread within each week alone is about 0.09.

**Your options:**
1. **Fix how the fit handles two-week weeks (Recommended).** Scale a long week's expectation to its real length, test first. It's a method change, so it would land on a Monday with your go-ahead.
2. **Leave the code; mark week 7's fit as invalid in the record.** Keep 0.11, but the next two-week matchup will trip the same problem.
3. **Do nothing.** Week 7 stays in every future fit and keeps pushing the shock upward.

How should the fit treat week 7 going forward?

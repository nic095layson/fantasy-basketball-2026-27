# Three defect fixes, 2026-12-28 (council 4-1, on the owner's "Proceed with their decisions")

| Fix | Before | Now | Evidence |
|---|---|---|---|
| 1. A pickup on a week's last day | the decision card priced every swap from tomorrow, so each pair read 0.00 on a last day; the morning line stopped at the +0.10 bar | a pair is priced from the day it is made, as the pickup table always was; on a week's last day the line also names the best swap that costs the season nothing, because unused pickups expire that night | `sundays.json` |
| 2. An injured player's return | the "if injured players return" title figure cut a team's weakest player for every return, even with a roster spot open | a return fills an open spot first; only with none open does the weakest player go | `open_spots.json`, `title_2026-12-24.json` |
| 3. Missing return dates | a run without ESPN's injury file beside the status file printed odds as if nothing were wrong | the record, the printed line and stderr say the file is missing and what that does | tests |

**Method, stated before the runs:** the rule for fix 1 applies on a week's last day only, to swaps whose season cost prints
as 0.00 or better and whose gain prints as +0.01 or more. Each replay uses that morning's own committed records on the
engine that ran it (deck main 4fcd92b).

**Results (EVIDENCE: the files named above, made this session):**

- **Known answers.** The five Sundays' pickup tables reproduce the cards on file row for row (214 rows, largest
  difference 0). The old return rule reproduces 55 of 57 mornings' windows, and the 12-24 title figure exactly (26.58 /
  26.66). The new rule equals a separate version written before the fix on all 57.
- **Fix 1.** The no-cost swap changed a category on two of the five Sundays: 11-29 (Julian Champagnie for PJ Washington,
  +0.16) and 12-27 (Tobias Harris for Derik Queen, +0.05, rebounds 199-198). It changed none on 11-22 (Kevin Huerter for
  Washington, +0.23) and 12-13 (Champagnie for John Collins, +0.07), and there was no such swap on 12-20.
- **Fix 2.** The old rule cut a player from a team with an open spot on 30 of 57 mornings. The largest effect measured is
  12-24: the title share if players return falls from 26.6% to 24.8%, because a rival keeps a player. It is unchanged on
  12-28, when no team has an open spot. The headline title share does not move on any day; it never uses these returns.
  No team carries more than 13 active players under the new rule on any of the 57 mornings.

**Bounds.** The season and week models themselves are unchanged. The card has no tip times, so "today before tip" is the
owner's check, above all on the 3 PM page. The old rule does not reproduce 11-06 and 11-07 because until 11-09 the kit
left out rostered players its draft pool lacked (Nolan Traore and Kenrich Williams there), and today's kit counts them.
Five Sundays are too few to say how often the last-day rule wins a category.

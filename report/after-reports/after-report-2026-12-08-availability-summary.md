# The availability panel leads with a 4-row summary (2026-12-08)

Pull window: 2026-12-08 → 2026-12-08 (no pull: kit main 5ca7c9b8, the records branch season/daily at 2084416d, its `report/accuracy.json` read only).

**Owner's request, verbatim (2026-12-08).** "Can you advise how useful or not this information is? is there a way to consolidate, or make more concise", about the Week tab's "Do players actually play as often as we assume?" panel (24 rows: 6 graded weeks × 4 health groups). Card picks: "4-row summary + detail (Recommended)", then, on the verdict's basis, "Weeks on today's assumption (Recommended)".

**Method up front.** Stated to the owner before the change: red-first tests, then the panel shows one row per health group (assumed now = the latest graded week's value; season = every graded week pooled; last 2 wks = the two latest graded weeks pooled; games sampled; verdict), with the 24 weekly rows behind a closed "Show weekly detail" toggle. Red only where the share is 0.05 or more under the assumption (the panel's existing rule) on 100 or more team games (the session's choice, stated before the build). The first build based the verdict on the season pool; on today's records that read Healthy "about right" (0.765 against 0.80) because weeks 1–4 ran on 0.88. The session stopped, put the basis to the owner, and the verdict now uses only the weeks graded under today's assumed value.

**Verdict. On today's records the summary reads: Healthy 0.80 assumed, 0.74 over weeks 5–6 (1,850 games), red; Injury risk 0.65 assumed, 0.56 over weeks 5–6 (220 games), red; Minor knock 39 games, too few to judge; Out 0.09 over weeks 1–6 (159 games), plays more than assumed (EVIDENCE: the deck built with this change from season/daily 2084416d, `#avail-summary` innerText; the pooled counts match a direct sum of `report/accuracy.json`: 4,240 / 5,544, 1,363 / 1,850, 369 / 658, 124 / 220).**

Runner impact: code-only (the morning and afternoon deck builds render the new panel; no step, record or prompt changes, and nothing the simulator reads changes).

Pool rows touched: none

## 1. Tests

`scripts/test_season_deck.py`, class `AvailabilitySummary` (2): failed before the change, pass after. `PlainLanguageWeek` updated: the weekly "727 / 918" row now sits in the closed toggle, so the visible-text check reads the pooled "1,727" instead and asserts the weekly row is hidden. Full suite: 1,364 tests OK (2 skipped).

## 2. Bounds

Out of scope by design: the weekly_availability constant itself (a method change: the Monday fits and the season-end calibration own it); the 100-game floor is a display choice, not a fitted value.

## 3. Next steps (owner decisions)

1. Merge this pull request on your word; the next deck build shows the summary.

## 4. Provenance

Session of 2026-12-08 (session model A, continuing the Main session; branch `claude/availability-summary`). Re-verify: `python3 -m unittest scripts.test_season_deck.AvailabilitySummary`.

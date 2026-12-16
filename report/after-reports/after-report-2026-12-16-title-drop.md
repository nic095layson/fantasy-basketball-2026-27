# After-report 2026-12-16: the title drop 27.1 → 24.8 traced, and the IL-return figure beside the headline (D2a)

Pull window: 2026-12-15 → 2026-12-16 (no pull: season/daily records 69de01f and 8dde5fa read only).

Runner impact: code-only. `daily_brief.py` and `title_watch.py` print one more figure; no prompt changes.

Pool rows touched: none

**Request (owner, 2026-12-16):** "Explain the title drop", then on the cards "Show both figures (Recommended)" (D2, from
the 12-15 title-jump report) and "Hold Queta" (no roster move; nothing logged).

**Method, as stated to the owner before the runs:** the same as the 12-15 title-jump report. A = the 12-15 morning
records (69de01f), B = the 12-16 morning records (8dde5fa). Each input is moved from B into A one at a time, through
the brief's own calls (`title_run.py`), at 10,000 seasons × seeds 2026 / 2027 on deck 4fcd92b. Only two inputs differ:
`data/league_state.json` and `data/season/pool_season.csv`. The schedule is unchanged (not a Monday), and so is the
simulator code (`git diff --quiet 69de01f 8dde5fa -- scripts/co_gm.py scripts/daily_brief.py`).

**Headline:** the −2.3 is not a real drop in the owner's outlook. It is the headline undoing the previous day's spike.
One rival, SNOWTIME WHITE WALKERS, moved Luka Doncic off its IL slot (−4.9 alone) and Jrue Holiday onto it (about
+3.1). The headline counts an IL player as absent for the rest of the season. The owner's own Q/D/O tags moved it 0.00:
the season simulator reads only the IL slot (D-IS-8). The brief's IL-return figure, which counts IL players back on
ESPN's dates, rose 19.5 → 21.5 → 24.7 over 12-14 to 12-16, while the headline went 22.6 → 27.1 → 24.8.
TEAM_WEEK_SHOCK is FRAGILE: +5.3 (no shock) / +3.2 (old 0.06) / -0.6 (0.13); weekly_availability is FRAGILE: -0.3 / +0.2 /
-2.3 / +2.2 (season sweep of 2026-12-14, deck 4fcd92b, `title-drop-2026-12-16/sweep_2026-12-14_season.json`). The
headline 24.8 ± 0.6 (MC) sits inside both bands.

## 1. The runs (EVIDENCE: `title-drop-2026-12-16/trace.json`, this session)

| Run (evidence: trace.json; owner's title share %, seeds 2026 / 2027) | Title | vs 12-15 |
|---|---|---|
| 12-15 state, 12-15 lines (reproduces the 12-15 brief, 27.1) | 27.08 | |
| 12-15 state, 12-16 lines | 27.52 | +0.44 |
| 12-16 state, 12-15 lines | 24.52 | −2.56 |
| 12-16 state, 12-16 lines (reproduces the 12-16 brief, 24.8) | 24.75 | −2.33 |
| SNOWTIME's 12-16 team only | 25.23 | −1.85 |
| Luka Doncic's slot only (IL → PG) | 22.14 | −4.94 |
| Looking Cool Joker's 12-16 team only | 27.19 | +0.11 |
| ANONG's 12-16 team only | 27.12 | +0.04 |
| Podz's 12-16 team only | 27.04 | −0.04 |
| The owner's 12-16 team only (statuses Q → O, D) | 27.08 | 0.00 |
| John's Cool Team, the six slot-only teams, the other state fields | 27.08 | 0.00 |
| 12-16 state with SNOWTIME held at 12-15 | 26.98 | −0.10 |

Split (each input's average marginal over both orders, so the parts sum to the move):
- league state −2.67, season lines +0.33 (sum −2.33, observed −2.33);
- inside the state, on the 12-15 lines: SNOWTIME −2.16, the other teams −0.41 (sum −2.56).
- Holiday's part is a difference of two runs (−1.85 − (−4.94) = +3.09), not a run of its own (INFERENCE).
- The other teams' −0.41 shows only together with SNOWTIME's change. All runs share their seeds, so part of it may be
  sampling noise; that was not measured (NOT-ATTEMPTED).

## 2. The build (D2a, owner pick "Show both figures")

| Change | Before | After |
|---|---|---|
| brief title line | `Title: 24.8% ± 0.6 (…)` | the same, then `· if IL players return on ESPN's dates ≈24.7% (scenario, not a forecast)` |
| title watch table and PASS line | the headline of both days and its change | a second column: the IL-return figure of both days and its change |

- Display only. The figure is read from `il_return.py`'s record, as the brief's scenario section already does. Nothing
  is simulated, and nothing is averaged into the headline.
- A brief without the record prints exactly as before (test).
- Tests red first (4 errors), then the kit suite of 1,403 passes.
- Replay on the real briefs:

| Day | Title watch now prints (evidence: replay of the season/daily briefs, this session) |
|---|---|
| 12-15 | title 22.6 → 27.1 (+4.5) beside the IL-return 19.5 → 21.5 (+2.0) |
| 12-16 | title 27.1 → 24.8 (−2.3) beside the IL-return 21.5 → 24.7 (+3.2) |

## 3. Bounds

- **Out of scope by design:** the method change (D2b, an IL player due back within 7 days counted as active); the
  deck page's title line; the waiver scan's title figures.
- **In scope and unverified:**
  - the −0.41 interaction may be partly noise (NOT-ATTEMPTED, §1);
  - the change is first seen live the morning after it merges.

## 4. Decisions for the owner

1. **Merge this PR on your word (Recommended).** It is display only, so it does not need to wait for a Monday.
2. Hold it until the 12-28 merges.

The day's other card, "Hold Queta", is recorded here; nothing is written to the decision log without your word.

## 5. Provenance

The main session of 2026-12-16, session model A. Records in `report/after-reports/title-drop-2026-12-16/`:
- `trace.json`, every run with its label;
- `title_run.py`, from the 12-15 title-jump report;
- `sweep_2026-12-14_season.json`, the bands quoted, copied from season/daily.

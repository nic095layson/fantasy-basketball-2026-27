# Box-score corrections: 7-day re-pull, red team and council (2026-12-02)

Owner ask (2026-12-02): "Re-pull the last 7 days to pick up ESPN corrections. If this Not Built is worth building,
implement. Run council deliberation and red team test to determine if necessary or not."

## Method

- Window: box-score days 2026-11-25 to 2026-12-01 (the owner's 7 days; 11-26 had no games).
- `box_pull.py` (with the disputed-cell flag of commit 92b6224) re-run for each day into scratch, both outlets,
  fetched 2026-12-02 about 17:36Z. Compared cell by cell to the pinned `data/actuals/<day>.json`.
- Red team (input sweep, proportional pass): season lines and the daily brief (title odds, waiver pairs) run on
  A = saved box scores, B = ESPN re-pulled, C = B with Basketball-Reference's value on every still-disputed cell.
  Same seeds in each run; A reproduced the live projections and the committed brief byte for byte (baseline check).

## Results (EVIDENCE: measured this session)

| Measure | Result |
|---|---|
| Cells ESPN corrected since the first pull | 12 (11-25: 2, 11-28: 4, 11-30: 6), each ±1 (stl, reb, one fga) |
| Corrections that moved to bref's first-pull value | 12 of 12 |
| Disputed cells at first pull → now | 17 → 5 of those still open; new disputes appear as one outlet lags (11-29: 0 → 2; 12-01 had no bref at first pull, 8 now) |
| Season lines, A → B | 2 players by 0.1: Jared McCain reb 3.2 → 3.3, Keon Ellis stl 1.1 → 1.0 |
| Season lines, A → C | adds Dominick Barlow stl +0.1 |
| Title odds, A → C | 17.3% → 17.3% |
| Top waiver pair (Champagnie for Washington), A → C | +1.4 → +1.5 title points; top-3 order unchanged |
| Board value per game, A → C | about 0.02 |

Tier: ROBUST. The box-score source treatment has a structural band of 0.0 on the title headline and +0.1 on the
top pair, both inside the ±0.7 sampling error; no decision flips.

## Council (5 roles): 3–2 against an automatic correction step

- For no-build: Contrarian (adding Basketball-Reference crawling risks the cross-check), First Principles (12 ±1 cells
  in about 16,000 are absorbed by the priors), Executor (box pull is a fatal step; more fetches add failure points
  for no measured gain).
- Against: Outsider and Expansionist, who want a weekly, non-fatal, ESPN-only re-pull for record integrity. Their vote
  flips if corrections grow past a few per week, or if a disputed cell decides one of David's categories in a week the
  card must rebuild from box scores.

## What was done

- The re-pulled days were written to `data/actuals/` (ESPN's corrected values, disputed cells flagged). Each line's
  `pool_name` was kept as first pinned, so pool membership on those days is unchanged; only stat cells, the
  reconciliation and the fetch receipts changed. Today's already-built season lines, brief and deck were not rebuilt;
  the next morning run reads the corrected files.
- Nothing automatic was built.

## Open for the owner

- Re-measure in about 4 weeks (around 2026-12-30) with the same comparison; the counts above are the baseline.

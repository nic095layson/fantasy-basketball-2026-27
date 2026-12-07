# Two deck panels removed: FAAB winning bids and the start/sit ledger (2026-12-07)

Pull window: 2026-12-07 → 2026-12-07 (no pull: kit main ee740e5, read only).

**Owner's request, verbatim.** 2026-11-25, cleanup audit pick "Remove the 2 deck panels" (he does not use them); 2026-12-07, week-8 build list pick "Remove 2 deck panels".

**Method up front.** Stated to the owner before the change: display only. Red-first tests that the two panels are absent, then the two render blocks removed from `scripts/season_deck.py`. The data behind them (`D.faab`, `D.lineup_scorecard`) is still built and carried in the page; nothing upstream changes.

**Verdict. The League tab no longer draws "FAAB: winning bids" and the Week tab no longer draws "Start/sit calls — followed, and how the night went". Saves no tokens (display only), as the owner was told on 2026-11-25.**

Runner impact: code-only (the morning and afternoon deck build draws two fewer panels; no step, record or prompt changes).

Pool rows touched: none

## 1. Tests

| Test (`scripts/test_season_deck.py`) | Before the change | After |
|---|---|---|
| `LineupCard` (2): no "Start/sit calls" with or without a ledger record | 2 failures | pass |
| `FaabBids` (2): the bids stay in the page data; no "winning bids" text on the League tab | 1 failure | pass |
| `AbsentInputs`: the absent-input note no longer names the removed panel's file | 1 failure (expected the old note) | pass |

Full suite: 1,358 tests OK (2 skipped).

## 2. Bounds

Out of scope by design: the data builders (`faab_bids`, the lineup scorecard read) and `lineup_log.py` are untouched, so the ledger keeps filling; removing them too is a separate change if wanted.

In scope and unverified: the live deck page was not republished from this branch (it publishes from main in the morning run).

## 3. Next steps (owner decisions)

1. Merge this pull request on your word; the next morning run publishes the page without the two panels.

## 4. Provenance

Session of 2026-12-07 (session model A, continuing the Main session; branch `claude/deck-two-panels`). Re-verify: `python3 -m unittest scripts.test_season_deck.LineupCard scripts.test_season_deck.FaabBids`.

## Title watch — 2026-12-22

| | title share | if IL players return on ESPN's dates |
|---|---|---|
| 2026-12-21 | 21.9% | 26.9% |
| 2026-12-22 | 21.4% | 25.8% |
| change | -0.5 (band ±0.8) | -1.1 |

The second column is a scenario (IL players back on ESPN's dates), not a forecast. A short IL stash counts for the rest of the season in the headline, and only until ESPN's return date here.

**Method change between the two runs.** The two figures were not made the same way:

- constant status_feed.TIERS: {'None': ['healthy', 1.0], 'Q': ['questionable', 0.5], 'O': ['out', 0.0], 'P': ['probable', 0.75], 'NA': ['not active', 0.0], 'D': ['doubtful', 0.25]} to {'None': ['healthy', 1.0], 'Q': ['questionable', 0.5], 'O': ['out', 0.0], 'P': ['probable', 0.75], 'NA': ['not active', 0.0], 'D': ['doubtful', 0.25], 'OFS': ['out for season', 0.0]}
- constant status_feed.MIN_ROWS added
- constant usage_line.HALF_LIFE added
- constant usage_line.PRIOR_GAMES added
- constant usage_line.MIN_PRIOR_MP added

**Like for like.** The same change on today's engine, one input at a time (each row is a run of the simulator; a step smaller than about ±0.8 is noise):

| step | change | title share after |
|---|---|---|
| the 2026-12-21 brief | | 21.9% |
| the engine and its constants, on the earlier run's inputs | +0.0 | 21.9% |
| rosters and results recorded since | -0.1 | 21.8% |
| the lines file (line method and the day's games) | -0.4 | 21.4% |

The net change is within the band; the steps above show what it is made of.

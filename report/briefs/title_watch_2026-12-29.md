## Title watch — 2026-12-29

| | title share | if IL players return on ESPN's dates |
|---|---|---|
| 2026-12-28 | 23.3% | 25.7% |
| 2026-12-29 | 20.1% | 22.3% |
| change | -3.2 (band ±0.8) | -3.5 |

The second column is a scenario (IL players back on ESPN's dates), not a forecast. A short IL stash counts for the rest of the season in the headline, and only until ESPN's return date here.

**Method change between the two runs.** The two figures were not made the same way:

- constant arena.weekly_availability: {'healthy': 0.8, 'mild': 0.79, 'risk': 0.65, 'recovery': 0.0, 'out': 0.0} to {'healthy': 0.75, 'mild': 0.64, 'risk': 0.59, 'recovery': 0.0, 'out': 0.0}

**Like for like.** The same change on today's engine, one input at a time (each row is a run of the simulator; a step smaller than about ±0.8 is noise):

| step | change | title share after |
|---|---|---|
| the 2026-12-28 brief | | 23.3% |
| the engine and its constants, on the earlier run's inputs | -1.9 | 21.4% |
| rosters and results recorded since | -1.3 | 20.1% |
| the lines file (line method and the day's games) | -0.1 | 20.1% |

**The title share moved by more than the band.** What changed between the two runs:

- METHOD CHANGE: constant arena.weekly_availability: {'healthy': 0.8, 'mild': 0.79, 'risk': 0.65, 'recovery': 0.0, 'out': 0.0} to {'healthy': 0.75, 'mild': 0.64, 'risk': 0.59, 'recovery': 0.0, 'out': 0.0}; part or all of the move is the method, not the league.
- 3 kit merge(s): #337 from nic095layson/claude/sim-tiers-0p75-0p59; #360 from nic095layson/claude/three-fixes-2026-12-28; #361 from nic095layson/claude/blissful-wozniak-761ddf.
- 3 team(s) changed rosters: SNOWTIME WHITE WALKERS: added Jordan Goodwin, dropped Zaccharie Risacher; Booker T Floppers: to IL Keegan Murray, off IL Damian Lillard; Looking Cool Joker!: added Gui Santos, dropped Alex Caruso.

The walk above splits the move between the engine, the rosters and the lines; inside a step it does not split further.

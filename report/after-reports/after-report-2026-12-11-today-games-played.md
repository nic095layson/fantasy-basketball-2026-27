# Today tab: games played per team and per player on the matchup board (2026-12-11)

Pull window: 2026-12-11 → 2026-12-11 (no pull: kit main d7da4cb1; records branch season/daily read only, 12-11 morning records).

**Owner's request (2026-12-11).** "On the season deck "Today" tab, can you please add Total Games played per team (My team vs opponent) and how many number of games played by each player thus far in the week matchup?"

**Method up front.** Stated to the owner before the edit: display only, from the morning run's existing record. A game counts when it was played in an active slot, the same rule the board's stats already use; bench and IL games are not counted. Team GP = `week_matchup.games.{me,opp}.to_date_counted`; when that block is absent, the sum of the player rows plus departed players' games. A team total that differs from its rows is named in a note, never hidden.

**Verdict. The matchup board now carries a GP column: per team in the category table, per player on both sides of the player table, and in each TOTAL row. A deck built from the 12-11 records reads 50 (you) vs 38 (ROOKS FTW); every player's GP sums to his team's total (EVIDENCE: browser read of the built deck, scratchpad, 2026-12-11; per-player cells Spencer 4 … Jerome 3, Peterson 4 … Boozer 0).**

Runner impact: code-only (the deck renderer changes; the Runner's prompts and steps do not).

Pool rows touched: none

## 1. Checks

| check | result |
|---|---|
| New tests (5, `MatchupBoard`) before the edit | 4 FAIL, 1 already passing (phone width) |
| Same tests after | 12/12 board tests OK |
| Full suite | 1,372 OK (2 skipped) |
| 12-11 deck build | SEASON DECK: PASS, 0 page errors |
| Browser read, 1280px and 400px | 0 errors; page overflow 0 at both widths |

## 2. Bounds

Out of scope by design: the Week tab (no GP added there); games remaining (already on the Week card); any change to how games are counted.

A player on the bench today can show games, because GP counts the days he was in an active slot earlier in the week (e.g. Haliburton 2, McDaniels 3 on 12-11). That is the board's existing rule, the same one its stats follow.

## 3. Next steps (owner decisions)

1. Merge this pull request on your word. It is a display change with no method change, so the Monday-landing rule (RULES.md rule 12) is the owner's call.

## 4. Provenance

Session of 2026-12-11 (session model A, Main session; branch `claude/today-games-played`). Re-verify: `python3 -m unittest test_season_deck.MatchupBoard` from `scripts/`.

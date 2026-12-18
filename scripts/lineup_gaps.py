#!/usr/bin/env python3
"""Lineup gaps (owner 2026-12-02, "Backfill lineups"): the days of the current week, before yesterday, for which a
team's locked Yahoo lineup (Flaim get_roster with as_of_date) is pinned in no morning pull. Record only: it reads
the pins and prints what to pull; the morning run makes the calls, and league_live pins whatever dated lineups the
transcript holds (flaim_live.keep_daily), so a backfilled day is read by week_matchup's rebuild and manager_log.

Why: on 2026-12-01 the morning Flaim pull stopped on a timeout, so the lineups of 2026-11-30 were never pinned. The
week card's rebuild then counted that day from today's roster by the daily-fill rule, which counts a player his
manager benched (AJ Dybantsa, 17 points for ROOKS FTW), and the manager log has no 2026-11-30.

Window: the current week (co_gm.week_of) from its first day to the day before yesterday. Yesterday is excluded
because the standing morning step pulls it; a yesterday that fails shows here the next morning. Earlier weeks are out
of scope (the rebuild reads only this week). Only morning pins (pull_<date>.json) count, as in week_matchup.

    python3 scripts/lineup_gaps.py --date 2026-12-02 [--pin-dir data/source/flaim]
Prints 'LINEUP GAPS: PASS — ...' and one 'BACKFILL <date> teams <ids>' line per day to pull (team ids 1-12, the
get_roster team_id), or 'none'.
"""
import argparse
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import week_matchup as W  # noqa: E402

N_TEAMS = 12


def gaps(date, pin_dir):
    """(week, ws, we, {day: [missing team ids]}) for the days ws..date-2."""
    wk, ws, we = W.CG.week_of(date)
    last = (datetime.date.fromisoformat(date) - datetime.timedelta(days=2)).isoformat()
    pinned = W.week_lineups(os.path.join(pin_dir, f"pull_{date}.json"), ws, date, by="key")
    out = {}
    day = datetime.date.fromisoformat(ws)
    while day.isoformat() <= last:
        d = day.isoformat()
        missing = [i for i in range(1, N_TEAMS + 1)
                   if d not in (pinned.get(f"{W.FL.LEAGUE_KEY}.t.{i}") or {})]
        if missing:
            out[d] = missing
        day += datetime.timedelta(days=1)
    return wk, ws, we, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--pin-dir", default=W.PULLS)
    a = ap.parse_args()
    wk, ws, we, out = gaps(a.date, a.pin_dir)
    print(f"LINEUP GAPS: PASS — week {wk} ({ws}..{we}), days before yesterday checked: "
          + (f"{len(out)} day(s) to backfill" if out else "none"))
    for d, teams in out.items():
        print(f"BACKFILL {d} teams {','.join(map(str, teams))}")


if __name__ == "__main__":
    main()

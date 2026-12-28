#!/usr/bin/env python3
"""Tests for scripts/lineup_gaps.py (owner 2026-12-02, "Backfill lineups"): a day of the current week before
yesterday with no pinned dated lineup is listed per missing team; a pinned day is not; yesterday is never listed.

    python3 scripts/test_lineup_gaps.py
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lineup_gaps as G  # noqa: E402

KEY = G.W.FL.LEAGUE_KEY


def pin(dirpath, date, daily):
    """A minimal morning pin: a Flaim pull with only dated lineups ({team id: [days]})."""
    body = {"source": "flaim", "league_key": KEY, "rosters": {}, "matchups": {},
            "daily": {f"{KEY}.t.{i}": {d: {"teamKey": f"{KEY}.t.{i}", "teamName": f"T{i}", "players": []}
                                       for d in days} for i, days in daily.items()}}
    with open(os.path.join(dirpath, f"pull_{date}.json"), "w") as f:
        json.dump(body, f)


class Gaps(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_day_lists_every_team(self):
        pin(self.d, "2026-12-02", {i: ["2026-12-01"] for i in range(1, 13)})
        wk, ws, we, out = G.gaps("2026-12-02", self.d)
        self.assertEqual((wk, ws), (7, "2026-11-30"))
        self.assertEqual(out, {"2026-11-30": list(range(1, 13))})

    def test_earlier_pin_this_week_counts(self):
        pin(self.d, "2026-12-01", {i: ["2026-11-30"] for i in range(1, 13)})
        pin(self.d, "2026-12-03", {i: ["2026-12-02"] for i in range(1, 13)})
        self.assertEqual(G.gaps("2026-12-03", self.d)[3], {"2026-12-01": list(range(1, 13))})

    def test_one_team_short(self):
        pin(self.d, "2026-12-03", {i: ["2026-11-30", "2026-12-01"] for i in range(1, 12)})
        self.assertEqual(G.gaps("2026-12-03", self.d)[3], {"2026-11-30": [12], "2026-12-01": [12]})

    def test_yesterday_and_first_day_of_week(self):
        self.assertEqual(G.gaps("2026-12-01", self.d)[3], {})   # 11-30 is yesterday
        self.assertEqual(G.gaps("2026-11-30", self.d)[3], {})   # first day of the week

    def test_pm_pins_do_not_count(self):
        pin(self.d, "2026-12-01", {})
        os.rename(os.path.join(self.d, "pull_2026-12-01.json"), os.path.join(self.d, "pull_2026-12-01_pm.json"))
        pin(self.d, "2026-12-01", {})
        with open(os.path.join(self.d, "pull_2026-12-01_pm.json"), "w") as f:
            json.dump({"source": "flaim", "daily": {f"{KEY}.t.{i}": {"2026-11-30": {"teamKey": f"{KEY}.t.{i}"}}
                                                    for i in range(1, 13)}}, f)
        self.assertEqual(G.gaps("2026-12-02", self.d)[3], {"2026-11-30": list(range(1, 13))})


if __name__ == "__main__":
    unittest.main()

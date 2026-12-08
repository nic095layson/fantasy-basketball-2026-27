#!/usr/bin/env python3
"""The league schedule file and league_sim.py --schedule (plan 2026-10-15 §4 B2).

data/league_schedule.json holds the owner's 17 opponents (owner message pinned in
data/source/). league_sim.py --schedule must play seat 10 against the listed opponent in
every simulated week and record that it did.

    python3 scripts/test_schedule.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECK = os.environ.get("DECK_REPO") or os.path.join(KIT, "..", "yahoo-fantasy-basketball")
SCHED = os.path.join(KIT, "data", "league_schedule.json")
SETTINGS = os.path.join(KIT, "data", "league_settings.json")
STATE = os.path.join(DECK, "arena", "data", "states", "draft_state_100.json")


class ScheduleFile(unittest.TestCase):
    def test_matches_settings(self):
        s, st = json.load(open(SCHED)), json.load(open(SETTINGS))
        self.assertEqual(s["regular_season_weeks"], st["regular_season_weeks"]["value"])
        self.assertEqual(s["playoff_weeks"], st["playoffs"]["value"]["weeks"])
        self.assertEqual([o["week"] for o in s["owner_opponents"]], list(range(1, s["regular_season_weeks"] + 1)))

    def test_every_other_team_appears_and_never_self(self):
        s = json.load(open(SCHED))
        seats = [o["seat"] for o in s["owner_opponents"]]
        self.assertNotIn(s["owner_seat"], seats)
        self.assertEqual(set(seats), set(range(1, 13)) - {s["owner_seat"]})


class LeagueSimSchedule(unittest.TestCase):
    def test_owner_plays_the_listed_opponent_every_week(self):
        seasons = 20
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "sim.json")
            p = subprocess.run([sys.executable, "arena/mocks/league_sim.py", STATE, "v69", str(seasons), "7", out,
                                "--schedule", SCHED], cwd=DECK, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr[-2000:])
            rec = json.load(open(out))
        sched = json.load(open(SCHED))
        weeks = sched["regular_season_weeks"]
        # 2026-10-26 (#196): the weeks already final in "played" are not simulated, so the owner's opponent is honoured
        # in the remaining weeks only
        self.assertEqual(rec["schedule"]["owner_seat"], 10)
        self.assertEqual(rec["schedule"]["honored"], seasons * (weeks - len(sched.get("played") or {})))
        self.assertEqual(rec["weeks"], weeks)



GAMES = os.path.join(KIT, "report", "schedule", "games-2026-27.csv")


class CupWindowGames(unittest.TestCase):
    """Owner pick 2026-12-07 ("Cup-window schedule fix"): the dated schedule held no game from 2026-12-04 to
    2026-12-11, so every reader of games-2026-27.csv (the brief's today column, games left, the week card) missed
    the window's real games. Once the NBA dates them, every team plays at least two dated games in the window."""

    def test_every_team_has_two_dated_window_games(self):
        import csv
        per = {}
        teams = set()
        for r in csv.DictReader(open(GAMES)):
            teams.update((r["visitor"], r["home"]))
            if "2026-12-04" <= r["date"] <= "2026-12-11":
                for t in (r["visitor"], r["home"]):
                    per[t] = per.get(t, 0) + 1
        self.assertEqual(len(teams), 30)
        short = sorted(t for t in teams if per.get(t, 0) < 2)
        self.assertEqual(short, [], "teams with fewer than 2 dated games in the Cup window: %s" % short)

class Dec02Dates(unittest.TestCase):
    """Owner pick 2026-12-07 ("Fix in a new PR"): IND@ATL and TOR@SAS were played 2026-12-02 (box scores
    /boxscores/202612020ATL.html and 202612020SAS.html, data/actuals/2026-12-02.json on season/daily), but the
    schedule dated them 2026-12-03."""

    def test_ind_atl_and_tor_sas_dated_dec_02(self):
        import csv
        dates = {(r["visitor"], r["home"], r["date"]) for r in csv.DictReader(open(GAMES))
                 if r["date"] in ("2026-12-02", "2026-12-03")}
        for v, h in (("IND", "ATL"), ("TOR", "SAS")):
            self.assertIn((v, h, "2026-12-02"), dates)
            self.assertNotIn((v, h, "2026-12-03"), dates)

if __name__ == "__main__":
    unittest.main(verbosity=2)

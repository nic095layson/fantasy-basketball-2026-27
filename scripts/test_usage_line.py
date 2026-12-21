#!/usr/bin/env python3
"""Tests for usage_line.py (owner 2026-12-21, cards "Basketball-Reference (Recommended)", "Shadow candidate now
(Recommended)", "Match minutes line (Recommended)"). Arithmetic by hand."""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import usage_line as UL  # noqa: E402


def g(poss, mn=30, team_poss=100.0, team_min=240.0):
    """One game: his possessions used, his minutes, and his team's possessions and minutes in that game."""
    return dict(poss=poss, min=mn, team_poss=team_poss, team_min=team_min)


class Usage(unittest.TestCase):
    # in a 30-minute game the team ran 100 x 30 / 48 = 62.5 possessions while he was on: 12.5 used = 20.0 usage
    def test_one_game_usage_matches_the_form_board_formula(self):
        u, n = UL.recent_usage([g(12.5)], half_life=5.0)
        self.assertAlmostEqual(u, 20.0); self.assertAlmostEqual(n, 1.0)

    def test_recent_games_weigh_more(self):
        # newest last: an old game at 20 usage, the newest at 30; at half-life 1 the old game counts half
        u, n = UL.recent_usage([g(12.5), g(18.75)], half_life=1.0)
        self.assertAlmostEqual(n, 1.5)
        self.assertAlmostEqual(u, 100 * (0.5 * 12.5 + 18.75) / (1.5 * 62.5))   # 26.67

    def test_no_minutes_no_usage(self):
        self.assertEqual(UL.recent_usage([g(0, mn=0)], half_life=5.0), (None, 0.0))


class Ratio(unittest.TestCase):
    def test_no_games_is_ratio_one(self):
        self.assertEqual(UL.ratio(22.0, [], half_life=5.0, prior_games=3.0, stats_prior=12.0), 1.0)

    def test_steady_usage_at_the_prior_is_ratio_one(self):
        log = [g(13.75)] * 10                                                    # 22.0 every game
        self.assertAlmostEqual(UL.ratio(22.0, log, half_life=5.0, prior_games=3.0, stats_prior=12.0), 1.0)

    def test_a_usage_jump_lifts_the_ratio(self):
        # 10 games at 20, then 3 at 30 (a teammate out): the forecast trusts the recent games more than the blend does
        log = [g(12.5)] * 10 + [g(18.75)] * 3
        r = UL.ratio(20.0, log, half_life=5.0, prior_games=3.0, stats_prior=12.0)
        self.assertGreater(r, 1.0)
        recent, n = UL.recent_usage(log, 5.0)
        season = 100 * (10 * 12.5 + 3 * 18.75) / (13 * 62.5)
        forecast = (3.0 * 20.0 + n * recent) / (3.0 + n)
        implicit = (12.0 * 20.0 + 13 * season) / (12.0 + 13)
        self.assertAlmostEqual(r, forecast / implicit)

    def test_no_prior_is_none(self):
        self.assertIsNone(UL.ratio(None, [g(12.5)], half_life=5.0, prior_games=3.0, stats_prior=12.0))


class Build(unittest.TestCase):
    def test_only_points_move_and_unscaled_players_are_named(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "pool.csv")
            with open(p, "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f, lineterminator="\n"); w.writerow(["player", "fga", "pts", "reb"])
                w.writerow(["A", "15.0", "20.0", "5.0"]); w.writerow(["B", "10.0", "12.0", "4.0"])
            logs = {"A": [g(12.5)] * 10 + [g(18.75)] * 3}
            out = UL.build(p, {"A": 20.0}, logs, half_life=5.0, prior_games=3.0, stats_prior=12.0)
            a, b = out["rows"]
            r = out["detail"]["A"]["ratio"]
            self.assertAlmostEqual(float(a["pts"]), round(20.0 * r, 1))
            self.assertEqual((a["fga"], a["reb"]), ("15.0", "5.0"))
            self.assertEqual(b, dict(player="B", fga="10.0", pts="12.0", reb="4.0"))
            self.assertEqual(out["unscaled"], ["B"])


class Prior(unittest.TestCase):
    def test_prior_needs_the_minutes_floor(self):
        rows = [dict(player="A", usg_pct=25.0, mp=UL.MIN_PRIOR_MP), dict(player="B", usg_pct=30.0, mp=UL.MIN_PRIOR_MP - 1)]
        out = UL.prior_usage(["A", "B"], rows, aliases={})
        self.assertEqual(out, {"A": 25.0})

    def test_the_committed_prior_file_parses(self):
        rows = UL.read_prior()
        self.assertGreater(len(rows), 500)
        self.assertTrue(all(0 <= r["usg_pct"] <= 100 for r in rows))


class Cli(unittest.TestCase):
    def test_runs_end_to_end_on_a_tiny_season(self):
        with tempfile.TemporaryDirectory() as d:
            act = os.path.join(d, "act"); os.makedirs(act)
            players = [dict(name="A", pool_name="A", team="DEN", game="g1", min=30, fga=10, fta=5, tov=2, pts=25),
                       dict(name="Z", pool_name="Z", team="DEN", game="g1", min=210, fga=70, fta=10, tov=12, pts=80)]
            with open(os.path.join(act, "2026-12-01.json"), "w") as f:
                json.dump(dict(date="2026-12-01", games=[dict(espn_id="g1", season_type=2)], players=players), f)
            for name, hdr in (("pool.csv", "player"), ("kit.csv", "name")):
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write(f"{hdr},pts\nA,20.0\n")
            prior = os.path.join(d, "prior.csv")
            with open(prior, "w", encoding="utf-8") as f:
                f.write("player,bref_id,team,games,mp,usg_pct\nA,a01,DEN,70,2000,20.0\n")
            out = os.path.join(d, "out")
            r = subprocess.run([sys.executable, os.path.join(HERE, "usage_line.py"), "--date", "2026-12-02", "--actuals", act,
                                "--pool", os.path.join(d, "pool.csv"), "--kit", os.path.join(d, "kit.csv"), "--prior", prior,
                                "--out-dir", out], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("USAGE LINE: PASS", r.stdout)
            for f in ("pool_season_usg.csv", "projections_season_usg.csv", "usage_line_2026-12-02.json"):
                self.assertTrue(os.path.exists(os.path.join(out, f)), f)


if __name__ == "__main__":
    unittest.main()

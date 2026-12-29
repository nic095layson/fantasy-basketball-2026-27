#!/usr/bin/env python3
"""Red-first tests for scripts/accuracy_week.py (owner 2026-10-27, "Weekly accuracy card ... build all four parts"):
each finished week graded on the player lines, the availability tiers, the owner's forecasts and every matchup's
pre-week forecast, appended to report/accuracy.json. Every expected figure is worked by hand from the fixture.

    python3 scripts/test_accuracy_week.py
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import accuracy_week as AW  # noqa: E402


def box(pts, reb=0, ast=0, stl=0, blk=0, tpm=0, tov=0, fgm=0, fga=0, ftm=0, fta=0, team="AAA", game="g"):
    return dict(pts=pts, reb=reb, ast=ast, stl=stl, blk=blk, tpm=tpm, tov=tov, fgm=fgm, fga=fga, ftm=ftm, fta=fta, team=team, game=game)


def line(pts, fg=0.5, fga=10.0, ft=0.8, fta=2.0, **k):
    d = dict(pts=pts, reb=0.0, ast=0.0, stl=0.0, blk=0.0, tpm=0.0, tov=0.0, fg_pct=fg, fga=fga, ft_pct=ft, fta=fta)
    d.update(k); return d


class AutoAvailable(unittest.TestCase):
    def test_an_unrostered_auto_row_is_left_out_and_a_rostered_one_is_kept(self):   # owner 2026-12-22
        import season_lines
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "l.csv")
            with open(p, "w") as f:
                f.write(f"player,note\nA,\nB,{season_lines.AVAILABLE_NOTE} no pool row\nC,auto: rostered no pool row\n")
            self.assertEqual(sorted(AW._lines(p)), ["A", "C"])


class Lines(unittest.TestCase):
    def test_bias_error_and_ranking_per_category(self):
        lines = {"A": line(20), "B": line(10), "C": line(5)}
        games = {"A": [box(18), box(22)], "B": [box(8), box(8)], "C": [box(6), box(4)], "D": [box(9), box(9)]}  # D: no line
        g = AW.grade_lines(lines, games, min_games=2)
        p = g["cats"]["pts"]
        self.assertEqual(g["players"], 3)
        self.assertAlmostEqual(p["proj"], 35 / 3); self.assertAlmostEqual(p["actual"], 33 / 3)
        self.assertAlmostEqual(p["bias_pct"], 100 * (35 / 3 - 33 / 3) / (33 / 3))
        self.assertAlmostEqual(p["mae"], (0 + 2 + 0) / 3)
        self.assertAlmostEqual(p["rank_corr"], 1.0)

    def test_one_game_players_are_left_out(self):
        g = AW.grade_lines({"A": line(20), "B": line(10)}, {"A": [box(20)], "B": [box(9), box(11)]}, min_games=2)
        self.assertEqual(g["players"], 1)

    def test_percentages_are_pooled_makes_over_attempts(self):
        lines = {"A": line(10, fg=0.5, fga=10.0), "B": line(10, fg=0.4, fga=30.0)}
        games = {"A": [box(10, fgm=6, fga=10), box(10, fgm=4, fga=10)], "B": [box(10, fgm=12, fga=30), box(10, fgm=12, fga=30)]}
        f = AW.grade_lines(lines, games, min_games=2)["pct"]["fg_pct"]
        self.assertAlmostEqual(f["proj"], (0.5 * 10 + 0.4 * 30) / 40)
        self.assertAlmostEqual(f["actual"], (6 + 4 + 12 + 12) / (10 + 10 + 30 + 30))
        self.assertEqual(f["attempts"], 80)


class Availability(unittest.TestCase):
    def test_share_of_team_games_played_by_assumed_tier(self):
        tier = {"A": 0.88, "B": 0.88, "C": 0.75, "D": 0.0}
        team = {"A": "X", "B": "Y", "C": "X", "D": "Y"}
        played = {"A": 3, "B": 2, "C": 1}
        team_games = {"X": 3, "Y": 4}
        a = AW.grade_availability(tier, team, played, team_games)
        self.assertEqual(a["0.88"], dict(assumed=0.88, played=5, team_games=7, share=5 / 7))
        self.assertEqual(a["0.75"], dict(assumed=0.75, played=1, team_games=3, share=1 / 3))
        self.assertEqual(a["0.00"]["played"], 0)


class TierNames(unittest.TestCase):
    """D-AV-1 (owner 2026-12-15, "Re-fit to measured, Monday"): healthy moves to 0.75, the value risk had before
    2026-11-16, so a row keyed by value alone cannot say its tier; each row carries the tier name of its week's engine."""
    def test_each_row_is_keyed_by_its_tier_name(self):
        # owner 2026-12-15 "Set to 0.75, = healthy": healthy and mild share 0.75, so a row keyed by value would merge them
        tier = {"A": 0.75, "C": 0.59, "M": 0.75, "D": 0.0}
        team = {n: "X" for n in tier}
        a = AW.grade_availability(tier, team, {"A": 2, "C": 1, "M": 1}, {"X": 3},
                                  names={"A": "healthy", "C": "risk", "M": "mild", "D": "out"})
        self.assertEqual({k: (r["tier"], r["assumed"], r["played"]) for k, r in a.items()},
                         {"healthy": ("healthy", 0.75, 2), "risk": ("risk", 0.59, 1), "mild": ("mild", 0.75, 1),
                          "out": ("out", 0.0, 0)})

    def test_the_names_are_read_from_the_live_engine(self):
        import co_gm as CG
        n = AW.tier_names(CG.arena, {"A": {"note": ""}, "C": {"note": "inj-knee-risk"}, "M": {"note": "inj-acl-mild"},
                                     "D": {"note": "out-season"}})
        self.assertEqual(n, {"A": "healthy", "C": "risk", "M": "mild", "D": "out"})


class ActiveSlots(unittest.TestCase):
    """D-AV-2 (owner 2026-12-28, "1": the availability settings measured on active-roster players): the simulator plays
    active fantasy slots only (an IL player counts zero, D-IS-8), so a tier's share is graded on the players on active
    slots in the Sunday snapshot. The whole-pool rows stay beside it: they are what the draft boards are compared with."""
    def setUp(self):
        import csv
        self.d = tempfile.mkdtemp()
        rows = [("Starter", "X", ""), ("Hurt On IL", "X", ""), ("Risky", "Y", "inj-knee-risk"), ("Free Agent", "Y", ""), ("Traded", "OLD", "")]
        with open(os.path.join(self.d, "lines_week3.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["player", "team", "note"]); w.writeheader()
            w.writerows(dict(player=n, team=t, note=k) for n, t, k in rows)
        slot = lambda n, s, tm: dict(player=n, slot=s, pool_team=tm)
        json.dump(dict(teams=[dict(seat=1, players=[slot("Starter", "PG", "X"), slot("Hurt On IL", "IL", "X"), slot("Traded", "BN", "Y")]),
                              dict(seat=2, players=[slot("Risky", "C", "Y"), slot("No Line", "BN", "Y")])]),
                  open(os.path.join(self.d, "state_week3.json"), "w"))
        self.games = {"Starter": [box(10)] * 3, "Risky": [box(5)], "Free Agent": [box(9)] * 4, "Traded": [box(7)] * 2}
        self.team_games = {"X": 3, "Y": 4}

    def test_only_active_slots_count_each_by_that_sundays_tag(self):
        import co_gm as CG
        a = AW.active_availability(3, self.games, self.team_games, CG.arena, self.d)
        # healthy: Starter 3 of X's 3 and Traded 2 of 4 (his club in the snapshot, not the line's); the IL player, the free agent
        # and a player with no line are not in it. risk: Risky 1 of 4
        self.assertEqual({k: (r["played"], r["team_games"]) for k, r in a.items()}, {"healthy": (5, 7), "risk": (1, 4)})
        self.assertEqual(a["healthy"]["assumed"], CG.arena.WEEKLY_TIERS["healthy"]); self.assertEqual(a["risk"]["tier"], "risk")

    def test_a_player_the_box_pull_spells_another_way_is_counted(self):
        # 2026-12-29: the box pull files a line under the kit file's spelling, the rosters carry Yahoo's. Joined as written,
        # eleven active players of weeks 1-9 (211 games) read as never playing: healthy 0.846 for 0.894
        import co_gm as CG
        with open(os.path.join(self.d, "lines_week3.csv"), "a") as f:
            f.write("Michael Porter Jr.,X,\nCameron Johnson,Y,\n")
        st = json.load(open(os.path.join(self.d, "state_week3.json")))
        st["teams"][0]["players"] += [dict(player=n, slot="SF", pool_team=t) for n, t in (("Michael Porter Jr.", "X"), ("Cameron Johnson", "Y"))]
        json.dump(st, open(os.path.join(self.d, "state_week3.json"), "w"))
        games = dict(self.games, **{"Michael Porter Jr": [dict(box(20), name="Michael Porter Jr.")] * 3, "Cam Johnson": [dict(box(12), name="Cameron Johnson")] * 4})
        a = AW.active_availability(3, games, self.team_games, CG.arena, self.d)
        self.assertEqual((a["healthy"]["played"], a["healthy"]["team_games"]), (5 + 3 + 4, 7 + 3 + 4))

    def test_a_week_without_a_snapshot_has_no_row(self):
        import co_gm as CG
        self.assertIsNone(AW.active_availability(4, self.games, self.team_games, CG.arena, self.d))

    def test_the_weeks_row_carries_every_week_so_far_each_at_what_that_week_assumed(self):
        import co_gm as CG
        rec = {"weeks": {"3": {"availability": {"0.80": dict(assumed=0.80, played=1, team_games=2, share=0.5),
                                                "0.65": dict(assumed=0.65, played=1, team_games=2, share=0.5)}},
                         "4": {"availability": {"healthy": dict(tier="healthy", assumed=0.75, played=1, team_games=2, share=0.5)}}}}
        load = lambda w: (self.games, self.team_games)
        h = AW.active_history(5, rec, load, CG.arena, self.d)
        self.assertEqual(sorted(h), ["3"])                       # weeks 4 and 5 have no snapshot here
        self.assertEqual((h["3"]["healthy"]["assumed"], h["3"]["risk"]["assumed"]), (0.80, 0.65))
        self.assertEqual(h["3"]["healthy"]["played"], 5)

    def test_a_recovery_player_on_an_active_slot_carries_that_weeks_zero(self):
        # the real weeks 1-9 hold one (22 club games): those rows are keyed "0.00", which is out and recovery alike
        import co_gm as CG, fit_constants as FC
        with open(os.path.join(self.d, "lines_week3.csv"), "a") as f:
            f.write("Back Early,Y,inj-achilles-recovery\n")
        st = json.load(open(os.path.join(self.d, "state_week3.json")))
        st["teams"][1]["players"].append(dict(player="Back Early", slot="SG", pool_team="Y")); json.dump(st, open(os.path.join(self.d, "state_week3.json"), "w"))
        rec = {"weeks": {"3": {"availability": {"0.80": dict(assumed=0.80, played=1, team_games=2, share=0.5),
                                                "0.00": dict(assumed=0.0, played=0, team_games=2, share=0.0)}}}}
        h = AW.active_history(4, rec, lambda w: (dict(self.games, **{"Back Early": [box(3)] * 2}), self.team_games), CG.arena, self.d)
        self.assertEqual((h["3"]["recovery"]["assumed"], h["3"]["recovery"]["played"]), (0.0, 2))
        self.assertIsNone(h["3"]["risk"]["assumed"])                       # a tier that week's record does not name: no guess
        a = FC.availability_pool([h["3"]], live=dict(healthy=0.85, mild=0.64))
        self.assertIsNone(a["risk"]["live_within_2se"]); self.assertEqual(a["recovery"]["live"], 0.0)
        self.assertIn("| 3 | risk | – |", AW.render({"weeks": {"4": dict(lines=dict(preseason=dict(players=1, cats={})), owner={}, matchups={}, availability={},
                                                                          availability_active=h)}}))

    def test_the_card_prints_the_active_rows_under_their_own_heading(self):
        wk = dict(lines=dict(preseason=dict(players=5, cats={})), owner=dict(p_win=None, exp_cats=None, score=None, daily=None), matchups={},
                  availability={"healthy": dict(tier="healthy", assumed=0.85, played=70, team_games=100, share=0.70)},
                  availability_active={"3": {"healthy": dict(tier="healthy", assumed=0.80, played=84, team_games=100, share=0.84)}})
        md = AW.render({"weeks": {"11": wk}})
        a, b = md.split("## Availability on active roster slots")[1].split("## Availability: ")
        self.assertIn("| 3 | healthy | 0.80 | 84 / 100 | 0.84 |", a); self.assertIn("| 11 | healthy | 0.85 | 70 / 100 | 0.70 |", b)

    def test_the_monday_run_writes_both_groups(self):
        # the real run() on a one-day week: 2026-11-02 is in week 3
        import csv
        act = os.path.join(self.d, "actuals"); os.makedirs(act)
        ply = lambda n, tm, g: dict(box(10, team=tm, game=g), pool_name=n, name=n, dnp=False, min=30)
        json.dump(dict(date="2026-11-02", games=[dict(season_type=2)], players=[ply("Starter", "X", "g1"), ply("Risky", "Y", "g2"), ply("Free Agent", "Y", "g2")]),
                  open(os.path.join(act, "2026-11-02.json"), "w"))
        cols = ["player", "team", "note", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fg_pct", "fga", "ft_pct", "fta"]
        fz = os.path.join(self.d, "frozen.csv")
        with open(fz, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
            for n, t, k in (("Starter", "X", ""), ("Hurt On IL", "X", ""), ("Free Agent", "Y", ""), ("Risky", "Y", "inj-knee-risk")):
                w.writerow(dict({c: "0" for c in cols}, player=n, team=t, note=k))
        with open(fz) as f, open(os.path.join(self.d, "lines_week3.csv"), "w", newline="") as g:
            g.write(f.read()); csv.DictWriter(g, fieldnames=cols).writerow(dict({c: "0" for c in cols}, player="Traded", team="OLD", note=""))
        json.dump({"teams": {}}, open(os.path.join(self.d, "week_3.json"), "w"))
        none = os.path.join(self.d, "none.json"); out = os.path.join(self.d, "accuracy.json")
        r = AW.run(3, act, out, frozen=fz, weeks_dir=self.d, ledger=none, daily=none, league=none, snapshots=self.d, league_real=none)
        self.assertEqual((r["availability"]["healthy"]["played"], r["availability"]["healthy"]["team_games"]), (2, 3))    # the whole pool, as ever
        a = r["availability_active"]["3"]
        self.assertEqual((a["healthy"]["played"], a["healthy"]["team_games"]), (1, 2)); self.assertEqual(a["risk"]["played"], 1)
        self.assertIn("active", AW.summary(r))


class Matchups(unittest.TestCase):
    def week(self):
        t = {}
        for a, b, wa in ((1, 2, 6), (3, 4, 3)):
            t[f"T{a}"] = dict(seat=a, opponent=f"T{b}", yahoo_score=dict(wins=wa, losses=9 - wa, ties=0))
            t[f"T{b}"] = dict(seat=b, opponent=f"T{a}", yahoo_score=dict(wins=9 - wa, losses=wa, ties=0))
        return {"week": 1, "teams": t}

    def test_every_forecast_matchup_is_scored_from_the_lower_seats_side(self):
        fc = {"pairs": [dict(a=1, b=2, p_win=0.8, exp_cats=5.5), dict(a=3, b=4, p_win=0.7, exp_cats=5.2)]}
        m = AW.grade_matchups(fc, self.week())
        self.assertEqual(m["n"], 2)
        self.assertAlmostEqual(m["brier"], ((0.8 - 1) ** 2 + (0.7 - 0) ** 2) / 2)
        self.assertEqual([r["won"] for r in m["rows"]], [1, 0])

    def test_no_forecast_recorded_says_so(self):
        self.assertEqual(AW.grade_matchups(None, self.week()), dict(n=0, note="no pre-week forecast recorded for this week"))


class RealGamesColumn(unittest.TestCase):
    """Owner 2026-10-27 (build 5, first slice): the real-games forecast is graded beside the flat one, by the same rule."""
    def test_both_forecasts_are_graded_from_their_own_ledgers(self):
        import tempfile
        d = tempfile.mkdtemp()
        wk = Matchups().week()
        flat = {"weeks": {"1": {"pairs": [dict(a=1, b=2, p_win=0.8, exp_cats=5.5)]}}}
        real = {"weeks": {"1": {"pairs": [dict(a=1, b=2, p_win=0.9, exp_cats=5.7)]}}}
        json.dump(flat, open(os.path.join(d, "calibration_league.json"), "w")); json.dump(real, open(os.path.join(d, "calibration_league_real.json"), "w"))
        g = AW.grade_matchup_ledgers(1, wk, os.path.join(d, "calibration_league.json"), os.path.join(d, "calibration_league_real.json"))
        self.assertAlmostEqual(g["matchups"]["brier"], (0.8 - 1) ** 2); self.assertAlmostEqual(g["matchups_real"]["brier"], (0.9 - 1) ** 2)

    def test_a_missing_real_ledger_is_named(self):
        import tempfile
        d = tempfile.mkdtemp(); wk = Matchups().week()
        g = AW.grade_matchup_ledgers(1, wk, os.path.join(d, "none.json"), os.path.join(d, "none_real.json"))
        self.assertEqual(g["matchups"]["n"], 0); self.assertEqual(g["matchups_real"]["n"], 0)

class ForecastSwitchCard(unittest.TestCase):
    """Owner 2026-12-10 ("Switch now"): the card says the real-games forecast is the main one and the flat one a shadow."""
    def test_the_card_names_real_games_primary_and_the_rule_met(self):
        rec = json.load(open(os.path.join(os.path.dirname(HERE), "report", "accuracy.json"), encoding="utf-8"))
        md = AW.render(rec)
        self.assertIn("league Brier (real games, primary)", md)
        self.assertIn("league Brier (flat 3.5, shadow)", md)
        self.assertIn("D-RG-1 met", md)
        self.assertLess(md.index("(real games, primary)"), md.index("(flat 3.5, shadow)"))


class Record(unittest.TestCase):
    def test_a_week_is_appended_once_and_never_rewritten(self):
        p = os.path.join(tempfile.mkdtemp(), "accuracy.json")
        AW.append(p, 1, {"lines": {}})
        self.assertIn("1", json.load(open(p))["weeks"])
        with self.assertRaises(AW.AccuracyError):
            AW.append(p, 1, {"lines": {"x": 1}})


class Snapshots(unittest.TestCase):
    """Owner 2026-10-27 (build 2): the week's in-season snapshot and the minutes-trend candidate snapshot are graded
    side by side; a missing file is named, never substituted."""
    def setUp(self):
        import csv, tempfile
        self.d = tempfile.mkdtemp()
        for name, pts in (("lines_week3.csv", "10.0"), ("lines_week3_mt.csv", "12.0")):
            with open(os.path.join(self.d, name), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["player", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fg_pct", "fga", "ft_pct", "fta"])
                w.writeheader(); w.writerow(dict(player="A", pts=pts, reb="0", ast="0", stl="0", blk="0", tpm="0", tov="0", fg_pct="0.5", fga="10", ft_pct="0.8", fta="2"))
        self.games = {"A": [box(12), box(12)]}

    def test_both_snapshots_are_graded(self):
        g = AW.grade_snapshots(3, self.games, self.d)
        self.assertAlmostEqual(g["in_season"]["cats"]["pts"]["mae"], 2.0)
        self.assertAlmostEqual(g["candidate_minutes"]["cats"]["pts"]["mae"], 0.0)

    def test_a_missing_candidate_is_named(self):
        os.remove(os.path.join(self.d, "lines_week3_mt.csv"))
        g = AW.grade_snapshots(3, self.games, self.d)
        self.assertIn("note", g["candidate_minutes"]); self.assertEqual(g["in_season"]["players"], 1)

class ThreesCandidate(unittest.TestCase):
    """Owner 2026-11-12 (card: "Split threes into attempts and %"): the threes-split snapshot is graded beside the
    in-season line on threes made; a week without it names the gap; the card prints the comparison."""
    def setUp(self):
        import csv, tempfile
        self.d = tempfile.mkdtemp()
        for name, tpm in (("lines_week3.csv", "1.0"), ("lines_week3_3s.csv", "2.0")):
            with open(os.path.join(self.d, name), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["player", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fg_pct", "fga", "ft_pct", "fta"])
                w.writeheader(); w.writerow(dict(player="A", pts="12", reb="0", ast="0", stl="0", blk="0", tpm=tpm, tov="0", fg_pct="0.5", fga="10", ft_pct="0.8", fta="2"))
        self.games = {"A": [dict(box(12), tpm=2), dict(box(12), tpm=2)]}

    def test_the_candidate_is_graded_on_threes_and_a_missing_file_is_named(self):
        g = AW.grade_snapshots(3, self.games, self.d)
        self.assertAlmostEqual(g["in_season"]["cats"]["tpm"]["mae"], 1.0); self.assertAlmostEqual(g["candidate_threes"]["cats"]["tpm"]["mae"], 0.0)
        os.remove(os.path.join(self.d, "lines_week3_3s.csv"))
        self.assertIn("note", AW.grade_snapshots(3, self.games, self.d)["candidate_threes"])

    def test_the_card_prints_the_threes_table_and_an_older_week_reads_no_snapshot(self):
        g = AW.grade_snapshots(3, self.games, self.d)
        pre = dict(players=1, cats=g["in_season"]["cats"])
        rest = dict(availability={}, owner={}, matchups={})
        rec = dict(weeks={"2": dict(rest, lines=dict(preseason=pre, in_season=g["in_season"])), "3": dict(rest, lines=dict(preseason=pre, **g))})
        md = AW.render(rec)
        self.assertIn("## Player lines: threes made per game", md)
        t = md.split("## Player lines: threes made per game")[1].split("##")[0]
        self.assertIn("no snapshot", [l for l in t.splitlines() if l.startswith("| 2 |")][0])
        self.assertIn("1.00 / 2.00", [l for l in t.splitlines() if l.startswith("| 3 |")][0]); self.assertIn("2.00 / 2.00", t)
        self.assertIn("D-TS-1", md)

class UsageCandidate(unittest.TestCase):
    """Owner 2026-12-21 (card: "Shadow candidate now (Recommended)"): the usage-share snapshot is graded beside the
    in-season line on points; a week without it names the gap; the card prints the comparison and the D-US-1 rule."""
    def setUp(self):
        import csv, tempfile
        self.d = tempfile.mkdtemp()
        for name, pts in (("lines_week9.csv", "10"), ("lines_week9_usg.csv", "12")):
            with open(os.path.join(self.d, name), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["player", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fg_pct", "fga", "ft_pct", "fta"])
                w.writeheader(); w.writerow(dict(player="A", pts=pts, reb="0", ast="0", stl="0", blk="0", tpm="0", tov="0", fg_pct="0.5", fga="10", ft_pct="0.8", fta="2"))
        self.games = {"A": [box(12), box(12)]}

    def test_the_candidate_is_graded_on_points_and_a_missing_file_is_named(self):
        g = AW.grade_snapshots(9, self.games, self.d)
        self.assertAlmostEqual(g["in_season"]["cats"]["pts"]["mae"], 2.0); self.assertAlmostEqual(g["candidate_usage"]["cats"]["pts"]["mae"], 0.0)
        os.remove(os.path.join(self.d, "lines_week9_usg.csv"))
        self.assertIn("note", AW.grade_snapshots(9, self.games, self.d)["candidate_usage"])

    def test_the_card_prints_the_usage_table_and_an_older_week_reads_no_snapshot(self):
        g = AW.grade_snapshots(9, self.games, self.d)
        pre = dict(players=1, cats=g["in_season"]["cats"])
        rest = dict(availability={}, owner={}, matchups={})
        rec = dict(weeks={"8": dict(rest, lines=dict(preseason=pre, in_season=g["in_season"])), "9": dict(rest, lines=dict(preseason=pre, **g))})
        md = AW.render(rec)
        self.assertIn("## Player lines: points per game, usage-share candidate", md)
        t = md.split("## Player lines: points per game, usage-share candidate")[1].split("##")[0]
        self.assertIn("no snapshot", [l for l in t.splitlines() if l.startswith("| 8 |")][0])
        self.assertIn("12.00 / 12.00", [l for l in t.splitlines() if l.startswith("| 9 |")][0])
        self.assertIn("D-US-1", md)


class EverySpelling(unittest.TestCase):
    """D-SP-1 (owner 2026-12-29, "Yes add both"): the box pull files a row under the kit file's spelling ("Michael Porter Jr",
    "Cam Johnson") or, for a player the pool gained later, under none; the line files carry Yahoo's ("Michael Porter Jr.",
    "Cameron Johnson"). Joined as written, weeks 1-10 left about nine players a week out of the line grades and counted them
    absent in the whole pool's availability. From week 11 every game is joined on every spelling; the old rows are never
    rewritten, so the first row on the new count carries the earlier weeks recounted, once."""
    COLS = ["player", "team", "note", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fg_pct", "fga", "ft_pct", "fta"]
    LINES = [("Plain", "X", "10"), ("Michael Porter Jr.", "X", "20"), ("Cameron Johnson", "Y", "12"), ("Added Later", "Y", "8")]

    def setUp(self):
        self.d = tempfile.mkdtemp(); self.act = os.path.join(self.d, "actuals"); os.makedirs(self.act)
        self.none = os.path.join(self.d, "none.json"); self.out = os.path.join(self.d, "accuracy.json"); self.fz = self.csv("frozen.csv", self.LINES[:3])
        # 2026-10-26 is in week 2, 2026-11-02 in week 3, 2026-11-09 in week 4
        ply = lambda n, pool, tm, g, pts: dict(box(pts, team=tm, game=g), pool_name=pool, name=n, dnp=False, min=30)
        for w, days in ((2, ("2026-10-26", "2026-10-28")), (3, ("2026-11-02", "2026-11-04")), (4, ("2026-11-09", "2026-11-11"))):
            for i, day in enumerate(days):
                g = f"g{w}{i}"
                json.dump(dict(date=day, games=[dict(season_type=2)], players=[
                    ply("Plain", "Plain", "X", g, 10), ply("Michael Porter Jr.", "Michael Porter Jr", "X", g, 24), ply("Cameron Johnson", "Cam Johnson", "Y", g, 12),
                    ply("Added Later", None, "Y", g, 9), dict(ply("Sat Out", "Sat Out", "Y", g, 0), dnp=True)]), open(os.path.join(self.act, day + ".json"), "w"))
            json.dump({"teams": {}}, open(os.path.join(self.d, f"week_{w}.json"), "w"))
            self.csv(f"lines_week{w}.csv", self.LINES); self.csv(f"lines_week{w}_mt.csv", self.LINES); self.csv(f"lines_week{w}_usg.csv", self.LINES)

    def csv(self, name, rows):
        import csv
        p = os.path.join(self.d, name)
        with open(p, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=self.COLS); w.writeheader()
            w.writerows(dict({c: "0" for c in self.COLS}, player=n, team=t, note="", pts=pts) for n, t, pts in rows)
        return p

    def old_row(self, week):
        """A row as weeks 1-10 were graded: joined on the pool's spelling alone, keyed by the tier's value of that week."""
        cat = dict(pts=dict(proj=10.0, actual=10.0, bias_pct=0.0, mae=0.0, rank_corr=None))
        return dict(week=week, days=["2026-10-26", "2026-10-28", "2026-10-31"] if week == 2 else [], method=dict(min_games=2, frozen="players_v69.csv"),
                    lines=dict(preseason=dict(players=1, cats=cat, pct={}), in_season=dict(players=1, cats=cat, pct={}), candidate_minutes=dict(note="no minutes")),
                    availability={"0.80": dict(assumed=0.80, played=2, team_games=6, share=2 / 6)}, owner={}, matchups={}, matchups_real={})

    def run_week(self, week):
        return AW.run(week, self.act, self.out, frozen=self.fz, weeks_dir=self.d, ledger=self.none, daily=self.none, league=self.none,
                      snapshots=self.d, league_real=self.none)

    def test_every_line_grade_counts_him_under_any_spelling(self):
        games = {"Plain": [box(10)] * 2, "Michael Porter Jr": [dict(box(24), name="Michael Porter Jr.")] * 2, "Cam Johnson": [dict(box(12), name="Cameron Johnson")] * 2}
        lines = {n: line(float(p)) for n, _, p in self.LINES[:3]}
        g = AW.grade_lines(lines, games)
        self.assertEqual(g["players"], 3); self.assertAlmostEqual(g["cats"]["pts"]["mae"], (0 + 4 + 0) / 3)
        # the same through the pool's own spelling, when the source gives none
        self.assertEqual(AW.grade_lines(lines, {"Michael Porter Jr": [box(24)] * 2})["players"], 1)

    def test_the_weeks_rows_count_every_game_he_played(self):
        r = self.run_week(3)
        self.assertEqual(r["lines"]["preseason"]["players"], 3)      # the frozen file: Plain, Porter, Johnson
        self.assertEqual(r["lines"]["in_season"]["players"], 4)      # and the one the pool gained later, filed under no pool name
        self.assertAlmostEqual(r["lines"]["in_season"]["cats"]["pts"]["mae"], (0 + 4 + 0 + 1) / 4)
        a = r["availability"]["healthy"]
        self.assertEqual((a["played"], a["team_games"]), (6, 6))     # the whole pool: nobody who played reads as absent
        self.assertEqual(r["method"]["names"], AW.NAMES)

    def test_the_first_new_row_carries_the_old_weeks_recounted_and_leaves_them_as_they_were(self):
        json.dump({"weeks": {"2": self.old_row(2)}}, open(self.out, "w"))
        r = self.run_week(3)
        a = r["recounted"]["2"]
        self.assertEqual(sorted(r["recounted"]), ["2"]); self.assertEqual((a["lines"]["preseason"]["players"], a["lines"]["in_season"]["players"]), (3, 4))
        self.assertAlmostEqual(a["lines"]["in_season"]["cats"]["pts"]["mae"], 5 / 4)
        self.assertEqual((a["availability"]["healthy"]["played"], a["availability"]["healthy"]["team_games"]), (6, 6))
        self.assertEqual(a["availability"]["healthy"]["assumed"], 0.80)                              # at what week 2 assumed, not today's 0.89
        self.assertEqual(a["lines"]["candidate_minutes"], dict(note="no minutes"))                   # its file is on disk now (setUp); that week's row had none
        self.assertNotIn("candidate_usage", a["lines"])
        self.assertEqual(json.load(open(self.out))["weeks"]["2"], self.old_row(2))                   # never rewritten
        self.assertIn("week 2 recounted", AW.summary(r))
        r4 = self.run_week(4)
        self.assertNotIn("recounted", r4); self.assertNotIn("recounted", AW.summary(r4))             # once: week 3's row carries them for good

    def test_a_week_whose_box_scores_are_gone_is_not_recounted(self):
        json.dump({"weeks": {"1": self.old_row(1), "2": self.old_row(2)}}, open(self.out, "w"))      # no box score of week 1 on disk here
        self.assertEqual(sorted(self.run_week(3)["recounted"]), ["2"])

    def test_the_card_prints_each_recounted_row_under_the_first_one(self):
        json.dump({"weeks": {"2": self.old_row(2)}}, open(self.out, "w")); self.run_week(3)
        md = open(self.out[:-5] + ".md").read()
        pts = md.split("## Player lines: points per game (")[1].split("\n## ")[0].splitlines()
        i = next(n for n, l in enumerate(pts) if l.startswith("| 2 | 1 |"))
        self.assertTrue(pts[i + 1].startswith("| 2 recounted | 3 |"), pts[i:i + 3]); self.assertTrue(pts[i + 2].startswith("| 3 | 3 |"), pts[i:i + 3])
        pool = md.split("## Availability: share")[1].split("\n## ")[0]
        self.assertIn("| 2 | 0.80 | 0.80 | 2 / 6 | 0.33 |", pool); self.assertIn("| 2 recounted | healthy | 0.80 | 6 / 6 | 1.00 |", pool)
        self.assertIn("D-SP-1", md); self.assertIn("Week 2 recounted leaves out 2026-10-31", md)     # a day the averages stopped counting is named

    def test_without_a_recount_the_card_reads_as_before(self):
        md = AW.render({"weeks": {"2": self.old_row(2)}})
        self.assertNotIn("recounted", md); self.assertNotIn("D-SP-1", md)


class RealWeekOne(unittest.TestCase):
    """The back-fill on the real week 1 (preseason lines, players with 2+ games, Oct 20-25): the 2026-10-27 audit's 261 players
    (13.50 projected, 11.95 actual) and the nine it left out, their names spelled another way in the box scores (D-SP-1)."""
    def test_week_one_matches_the_audit_and_the_nine_it_left_out(self):
        actuals = os.environ.get("ACCURACY_ACTUALS")
        if not actuals or not os.path.isdir(actuals):
            self.skipTest("set ACCURACY_ACTUALS to the records branch's data/actuals")
        g = AW.grade_week_lines(1, actuals, AW.FROZEN)
        self.assertEqual(g["players"], 261 + 9)
        self.assertAlmostEqual(g["cats"]["pts"]["proj"], 13.54, places=2)
        self.assertAlmostEqual(g["cats"]["pts"]["actual"], 12.05, places=2)



class RenderSafety(unittest.TestCase):
    """Runner finding 2 (2026-11-02): render() indexed candidate_minutes on week 1's row, which predates that key, after
    the file had been opened for writing; accuracy.md was committed at 0 bytes. The md is rendered to a string first,
    a week without a snapshot column reads "no snapshot", and --render regenerates the md from the record."""

    def _rec(self):
        wk = lambda cm: dict(lines=dict(preseason=dict(players=5, cats=dict(pts=dict(proj=10.0, actual=11.0, bias_pct=10.0, mae=1.0, rank_corr=0.9))),
                                        in_season=dict(cats=dict(pts=dict(proj=10.5, actual=11.0, bias_pct=5.0, mae=0.8, rank_corr=0.9))),
                                        **({"candidate_minutes": dict(cats=dict(pts=dict(proj=10.2, actual=11.0, bias_pct=7.0, mae=0.9, rank_corr=0.9)))} if cm else {})),
                             availability={}, owner=dict(p_win=0.6, exp_cats=5.0, score={}, daily=None), matchups={}, matchups_real={}, days=[], week=1)
        return {"weeks": {"1": wk(False), "2": wk(True)}}

    def test_a_week_without_a_snapshot_column_renders_no_snapshot(self):
        text = AW.render(self._rec())
        self.assertIn("no snapshot", text); self.assertIn("| 2 | 5 |", text)

    def test_the_md_is_written_only_after_a_successful_render(self):
        import tempfile, json as _json
        d = tempfile.mkdtemp(); out = os.path.join(d, "accuracy.json")
        _json.dump(self._rec(), open(out, "w"))
        text = AW.write_md(out)
        self.assertEqual(open(out[:-5] + ".md").read(), text); self.assertGreater(len(text), 100)
        open(out[:-5] + ".md", "w").write("keep me")
        _json.dump({"weeks": {"1": {"lines": None}}}, open(out, "w"))
        with self.assertRaises((TypeError, AttributeError, KeyError)):
            AW.write_md(out)
        self.assertEqual(open(out[:-5] + ".md").read(), "keep me")  # a failed render leaves the file as it was


if __name__ == "__main__":
    unittest.main(verbosity=2)

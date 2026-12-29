#!/usr/bin/env python3
"""Red-first tests for scripts/week_matchup.py (owner 2026-10-21: "show a Week 1 Categories against my opponent,
updated from the game results the day prior ... show a 'faded' color which are the projections ... forecast what
free agent player pickups could contribute to me winning the categories I am deficient in"). Every expected figure
below is computed by hand from the fixture, not by the code under test.

    python3 scripts/test_week_matchup.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import week_matchup as WM  # noqa: E402
import test_flaim_live as TFL  # noqa: E402  (the Flaim response shapes)

ALLPOS = ["PG", "SG", "SF", "PF", "C"]


def box(**kw):
    s = dict(fgm=0, fga=0, ftm=0, fta=0, tpm=0, pts=0, reb=0, ast=0, stl=0, blk=0, tov=0)
    s.update(kw)
    return s


def dump(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)
    return path


def line(**kw):
    s = dict(fg_pct=0.0, fga=0.0, ft_pct=0.0, fta=0.0, tpm=0.0, pts=0.0, reb=0.0, ast=0.0, stl=0.0, blk=0.0, tov=0.0)
    s.update(kw)
    return s


class Window(unittest.TestCase):
    def test_to_date_runs_from_the_weeks_first_day_through_yesterday(self):
        self.assertEqual(WM.days_to_date("2026-10-22", "2026-10-20"), ["2026-10-20", "2026-10-21"])
        self.assertEqual(WM.days_to_date("2026-10-20", "2026-10-20"), [])

    def test_remaining_runs_from_today_through_the_weeks_last_day(self):
        self.assertEqual(WM.days_remaining("2026-10-24", "2026-10-25"), ["2026-10-24", "2026-10-25"])


class BoxScores(unittest.TestCase):
    def test_only_pooled_regular_season_players_who_played_are_read(self):
        rec = dict(games=[dict(espn_id="g1", season_type=2), dict(espn_id="g2", season_type=1)],
                   players=[dict(name="A", pool_name="A", dnp=False, game="g1", **box(pts=10)),
                            dict(name="B", pool_name="B", dnp=True, game="g1", **box()),
                            dict(name="C", pool_name=None, dnp=False, game="g1", **box(pts=7)),
                            dict(name="D", pool_name="D", dnp=False, game="g2", **box(pts=9))])
        got = WM.played(rec)
        self.assertEqual(sorted(got), ["A"])
        self.assertEqual(got["A"]["pts"], 10)

    def test_given_the_cards_names_a_line_is_read_under_the_cards_spelling(self):
        # owner 2026-10-22 (the name-mismatch fix): the box pull files lines under the kit's spelling or none at all;
        # the card's rosters carry Yahoo's. Acuff's line had no pool name; Cameron Johnson's is filed as "Cam Johnson"
        rec = dict(games=[dict(espn_id="g1", season_type=2)],
                   players=[dict(name="Darius Acuff Jr.", pool_name=None, dnp=False, game="g1", **box(pts=12)),
                            dict(name="Cameron Johnson", pool_name="Cam Johnson", dnp=False, game="g1", **box(pts=9)),
                            dict(name="A", pool_name="A", dnp=False, game="g1", **box(pts=10)),
                            dict(name="Nobody Here", pool_name=None, dnp=False, game="g1", **box(pts=7))])
        got = WM.played(rec, names=["Darius Acuff Jr.", "Cameron Johnson", "A"])
        self.assertEqual(sorted(got), ["A", "Cameron Johnson", "Darius Acuff Jr."])
        self.assertEqual((got["Darius Acuff Jr."]["pts"], got["Cameron Johnson"]["pts"]), (12, 9))

    def test_the_recent_box_scores_are_read_under_the_cards_spelling_too(self):
        with tempfile.TemporaryDirectory() as d:
            dump(dict(games=[dict(espn_id="g1", season_type=2)],
                      players=[dict(name="Darius Acuff Jr.", pool_name=None, team="SAC", dnp=False, game="g1", **box(pts=12))]),
                 os.path.join(d, "2026-10-21.json"))
            (day, who, teams), = WM._recent_boxes(d, "2026-10-22", names=["Darius Acuff Jr."])
            self.assertEqual((day, who), ("2026-10-21", {"Darius Acuff Jr.": ("SAC", False)}))


class MinutesForm(unittest.TestCase):
    """Owner 2026-12-18 (council, card "Labels and horizons"): a line built on few games, or minutes that have moved,
    is labelled beside a move. Hand-set thresholds: under FORM_THIN_GAMES games is thin; last-5 minutes at least
    FORM_TREND above or below the season average is a trend."""

    def test_under_eight_games_is_thin(self):
        self.assertEqual(WM.form_label([15, 22]), dict(kind="thin", games=2))

    def test_steady_minutes_carry_no_label(self):
        self.assertIsNone(WM.form_label([28] * 12))

    def test_falling_and_rising_minutes_are_named_with_both_averages(self):
        self.assertEqual(WM.form_label([30] * 10 + [18] * 5),
                         dict(kind="falling", games=15, last5=18.0, season=26.0))
        self.assertEqual(WM.form_label([20] * 10 + [30] * 5)["kind"], "rising")

    def test_minutes_are_read_from_every_earlier_box_score_under_the_cards_spelling(self):
        with tempfile.TemporaryDirectory() as d:
            for i, day in enumerate(("2026-12-13", "2026-12-15", "2026-12-18")):
                dump(dict(games=[dict(espn_id="g1", season_type=2)],
                          players=[dict(name="P.J. Washington", pool_name="PJ Washington", dnp=False, game="g1",
                                        min=30 + i, **box()),
                                   dict(name="Tobias Harris", pool_name="Tobias Harris", dnp=i == 1, game="g1",
                                        min=15, **box())]),
                     os.path.join(d, f"{day}.json"))
            got = WM.minutes_form(d, "2026-12-18", ["PJ Washington", "Tobias Harris", "Nobody"])
        # the day itself is not read (its games are not played at the morning run); a DNP is not a game
        self.assertEqual(got, {"PJ Washington": dict(kind="thin", games=2), "Tobias Harris": dict(kind="thin", games=1),
                               "Nobody": dict(kind="thin", games=0)})


class ToDate(unittest.TestCase):
    def test_sums_the_rostered_players_who_played_and_nobody_else(self):
        roster = [dict(player="A", positions=["C"], value=2.0), dict(player="B", positions=["PG"], value=1.0)]
        days = {"d1": {"A": box(fgm=5, fga=10, ftm=2, fta=4, tpm=1, pts=13, reb=8, ast=2, stl=1, blk=2, tov=3),
                       "Z": box(pts=40)},
                "d2": {"B": box(fgm=3, fga=9, ftm=4, fta=5, tpm=2, pts=12, reb=3, ast=7, stl=2, blk=0, tov=4)}}
        r = WM.to_date(roster, days)
        t = r["totals"]
        self.assertEqual((t["fgm"], t["fga"], t["ftm"], t["fta"]), (8, 19, 6, 9))
        self.assertEqual((t["tpm"], t["pts"], t["reb"], t["ast"], t["stl"], t["blk"], t["tov"]), (3, 25, 11, 9, 3, 2, 7))
        v = WM.cat_values(t)
        self.assertAlmostEqual(v["FG%"], 8 / 19)
        self.assertAlmostEqual(v["FT%"], 6 / 9)
        self.assertEqual(r["days"]["d1"]["counted"], ["A"])

    def test_more_than_ten_who_played_count_ten_and_the_lowest_value_sits(self):
        roster = [dict(player=f"P{i}", positions=ALLPOS, value=float(i)) for i in range(1, 12)]
        days = {"d1": {f"P{i}": box(pts=i) for i in range(1, 12)}}
        r = WM.to_date(roster, days)
        self.assertEqual(r["days"]["d1"]["benched"], ["P1"])
        self.assertEqual(r["totals"]["pts"], sum(range(2, 12)))


class Projection(unittest.TestCase):
    def test_line_times_games_times_availability_with_makes_from_attempts(self):
        roster = [dict(player="A", team="DEN", positions=["C"], value=1.0),
                  dict(player="Out", team="DEN", positions=["PG"], value=3.0),
                  dict(player="Idle", team="BOS", positions=["SF"], value=2.0)]
        lines = {"A": line(fg_pct=0.5, fga=10, ft_pct=0.8, fta=5, tpm=1, pts=20, reb=10, ast=3, stl=1, blk=2, tov=2),
                 "Out": line(pts=30), "Idle": line(pts=25)}
        sched = {"d1": {"DEN"}, "d2": {"DEN"}}
        r = WM.remaining(roster, sched, {"A": 0.5, "Out": 0.0}, lines)
        t = r["totals"]
        self.assertAlmostEqual(t["pts"], 20.0)        # 20 x 2 games x 0.5
        self.assertAlmostEqual(t["fga"], 10.0)        # 10 x 2 x 0.5
        self.assertAlmostEqual(t["fgm"], 5.0)         # 0.5 x 10
        self.assertAlmostEqual(t["ftm"], 4.0)         # 0.8 x 5 x 2 x 0.5
        self.assertAlmostEqual(t["reb"], 10.0)
        self.assertEqual(r["games"], {"A": 2})        # Out never starts; Idle's team has no game

    def test_an_out_player_counts_from_his_espn_return_date_on_later_days(self):
        # owner 2026-11-16 (card: "Build both fixes"): today keeps today's tag; on a later day a return date on or
        # before that day makes him available; no return date keeps today's tag all week. Since the owner's 2026-12-28 pick
        # ("1") at the measured share (co_gm.RETURN_SHARE, Out 0.40), not at 1.0
        roster = [dict(player="Back", team="DEN", positions=["C"], value=1.0),
                  dict(player="Long", team="DEN", positions=["PG"], value=3.0)]
        lines = {"Back": line(pts=20), "Long": line(pts=30)}
        sched = {"2026-11-16": {"DEN"}, "2026-11-17": {"DEN"}, "2026-11-18": {"DEN"}, "2026-11-20": {"DEN"}}
        avail = {"Back": 0.0, "Long": 0.0, WM.RETURNS: {"today": "2026-11-16", "players": {"Back": "2026-11-18"}}}
        r = WM.remaining(roster, sched, avail, lines)
        self.assertEqual(r["games"], {"Back": 2})                # 11-18 and 11-20; Long has no return date
        self.assertAlmostEqual(r["totals"]["pts"], 20 * 2 * 0.40)

    def test_each_letter_counts_at_its_own_measured_share_from_the_return_date(self):
        # owner 2026-12-28 ("1", ESPN return dates at their real rate): the share of club games played from ESPN's date on,
        # by the letter carried that morning; a player with no letter stays certain
        for tag, share in ((0.0, 0.40), (0.25, 0.40), (0.5, 0.65), (0.75, 0.87), (1.0, 1.0)):
            a = {"X": tag, WM.RETURNS: {"today": "2026-11-16", "players": {"X": "2026-11-17"}}}
            self.assertAlmostEqual(WM.day_avail(a, "2026-11-17")["X"], share, msg=f"tag {tag}")
            self.assertEqual(WM.day_avail(a, "2026-11-16")["X"], tag)
        a = {WM.RETURNS: {"today": "2026-11-16", "players": {"No letter": "2026-11-17"}}}
        self.assertEqual(WM.day_avail(a, "2026-11-18").get("No letter", 1.0), 1.0)

    def test_a_return_date_on_today_leaves_todays_tag_for_today(self):
        roster = [dict(player="Q", team="DEN", positions=["C"], value=1.0)]
        sched = {"2026-11-16": {"DEN"}, "2026-11-17": {"DEN"}}
        avail = {"Q": 0.5, WM.RETURNS: {"today": "2026-11-16", "players": {"Q": "2026-11-16T00:00Z"}}}
        r = WM.remaining(roster, sched, avail, {"Q": line(pts=10)})
        self.assertAlmostEqual(r["totals"]["pts"], 11.5)         # 10 x 0.5 today + 10 x 0.65 on 11-17 (2026-12-28)

    def test_the_ten_slot_cap_applies_to_projected_days_too(self):
        roster = [dict(player=f"P{i}", team="DEN", positions=ALLPOS, value=float(i)) for i in range(1, 12)]
        lines = {f"P{i}": line(pts=float(i)) for i in range(1, 12)}
        r = WM.remaining(roster, {"d1": {"DEN"}}, {}, lines)
        self.assertAlmostEqual(r["totals"]["pts"], float(sum(range(2, 12))))
        self.assertNotIn("P1", r["games"])

    def test_final_adds_actual_and_projected_and_percentages_pool_the_attempts(self):
        fin = WM.add(box(fgm=8, fga=20, pts=30), dict(box(fgm=5.0, fga=10.0, pts=20.0)))
        self.assertAlmostEqual(WM.cat_values(fin)["FG%"], 13 / 30)
        self.assertAlmostEqual(fin["pts"], 50.0)


class Compare(unittest.TestCase):
    def test_higher_wins_turnovers_lower_wins_equal_ties(self):
        me = dict(WM.cat_values(box(fgm=5, fga=10, ftm=0, fta=0, pts=10, reb=4, tov=3)))
        opp = dict(WM.cat_values(box(fgm=4, fga=10, ftm=0, fta=0, pts=12, reb=4, tov=5)))
        c = WM.compare(me, opp)
        self.assertEqual(c["FG%"], "me")
        self.assertEqual(c["PTS"], "opp")
        self.assertEqual(c["REB"], "tie")
        self.assertEqual(c["TO"], "me")
        self.assertEqual(c["FT%"], "tie")  # no attempts on either side


class Finished(unittest.TestCase):
    def test_finished_and_below_the_median_value_is_a_drop_candidate(self):
        roster = [dict(player=n, team=t, value=v) for n, t, v in
                  [("Star", "BOS", 5.0), ("Mid", "DEN", 3.0), ("Low", "BOS", 1.0), ("Low2", "DEN", 2.0), ("High", "DEN", 4.0)]]
        got = WM.drop_candidates(roster, {"DEN": 2})
        self.assertEqual([c["player"] for c in got], ["Low"])   # Star is finished but above the median
        self.assertEqual(got[0]["value_rank"], 5)
        self.assertEqual(got[0]["of"], 5)


class Pickups(unittest.TestCase):
    def test_the_free_agent_who_flips_a_losing_category_ranks_first(self):
        # me to date: REB 10, BLK 1; opponent final: REB 12, BLK 2; my remaining roster plays nothing more.
        me_td = box(fgm=10, fga=20, ftm=5, fta=6, pts=30, reb=10, ast=5, stl=2, blk=1, tov=4)
        opp_fin = box(fgm=9, fga=20, ftm=4, fta=6, pts=25, reb=12, ast=4, stl=1, blk=2, tov=5)
        roster = [dict(player="Done", team="BOS", positions=["C"], value=-1.0)]
        fas = [dict(player="Blocker", team="DEN", positions=["C"], value=0.5),
               dict(player="Idle", team="BOS", positions=["C"], value=3.0),
               dict(player="Bricks", team="DEN", positions=["C"], value=1.0)]
        lines = {"Blocker": line(blk=2.0, fga=1.0, fg_pct=0.5),
                 "Idle": line(reb=10.0, blk=5.0),
                 "Bricks": line(reb=3.0, fga=20.0, fg_pct=0.1)}
        sched = {"d1": {"DEN"}}
        res = WM.rank_pickups(me_td, opp_fin, roster, "Done", fas, sched, {}, lines, n=3)
        self.assertEqual(res[0]["add"], "Blocker")
        self.assertEqual(res[0]["flips_to_win"], ["BLK"])
        self.assertEqual(res[0]["net"], 1)                     # BLK 1 -> 3 beats 2 (a loss turned into a win)
        bricks = next(r for r in res if r["add"] == "Bricks")
        self.assertEqual(bricks["flips_to_win"], ["REB"])      # 13 beats 12
        self.assertEqual(bricks["flips_to_loss"], ["FG%"])     # 12/40 under 9/20
        self.assertEqual(bricks["net"], 0)
        idle = next(r for r in res if r["add"] == "Idle")
        self.assertEqual((idle["games_left"], idle["net"]), (0, 0))
        self.assertEqual([r["add"] for r in res], ["Blocker", "Bricks", "Idle"])


class ThisWeek(unittest.TestCase):
    """P1 (owner 2026-10-22, "Full build"): each free agent judged by the change in expected categories won this week.
    Method stated before the build: P(win c) = the normal approximation on the final totals (to date fixed; each
    remaining started game adds a*(x*cv)^2 + a*(1-a)*x^2, the season CV; FG%/FT% the binomial floor on remaining
    makes x PCT_MIX_INFL^2); the swap starts tomorrow; drop candidates are the active players below the median value,
    finished or not. Hand figures below use math.erf, not the code under test."""

    @staticmethod
    def phi(z):
        import math
        return 0.5 * (1 + math.erf(z / math.sqrt(2)))

    def test_remaining_carries_the_per_game_variance_of_what_it_projects(self):
        cv = WM.CG.arena.SEASON_CV
        roster = [dict(player="A", team="DEN", positions=["C"], value=1.0)]
        lines = {"A": line(fg_pct=0.5, fga=10, ft_pct=0.8, fta=5, pts=20, blk=2, tov=2)}
        r = WM.remaining(roster, {"d1": {"DEN"}, "d2": {"DEN"}}, {"A": 0.5}, lines)
        self.assertAlmostEqual(r["var"]["PTS"], 2 * (0.5 * (20 * cv["PTS"]) ** 2 + 0.5 * 0.5 * 20 ** 2))
        self.assertAlmostEqual(r["var"]["BLK"], 2 * (0.5 * (2 * cv["BLK"]) ** 2 + 0.25 * 4))
        self.assertAlmostEqual(r["var"]["fg_mk"], 2 * 0.5 * 10 * 0.5 * 0.5)
        self.assertAlmostEqual(r["var"]["ft_mk"], 2 * 0.5 * 5 * 0.8 * 0.2)

    def test_category_chances_are_the_normal_approximation_on_the_final_totals(self):
        import math
        infl = WM.CG.arena.PCT_MIX_INFL
        z = {k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")}
        me_now, opp_now = box(fgm=170, fga=360, pts=560, blk=22, tov=50), box(fgm=160, fga=350, pts=500, blk=24, tov=40)
        me_rem = dict(totals=box(fgm=28.5, fga=60.0), var=dict(z, PTS=1600.0, BLK=9.0, TO=4.0, fg_mk=60 * 0.475 * 0.525))
        opp_rem = dict(totals=box(), var=dict(z, PTS=1600.0, BLK=9.0, TO=4.0))
        p = WM.cat_chances(me_now, me_rem, opp_now, opp_rem)
        self.assertAlmostEqual(p["PTS"], self.phi(60 / math.sqrt(3200)))
        self.assertAlmostEqual(p["BLK"], self.phi(-2 / math.sqrt(18)))
        self.assertAlmostEqual(p["TO"], 1 - self.phi(10 / math.sqrt(8)))           # fewer turnovers wins
        mu, var = (170 + 28.5) / 420, infl ** 2 * 60 * 0.475 * 0.525 / 420 ** 2
        self.assertAlmostEqual(p["FG%"], self.phi((mu - 160 / 350) / math.sqrt(var)))
        self.assertEqual(p["FT%"], 0.5)                                           # no attempts either side: a tie
        self.assertEqual(p["REB"], 0.5)                                           # level and nothing left to play

    def _fixture(self):
        me_now = box(fgm=100, fga=210, ftm=40, fta=50, tpm=20, pts=280, reb=120, ast=60, stl=15, blk=10, tov=30)
        opp_now = box(fgm=100, fga=210, ftm=40, fta=50, tpm=20, pts=240, reb=120, ast=60, stl=15, blk=13, tov=30)
        roster = [dict(player="Keeper", team="BOS", positions=["PG"], value=5.0),
                  dict(player="Scorer", team="DEN", positions=["SF"], value=1.0),
                  dict(player="Done", team="NYK", positions=["PF"], value=0.5)]
        lines = {"Keeper": line(pts=20, reb=5, ast=5, fga=15, fg_pct=0.45, tov=2),
                 "Scorer": line(pts=25, fga=20, fg_pct=0.45, tov=2),
                 "Done": line(pts=5),
                 "Rim": line(blk=2.5, reb=8, pts=7, fga=5, fg_pct=0.6, tov=1),
                 "Gunner": line(pts=18, blk=0.3, fga=15, fg_pct=0.42, tov=2),
                 "TodayOnly": line(blk=4, pts=10, fga=8, fg_pct=0.5),
                 "Idle": line(blk=5, pts=30)}
        sched = {"t0": {"BOS", "DEN", "LAL", "PHX"}, "t1": {"BOS", "DEN", "LAL"}, "t2": {"DEN", "LAL"}}
        fas = [dict(player=n, team=t, positions=["C"], value=0.0) for n, t in
               (("Rim", "LAL"), ("Gunner", "LAL"), ("TodayOnly", "PHX"), ("Idle", "MIA"))]
        return me_now, opp_now, roster, lines, sched, fas

    def scan(self):
        me_now, opp_now, roster, lines, sched, fas = self._fixture()
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        return WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Scorer", "Done"], fas, sched, "t0", {}, lines)

    def test_the_category_changes_add_up_to_the_change_in_expected_categories(self):
        for r in self.scan():
            self.assertAlmostEqual(sum(r["d_cat"].values()), r["d_exp"], places=12)
            self.assertEqual(sorted(r["d_cat"]), sorted(WM.CATS))

    def test_a_free_agent_with_no_game_after_today_changes_nothing_when_his_drop_is_done(self):
        me_now, opp_now, roster, lines, sched, fas = self._fixture()
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        by = {r["add"]: r for r in WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Done"], fas, sched, "t0", {}, lines)}
        # MIA never plays: nothing either way
        self.assertEqual((by["Idle"]["drop"], by["Idle"]["games"], by["Idle"]["d_exp"]), ("Done", 0, 0.0))
        # owner 2026-11-16 ("Price both timings"): PHX plays only today. The swap after tonight gives him nothing; a
        # same-day swap (drop and add before tip; the league counts a same-day add made before the game) gives him today
        t = by["TodayOnly"]
        self.assertEqual((t["timing"], t["games"], t["drop"]), ("same day", 1, "Done"))
        self.assertGreater(t["d_exp"], 0.0)
        self.assertEqual(t["other_timing"], dict(timing="after tonight", d_exp=0.0, games=0))

    def test_an_add_who_does_not_play_today_keeps_the_after_tonight_rule(self):
        # LAL plays today and later, PHX only today, MIA never: a team with no game today has nothing to gain from a
        # same-day swap, and the drop keeps his game tonight
        me_now, opp_now, roster, lines, sched, fas = self._fixture()
        sched = {"t0": {"BOS", "DEN", "PHX"}, "t1": {"BOS", "DEN", "LAL"}, "t2": {"DEN", "LAL"}}
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        by = {r["add"]: r for r in WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Scorer", "Done"], fas, sched, "t0", {}, lines)}
        self.assertEqual(by["Rim"]["timing"], "after tonight")
        self.assertNotIn("other_timing", by["Rim"])
        self.assertEqual(by["Rim"]["games"], 2)

    def test_both_play_today_the_better_timing_is_kept_and_the_other_is_reported(self):
        # Rim (LAL) plays t0, t1, t2; dropping Done (NYK, no game) costs nothing today, so the same-day swap adds
        # Rim's t0 game and wins; the after-tonight figure stays on the row
        me_now, opp_now, roster, lines, sched, fas = self._fixture()
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        rows = WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Done"], fas, sched, "t0", {}, lines)
        rim = next(r for r in rows if r["add"] == "Rim")
        self.assertEqual((rim["timing"], rim["games"]), ("same day", 3))
        self.assertEqual((rim["other_timing"]["timing"], rim["other_timing"]["games"]), ("after tonight", 2))
        self.assertGreater(rim["d_exp"], rim["other_timing"]["d_exp"])
        self.assertAlmostEqual(sum(rim["d_cat"].values()), rim["d_exp"], places=12)
        self.assertAlmostEqual(rim["d_exp_drop"] + rim["d_exp_add"], rim["d_exp"], places=12)

    def test_a_waiver_player_is_never_priced_before_his_waiver_date(self):
        """Owner 2026-11-18 ("Fix the Caruso waiver timing"): the 11-18 card offered Alex Caruso "same day" while he
        was on waivers until 11-19. Rim (LAL) plays t0, t1 and t2."""
        me_now, opp_now, roster, lines, sched, fas = self._fixture()
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        scan = lambda wd: next(r for r in WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Done"],
                                                            [dict(fas[0], waiver_date=wd)], sched, "t0", {}, lines))
        free = scan(None)
        self.assertEqual((free["timing"], free["games"]), ("same day", 3))            # a free agent: as before
        tomorrow = scan("t1")                                                          # clears tomorrow: no same day
        self.assertEqual((tomorrow["timing"], tomorrow["games"], tomorrow["waiver_date"]), ("after tonight", 2, "t1"))
        self.assertNotIn("other_timing", tomorrow)
        self.assertAlmostEqual(tomorrow["d_exp"], free["other_timing"]["d_exp"], places=12)
        later = scan("t2")                                                             # clears after tomorrow
        self.assertEqual((later["timing"], later["games"], later["waiver_date"]), ("after waivers", 1, "t2"))
        self.assertLess(later["d_exp"], tomorrow["d_exp"])
        self.assertAlmostEqual(later["d_exp_drop"] + later["d_exp_add"], later["d_exp"], places=12)
        self.assertAlmostEqual(sum(later["d_cat"].values()), later["d_exp"], places=12)
        self.assertEqual(scan("t0")["timing"], "same day")                             # cleared today: as a free agent

    def test_the_drop_keeps_his_games_until_the_add_clears_waivers(self):
        me_now, opp_now, roster, lines, sched, fas = self._fixture()
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        idle = dict(fas[3], waiver_date="t2")                                          # MIA never plays
        r = WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Scorer"], [idle], sched, "t0", {}, lines)[0]
        r_now = WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Scorer"], [fas[3]], sched, "t0", {}, lines)[0]
        # Scorer plays t1 before Idle clears: dropping him costs less than dropping him tonight
        self.assertEqual(r["timing"], "after waivers")
        self.assertNotAlmostEqual(r["d_exp"], r_now["d_exp"], places=6)

    def test_yahoos_waiver_date_rides_along_only_for_a_waiver_player(self):
        P, by = WM.CG.load_pool()
        names = [p["player"] for p in P[:2]]
        scored, _, _, _ = WM.yahoo_free_agents([
            dict(name=names[0], team="LAL", status=None, position="PG", acquisitionState="waivers", waiverDate="2026-11-19"),
            dict(name=names[1], team="LAL", status=None, position="PG", acquisitionState="free_agent", waiverDate="2026-11-19")], P)
        self.assertEqual({x["player"]: x["waiver_date"] for x in scored}, {names[0]: "2026-11-19", names[1]: None})

    def test_the_drop_loses_his_remaining_games(self):
        me_now, opp_now, roster, lines, sched, fas = self._fixture()
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        r = WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Scorer"], [fas[3]], sched, "t0", {}, lines)[0]
        self.assertEqual((r["add"], r["drop"], r["games"]), ("Idle", "Scorer", 0))
        self.assertLess(r["d_cat"]["PTS"], 0)                  # Scorer's two games after today come off: fewer points,
        self.assertGreater(r["d_cat"]["TO"], 0)                # fewer turnovers (a better TO chance)
        # an add with no games contributes nothing: the whole change is the drop's
        self.assertEqual(r["d_exp_add"], 0.0)
        self.assertEqual(r["d_exp"], r["d_exp_drop"])

    def test_the_drop_alone_is_reported_so_a_drop_that_helps_on_its_own_is_not_credited_to_the_add(self):
        # in this fixture Scorer's .45 shooting and turnovers cost more than his points (safe already) gain
        rows = self.scan()
        rim = next(r for r in rows if r["add"] == "Rim")
        self.assertAlmostEqual(rim["d_exp"], rim["d_exp_drop"] + rim["d_exp_add"], places=12)
        idle = next(r for r in rows if r["add"] == "Idle")
        self.assertGreater(idle["d_exp_drop"], 0)
        self.assertEqual(idle["d_exp_add"], 0.0)

    def test_the_rim_protector_outranks_the_scorer_when_points_are_safe_and_blocks_are_close(self):
        rows = self.scan()
        names = [r["add"] for r in rows]
        self.assertLess(names.index("Rim"), names.index("Gunner"))
        rim = rows[names.index("Rim")]
        # owner 2026-11-16 ("Price both timings"): LAL also plays t0, and swapping before tip there beats keeping the
        # drop's t0 game, so the row is the same-day swap with 3 starts; the after-tonight figure (2 starts) rides along
        self.assertEqual((rim["timing"], rim["games"], rim["other_timing"]["games"]), ("same day", 3, 2))
        self.assertGreater(rim["d_cat"]["BLK"], 0)
        self.assertEqual([r["d_exp"] for r in rows], sorted((r["d_exp"] for r in rows), reverse=True))

    def test_swap_candidates_are_the_active_players_below_the_median_finished_or_not(self):
        roster = [dict(player=n, team="BOS", value=v) for n, v in (("A", 5.0), ("B", 3.0), ("C", 1.0), ("D", 2.0), ("E", 4.0))]
        self.assertEqual(WM.swap_candidates(roster), ["C", "D"])


class StartedGames(unittest.TestCase):
    """Owner 2026-12-28 ("1", started games on the 3 PM page): on 9 of the 51 afternoons since November 1 the page's top
    adds held a same-day pickup whose own game had tipped (12-27: Drummond, Hayes and Raynaud). A player whose game has
    started can no longer be added for today, moved into a slot or moved out of one."""
    NOW = "2026-12-27T23:04Z"

    def tips(self, *games):
        p = os.path.join(tempfile.mkdtemp(), "tips.json")
        return dump(dict(date="2026-12-27", fetched="2026-12-27T23:03:50Z", games=[dict(away=a, home=h, tip_utc=t, state=s, status=n)
                                                                                for a, h, t, s, n in games]), p)

    def test_a_game_has_started_by_espns_state_or_by_the_clock(self):
        p = self.tips(("DEN", "PHI", "2026-12-27T20:00Z", "in", "STATUS_IN_PROGRESS"), ("BOS", "NYK", "2026-12-27T17:00Z", "post", "STATUS_FINAL"),
                      ("LAL", "SAC", "2026-12-27T23:04Z", "pre", "STATUS_SCHEDULED"), ("MIA", "ORL", "2026-12-28T00:30Z", "pre", "STATUS_SCHEDULED"),
                      ("CHI", "ATL", "2026-12-27T20:00Z", "post", "STATUS_POSTPONED"))
        t = WM.read_tips(p, now=self.NOW)
        self.assertEqual((t["file"], t["as_of"], t["checked"], t["games"]), ("tips.json", "2026-12-27T23:03:50Z", self.NOW, 5))
        self.assertEqual(t["started"], ["BOS at NYK", "DEN at PHI", "LAL at SAC"])
        self.assertEqual(t["off"], ["CHI at ATL"])                                # not played: no game today, not a started one
        self.assertEqual((t["teams"], t["off_teams"]), (["BOS", "DEN", "LAL", "NYK", "PHI", "SAC"], ["ATL", "CHI"]))
        self.assertNotIn("warning", t)

    def test_a_missing_or_unreadable_pin_is_said_not_guessed(self):
        bad = os.path.join(tempfile.mkdtemp(), "tips.json"); open(bad, "w").write("{not json")
        for p in ("/nowhere/tips.json", bad):
            t = WM.read_tips(p, now=self.NOW)
            self.assertEqual((t["file"], t["started"], t["teams"], t["off"]), (None, [], [], []))
            self.assertIn("tip times could not be read", t["warning"])

    def scan(self, drops, started):
        me_now, opp_now, roster, lines, sched, fas = ThisWeek._fixture(None)
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        return {r["add"]: r for r in WM.scan_this_week(me_now, opp_now, opp_rem, roster, drops, fas, sched, "t0", {}, lines, started=started)}

    def test_an_add_whose_game_has_started_is_never_priced_the_same_day(self):
        free, late = self.scan(["Done"], ()), self.scan(["Done"], {"LAL"})
        self.assertEqual((free["Rim"]["timing"], free["Rim"]["games"]), ("same day", 3))
        self.assertEqual((late["Rim"]["timing"], late["Rim"]["games"]), ("after tonight", 2))
        self.assertAlmostEqual(late["Rim"]["d_exp"], free["Rim"]["other_timing"]["d_exp"], places=12)
        self.assertNotIn("other_timing", late["Rim"])
        self.assertEqual(late["TodayOnly"], free["TodayOnly"])                     # PHX has not started: as before

    def test_a_drop_whose_game_has_started_cannot_make_room_today(self):
        me_now, opp_now, roster, lines, sched, fas = ThisWeek._fixture(None)
        team = next(r["team"] for r in roster if r["player"] == "Scorer")
        self.assertEqual(self.scan(["Scorer"], {team})["Rim"]["timing"], "after tonight")
        self.assertNotIn("other_timing", self.scan(["Scorer"], {team})["Rim"])

    def test_the_briefs_pairs_follow_the_same_rule(self):
        me_now, opp_now, roster, lines, sched, fas = ThisWeek._fixture(None)
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        c = lambda started: WM.pair_checks([dict(add="Rim", drop="Done")], roster, [fas[0]], sched, "t0", {}, lines, me_now, opp_now,
                                           opp_rem, 0.5, started=started)[0]
        self.assertEqual((c(())["timing"], c({"LAL"})["timing"], c({"LAL"})["games"]), ("same day", "after tonight", 2))

    def test_the_finished_player_scan_does_not_count_a_started_game_for_the_add(self):
        me_td, opp_fin = box(blk=1, reb=10), box(blk=2, reb=12)
        roster = [dict(player="Done", team="BOS", positions=["C"], value=-1.0)]
        fas = [dict(player="Blocker", team="DEN", positions=["C"], value=0.5)]
        run = lambda sched, started: WM.rank_pickups(me_td, opp_fin, roster, "Done", fas, sched, {}, {"Blocker": line(blk=2.0)}, today="d1", started=started)[0]
        self.assertEqual([(r["games_left"], r["starts"], r["flips_to_win"]) for r in (run({"d1": {"DEN"}}, ()), run({"d1": {"DEN"}}, {"DEN"}))],
                         [(1, 1, ["BLK"]), (0, 0, [])])
        late = run({"d1": {"DEN"}, "d2": {"DEN"}}, {"DEN"})
        self.assertEqual((late["games_left"], late["starts"], late["flips_to_win"]), (1, 1, ["BLK"]))

    def me(self, *rows):
        return [dict(player=n, slot=s, positions=pos, team=t) for n, s, pos, t in rows]

    def test_a_bench_player_whose_game_has_started_is_never_put_in(self):
        me = self.me(("Idle", "C", ["C"], "MIA"), ("Sitter", "BN", ["C"], "BOS"))
        self.assertEqual(WM.lineup_moves(me, {"BOS"}, {}, {"Idle": 3.0, "Sitter": 0.5}, started={"BOS"}), [])

    def test_a_starter_whose_game_has_started_keeps_his_slot(self):
        # Low plays now at C, High (bench) plays tonight and fits only C: the second C is open, so he takes that one; with
        # both C and both Util locked there is no slot left to give him
        me = self.me(("Low", "C", ["C"], "BOS"), ("High", "BN", ["C"], "LAL"))
        v = {"Low": 0.1, "High": 3.0}
        self.assertEqual([(m["start"], m["sit"], m["kind"]) for m in WM.lineup_moves(me, {"BOS", "LAL"}, {}, v, started={"BOS"})], [("High", None, "empty")])
        full = self.me(("L1", "C", ["C"], "BOS"), ("L2", "C", ["C"], "BOS"), ("L3", "UTIL", ["C"], "BOS"), ("L4", "UTIL", ["C"], "BOS"), ("High", "BN", ["C"], "LAL"))
        v = {"L1": 0.1, "L2": 0.2, "L3": 0.3, "L4": 0.4, "High": 3.0}
        self.assertEqual(WM.lineup_moves(full, {"BOS", "LAL"}, {}, v, started={"BOS"}), [])
        self.assertEqual([m["start"] for m in WM.lineup_moves(full, {"BOS", "LAL"}, {}, v)], ["High"])   # before tip: as today

    def test_the_replacement_table_leaves_out_started_players_on_both_sides(self):
        me = self.me(("Early", "UTIL", ["C"], "BOS"), ("Later", "C", ["C"], "DAL"), ("BenchEarly", "BN", ["C"], "BOS"), ("BenchLater", "BN", ["C"], "SAS"))
        t = WM.replacement_table(me, {"BOS", "DAL", "SAS"}, {}, lambda b, s: {c: 0.01 for c in WM.CATS}, started={"BOS"})
        self.assertEqual(list(t), ["Later"]); self.assertEqual([c["player"] for c in t["Later"]["candidates"]], ["BenchLater"])


class LineupToday(unittest.TestCase):
    """Owner 2026-10-22: at the 3 PM check, tell me when a bench player with a game today should start. Rules stated
    before the build: an empty slot (a starter with no game or Out, a bench player who plays) always; a starter who also
    plays when starting the bench player adds LINEUP_D_EXP (0.05) or more expected categories this week (today's swap
    only, the rest of the week unchanged). Owner 2026-10-23: the season-value gap no longer alerts on its own."""

    def me(self, *rows):
        return [dict(player=n, slot=s, positions=pos, team=t) for n, s, pos, t in rows]

    def test_a_bench_player_who_plays_takes_a_starter_slot_whose_player_has_no_game(self):
        me = self.me(("Idle", "C", ["C"], "MIA"), ("Sitter", "BN", ["C"], "BOS"))
        moves = WM.lineup_moves(me, {"BOS"}, {}, {"Idle": 3.0, "Sitter": 0.5})
        self.assertEqual([(m["start"], m["sit"], m["kind"]) for m in moves], [("Sitter", "Idle", "empty")])

    def test_an_out_starter_is_an_empty_slot_too(self):
        me = self.me(("Hurt", "C", ["C"], "BOS"), ("Sitter", "BN", ["C"], "BOS"))
        moves = WM.lineup_moves(me, {"BOS"}, {"Hurt": 0.0}, {"Hurt": 3.0, "Sitter": 0.5})
        self.assertEqual([(m["start"], m["sit"], m["kind"]) for m in moves], [("Sitter", "Hurt", "empty")])

    def test_a_better_bench_player_is_paired_with_the_weakest_starter_he_can_replace(self):
        # ten starters who all play, Star on the bench: the best lineup starts Star over the weakest player he fits
        rows = [("S%d" % i, "UTIL", ["PG", "SG", "SF", "PF", "C"], "BOS") for i in range(10)] + \
               [("Star", "BN", ["PG", "SG", "SF", "PF", "C"], "BOS")]
        value = {"S%d" % i: float(i) for i in range(10)}
        value["Star"] = 5.5
        moves = WM.lineup_moves(self.me(*rows), {"BOS"}, {}, value)
        self.assertEqual([(m["start"], m["sit"], m["kind"], m["gap"]) for m in moves], [("Star", "S0", "better", 5.5)])

    def test_no_move_when_the_lineup_is_already_the_best(self):
        # all ten slots filled by players who play and are worth more than the bench player (with fewer than ten
        # starters a slot is open, and starting the bench player is a real move)
        rows = [("S%d" % i, "UTIL", ["PG", "SG", "SF", "PF", "C"], "BOS") for i in range(10)] + \
               [("Bad", "BN", ["PG", "SG", "SF", "PF", "C"], "BOS")]
        value = {"S%d" % i: 1.0 + i for i in range(10)}
        value["Bad"] = 0.5
        self.assertEqual(WM.lineup_moves(self.me(*rows), {"BOS"}, {}, value), [])

    def test_an_open_slot_with_a_bench_player_who_plays_is_an_empty_slot_move(self):
        me = self.me(("Good", "C", ["C"], "BOS"), ("Bench", "BN", ["C"], "BOS"))
        self.assertEqual([(m["start"], m["sit"], m["kind"]) for m in WM.lineup_moves(me, {"BOS"}, {}, {"Good": 3.0, "Bench": 0.5})],
                         [("Bench", None, "empty")])

    def test_a_bench_player_with_no_game_is_never_suggested(self):
        me = self.me(("Idle", "C", ["C"], "MIA"), ("AlsoIdle", "BN", ["C"], "NYK"))
        self.assertEqual(WM.lineup_moves(me, {"BOS"}, {}, {"Idle": 0.5, "AlsoIdle": 3.0}), [])

    def test_the_week_value_of_todays_swap_is_its_change_in_expected_categories(self):
        # one slot today; Keeper (bench) outscores Scorer's points line, so starting him raises P(win PTS) this week
        me_now = box(fgm=100, fga=210, pts=280, reb=120, blk=10, tov=30)
        opp_now = box(fgm=100, fga=210, pts=280, reb=120, blk=12, tov=30)
        roster = [dict(player="Weak", team="BOS", positions=["C"], value=0.0),
                  dict(player="Strong", team="BOS", positions=["C"], value=2.0)]
        lines = {"Weak": line(pts=4, fga=4, fg_pct=0.4), "Strong": line(pts=30, blk=3, fga=20, fg_pct=0.5)}
        sched = {"t0": {"BOS"}}
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        d = WM.today_swap_value(me_now, opp_now, opp_rem, roster, ["Weak"], ("Strong", "Weak"), sched, "t0", {}, lines)
        base = WM.cat_chances(me_now, WM.remaining([roster[0]], sched, {}, lines), opp_now, opp_rem)
        new = WM.cat_chances(me_now, WM.remaining([roster[1]], sched, {}, lines), opp_now, opp_rem)
        self.assertAlmostEqual(d, sum(new[c] - base[c] for c in WM.CATS))
        self.assertGreater(d, 0)

    def test_the_per_category_split_sums_to_the_week_value_of_the_swap(self):
        # owner 2026-11-03 ("dynamic based on categorical needs"): the Out-today card names the categories a swap
        # helps; the split must be the same model, so its sum is today_swap_value exactly
        me_now = box(fgm=100, fga=210, pts=280, reb=120, blk=10, tov=30)
        opp_now = box(fgm=100, fga=210, pts=280, reb=120, blk=12, tov=30)
        roster = [dict(player="Weak", team="BOS", positions=["C"], value=0.0),
                  dict(player="Strong", team="BOS", positions=["C"], value=2.0)]
        lines = {"Weak": line(pts=4, fga=4, fg_pct=0.4), "Strong": line(pts=30, blk=3, fga=20, fg_pct=0.5)}
        sched = {"t0": {"BOS"}}
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        args = (me_now, opp_now, opp_rem, roster, ["Weak"], ("Strong", "Weak"), sched, "t0", {}, lines)
        cats = WM.today_swap_cats(*args)
        self.assertEqual(set(cats), set(WM.CATS))
        self.assertAlmostEqual(sum(cats.values()), WM.today_swap_value(*args), places=12)
        self.assertGreater(cats["BLK"], 0)   # 10 vs 12 blocks: Strong's 3 flip it; PTS is won either way here

    def test_replacements_rank_by_this_weeks_categories_not_season_value(self):
        # for each starter with a game today: every bench player with a game who is not Out and fits his Yahoo slot,
        # ranked by the change in expected categories this week (score), never by season value
        me = self.me(("Star", "UTIL", ["PG", "SG"], "DAL"), ("Cee", "C", ["C"], "BOS"),
                     ("Shooter", "BN", ["SF"], "SAS"), ("Glass", "BN", ["PF", "C"], "DAL"),
                     ("Hurt", "BN", ["C"], "DAL"), ("Idle", "BN", ["C"], "MIA"))
        gain = {"Shooter": {"PTS": 0.01, "REB": -0.01}, "Glass": {"REB": 0.04, "BLK": 0.03}}
        score = lambda b, s: dict({c: 0.0 for c in WM.CATS}, **gain.get(b["player"], {}))
        t = WM.replacement_table(me, {"DAL", "BOS", "SAS"}, {"Hurt": 0.0}, score)
        self.assertEqual(t["Star"]["slot"], "UTIL")
        self.assertEqual([c["player"] for c in t["Star"]["candidates"]], ["Glass", "Shooter"])
        self.assertEqual(t["Star"]["candidates"][0]["d_exp"], 0.07)
        self.assertEqual(t["Star"]["candidates"][0]["cats"]["REB"], 0.04)
        self.assertEqual([c["player"] for c in t["Cee"]["candidates"]], ["Glass"])   # only Glass fits C; Hurt is Out
        self.assertNotIn("Shooter", t)   # bench players are candidates, not rows

    def test_late_in_the_week_a_locked_category_yields_to_the_close_one(self):
        # owner 2026-11-03: "by Friday, if I am significantly up in Rebounds, but need Assists, this should suggest
        # the corresponding player". To date is fixed and only today's games vary: REB is won by 50, AST is 2 behind,
        # so the passer outranks the rebounder even though the rebounder's season value is higher
        me_now = box(fgm=300, fga=640, pts=800, reb=400, ast=180, blk=30, tov=80, stl=40)
        opp_now = box(fgm=300, fga=640, pts=800, reb=350, ast=182, blk=30, tov=80, stl=40)
        roster = [dict(player="Out Star", team="DAL", positions=["PG"], value=4.0),
                  dict(player="Rebounder", team="DAL", positions=["C"], value=1.5),
                  dict(player="Passer", team="DAL", positions=["PG"], value=0.5)]
        lines = {"Out Star": line(), "Rebounder": line(reb=13, ast=1, fga=6, fg_pct=0.55, pts=10),
                 "Passer": line(reb=3, ast=8, fga=6, fg_pct=0.45, pts=8)}
        sched = {"fri": {"DAL"}}
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        me = self.me(("Out Star", "UTIL", ["PG"], "DAL"), ("Rebounder", "BN", ["C"], "DAL"), ("Passer", "BN", ["PG"], "DAL"))
        score = lambda b, st: WM.today_swap_cats(me_now, opp_now, opp_rem, roster, [], (b["player"], st["player"]),
                                                 sched, "fri", {"Out Star": 0.0}, lines)
        t = WM.replacement_table(me, {"DAL"}, {"Out Star": 0.0}, score)
        rows = t["Out Star"]["candidates"]
        self.assertEqual([r["player"] for r in rows], ["Passer", "Rebounder"])
        self.assertGreater(rows[0]["cats"]["AST"], 0.1)          # the close category moves
        self.assertLess(abs(rows[1]["cats"]["REB"]), 0.01)       # the locked one barely does

    def test_alert_flags_empty_slots_and_swaps_that_help_this_week(self):
        # owner 2026-10-23: "I'd rather start Queta for Washington if it would better help me win this week's matchup"
        # — the season gap alone (B, the Queta case: +1.13 season, −0.02 this week) no longer alerts
        moves = [dict(start="A", sit="X", kind="empty", gap=None, d_exp=0.0),
                 dict(start="B", sit="Y", kind="better", gap=1.13, d_exp=-0.02),
                 dict(start="C", sit="Z", kind="better", gap=0.3, d_exp=0.06),
                 dict(start="D", sit="W", kind="better", gap=0.3, d_exp=0.01)]
        self.assertEqual([m["start"] for m in WM.lineup_alerts(moves)], ["A", "C"])


class FreeAgentNotice(unittest.TestCase):
    """Owner 2026-10-22: the Today tab names a free agent whose season value per game beats my weakest non-IL player
    by FA_NOTICE_GAP (1.0) or more (top 3), and the This Week table's best move when it adds 0.10+ expected categories."""

    def test_free_agents_past_the_gap_over_my_weakest_player_best_first_top_three(self):
        mine = [dict(player="Weakest", value=-1.0), dict(player="Fine", value=2.0)]
        fas = [dict(player=n, team="BOS", value=v) for n, v in (("Near", -0.2), ("Big", 1.5), ("Ok", 0.0), ("Mid", 0.4), ("Top", 3.0))]
        n = WM.fa_notice(mine, fas, [])
        self.assertEqual([(r["add"], r["drop"], r["gap"]) for r in n["rows"]], [("Top", "Weakest", 4.0), ("Big", "Weakest", 2.5), ("Mid", "Weakest", 1.4)])
        self.assertIsNone(n["this_week"])

    def test_the_this_week_best_move_shows_only_past_its_bar(self):
        mine = [dict(player="W", value=0.0)]
        self.assertIsNone(WM.fa_notice(mine, [], [dict(add="A", drop="W", d_exp=0.09)])["this_week"])
        self.assertEqual(WM.fa_notice(mine, [], [dict(add="A", drop="W", d_exp=0.12)])["this_week"]["add"], "A")


class BestPickup(unittest.TestCase):
    """Owner 2026-12-22 (card "Fix it now"): on 46 of 49 mornings since 11-02 the This Week table held a swap worth 0.10+
    expected categories, and the line the morning report copies said "pickups: no finished low-value player" or named
    another scan's drop. best_pickup puts the best swap in one sentence: who, when, stream or keep, the promised gain
    beside the share that came true, and the pickups left."""
    ADDS = dict(used=0, limit=4, left=4)

    def tw(self, **kw):
        row = dict(add="Kevin Huerter", team="DET", drop="Neemias Queta", timing="same day", waiver_date=None, d_exp=0.2754,
                   season_d_ecw=-0.0407, status=None, missed=None, games=3)
        return dict(status="ran", pool_size=75, rows=[dict(row, **kw), dict(row, add="Second", d_exp=0.05)])

    def test_the_best_swap_is_named_with_its_label_both_gains_and_the_pickups_left(self):
        b = WM.best_pickup(self.tw(), self.ADDS)
        self.assertEqual((b["add"], b["drop"], b["label"], b["clears"]), ("Kevin Huerter", "Neemias Queta", "stream", True))
        self.assertAlmostEqual(b["likely"], 0.2754 * WM.PICKUP_DELIVERED, places=6)
        self.assertEqual(b["text"], "add Kevin Huerter (DET), drop Neemias Queta, today before tip; stream, this week only "
                                    "(-0.04 categories a week if kept); promises +0.28 categories this week, about +0.14 likely; "
                                    "4 of 4 pickups left")

    def test_a_swap_that_also_helps_the_season_is_a_keep(self):
        b = WM.best_pickup(self.tw(season_d_ecw=0.0653), self.ADDS)
        self.assertEqual(b["label"], "keep")
        self.assertIn("keep, helps all season (+0.07 categories a week)", b["text"])

    def test_a_season_gain_that_prints_as_zero_is_not_called_a_keep(self):
        b = WM.best_pickup(self.tw(season_d_ecw=0.0005), self.ADDS)          # Goodwin for Washington, 11-23
        self.assertEqual(b["label"], "stream"); self.assertIn("(+0.00 categories a week if kept)", b["text"])

    def test_no_season_figure_is_said_not_guessed(self):
        b = WM.best_pickup(self.tw(season_d_ecw=None), self.ADDS)
        self.assertIsNone(b["label"]); self.assertIn("season effect not scored", b["text"])

    def test_the_timing_the_waiver_date_and_a_doubtful_add_are_said(self):
        self.assertIn("drop Neemias Queta, after tonight's games;", WM.best_pickup(self.tw(timing="after tonight"), self.ADDS)["text"])
        w = WM.best_pickup(self.tw(timing="after waivers", waiver_date="2026-12-24", status="Q", missed="2026-12-20"), self.ADDS)["text"]
        self.assertIn("add Kevin Huerter (DET, Q, sat out 2026-12-20), drop Neemias Queta, on waivers until 2026-12-24;", w)

    def test_under_the_bar_it_says_so_and_names_the_closest(self):
        b = WM.best_pickup(self.tw(d_exp=0.06), self.ADDS)
        self.assertFalse(b["clears"])
        self.assertEqual(b["text"], "nothing at +0.10 categories or more this week (closest: add Kevin Huerter (DET), drop Neemias "
                                    "Queta, +0.06); 4 of 4 pickups left")
        self.assertTrue(WM.best_pickup(self.tw(d_exp=WM.FA_NOTICE_D_EXP), self.ADDS)["clears"])   # the page's bar, same edge
        self.assertIn("Queta, +0.09)", WM.best_pickup(self.tw(d_exp=0.0996), self.ADDS)["text"])   # never prints as on the bar

    # Owner 2026-12-28 (council 4-1): on a week's last day the pickups left expire that night, so the line also names the
    # best swap that costs the season nothing, under the bar or not. On 12-27 the line said nothing cleared +0.10 and a
    # no-cost swap worth +0.049 (Harris for Queen) would have won rebounds 199-198.
    FREE = dict(add="Free Guy", team="MEM", drop="Bench Man", timing="same day", waiver_date=None, d_exp=0.0493,
                season_d_ecw=0.0012, status=None, missed=None, games=1)

    def test_on_the_last_day_the_best_swap_that_costs_the_season_nothing_is_named_too(self):
        tw = dict(self.tw(), last_day=True, no_cost=self.FREE)
        b = WM.best_pickup(tw, self.ADDS)
        self.assertTrue(b["last_day"]); self.assertEqual((b["no_cost"]["add"], b["no_cost"]["drop"]), ("Free Guy", "Bench Man"))
        self.assertEqual(b["text"], "add Kevin Huerter (DET), drop Neemias Queta, today before tip; stream, this week only "
                                    "(-0.04 categories a week if kept); promises +0.28 categories this week, about +0.14 likely; "
                                    "last day of the week, pickups left expire tonight: the best swap that costs the season nothing is "
                                    "add Free Guy (MEM), drop Bench Man, today before tip, +0.05 categories promised, about +0.02 likely "
                                    "(+0.00 a week if kept); 4 of 4 pickups left")
        under = WM.best_pickup(dict(self.tw(d_exp=0.09), last_day=True, no_cost=self.FREE), self.ADDS)
        self.assertFalse(under["clears"])
        self.assertTrue(under["text"].startswith("nothing at +0.10 categories or more this week (closest: add Kevin Huerter (DET), "
                                                 "drop Neemias Queta, +0.09); last day of the week, pickups left expire tonight: "
                                                 "the best swap that costs the season nothing is add Free Guy (MEM), drop Bench Man"))

    def test_on_the_last_day_a_top_swap_that_costs_nothing_is_not_named_twice(self):
        tw = dict(self.tw(d_exp=0.0493, season_d_ecw=0.0012), last_day=True)
        tw["no_cost"] = dict(tw["rows"][0])
        self.assertEqual(WM.best_pickup(tw, self.ADDS)["text"],
                         "nothing at +0.10 categories or more this week (closest: add Kevin Huerter (DET), drop Neemias Queta, "
                         "+0.04); last day of the week, pickups left expire tonight, and this swap costs the season nothing "
                         "(+0.00 a week if kept); 4 of 4 pickups left")

    def test_on_the_last_day_no_free_swap_is_said_and_every_other_day_reads_as_before(self):
        b = WM.best_pickup(dict(self.tw(), last_day=True, no_cost=None), self.ADDS)
        self.assertTrue(b["text"].endswith("; last day of the week, pickups left expire tonight: no swap that helps this week "
                                           "costs the season nothing; 4 of 4 pickups left"))
        self.assertEqual(WM.best_pickup(dict(self.tw(), last_day=False, no_cost=None), self.ADDS)["text"],
                         WM.best_pickup(self.tw(), self.ADDS)["text"])
        spent = WM.best_pickup(dict(self.tw(), last_day=True, no_cost=self.FREE), dict(used=4, limit=4, left=0))
        self.assertEqual(spent["text"], "no pickups left (4 of 4 used)")

    def test_no_pickups_left_offers_none(self):
        b = WM.best_pickup(self.tw(), dict(used=4, limit=4, left=0))
        self.assertEqual(b["text"], "no pickups left (4 of 4 used)")
        self.assertEqual((b["add"], b["label"]), ("Kevin Huerter", "stream"))         # the record still carries the scan's row

    def test_an_unknown_limit_an_empty_table_and_a_scan_that_did_not_run_are_said(self):
        self.assertTrue(WM.best_pickup(self.tw(), dict(used=1, limit=None, left=None))["text"].endswith("; pickups left not on record"))
        self.assertTrue(WM.best_pickup(self.tw(), None)["text"].endswith("; pickups left not on record"))
        self.assertEqual(WM.best_pickup(dict(status="ran", rows=[]), self.ADDS)["text"],
                         "none, no free agent has a game left this week; 4 of 4 pickups left")
        self.assertEqual(WM.best_pickup(dict(status="no drop candidate", rows=[]), self.ADDS)["text"],
                         "not scored (no drop candidate); 4 of 4 pickups left")
        self.assertEqual(WM.best_pickup(None, self.ADDS)["text"], "not scored (no scan today); 4 of 4 pickups left")


class WinWeek(unittest.TestCase):
    """Owner 2026-10-22 ("Live + pre-week"): the chance of 5+ of 9 categories from the card's per-category chances,
    categories treated as independent (stated on the tile). Hand figures use math.comb, not the code under test."""

    def test_all_coin_flips_give_exactly_one_half(self):
        self.assertAlmostEqual(WM.win_week_chance([0.5] * 9), 0.5, places=12)

    def test_certain_categories_decide_it(self):
        self.assertEqual(WM.win_week_chance([1.0] * 5 + [0.0] * 4), 1.0)
        self.assertEqual(WM.win_week_chance([1.0] * 4 + [0.0] * 5), 0.0)

    def test_nine_equal_chances_match_the_binomial(self):
        import math
        want = sum(math.comb(9, k) * 0.7 ** k * 0.3 ** (9 - k) for k in range(5, 10))
        self.assertAlmostEqual(WM.win_week_chance([0.7] * 9), want, places=12)


class Record(unittest.TestCase):
    """End to end on fixture files and the real season pool (names from data/season/pool_season.csv)."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        j = lambda name, obj: dump(obj, os.path.join(self.d, name))
        os.makedirs(os.path.join(self.d, "actuals")); os.makedirs(os.path.join(self.d, "status"))
        pl = lambda n, team, slot, pos: dict(player=n, slot=slot, yahoo_nba_team=team, positions=pos, status=None)
        self.state = j("state.json", dict(as_of="2026-10-20", teams=[
            dict(name="MINE", seat=10, players=[pl("Nikola Jokic", "DEN", "C", ["C"]), pl("Derrick White", "BOS", "UTIL", ["PG", "SG"]),
                                                pl("Max Strus", "LAC", "IL", ["SF"])]),
            dict(name="THEIRS", seat=11, players=[pl("Tyrese Maxey", "PHI", "BN", ["PG"]), pl("Joel Embiid", "PHI", "IL", ["C"])]),
            dict(name="OTHER", seat=3, players=[])]))
        self.sched = j("sched.json", dict(owner_opponents=[dict(week=1, seat=11)]))
        with open(os.path.join(self.d, "games.csv"), "w") as f:
            f.write("date,yahoo_week,visitor,home,note\n2026-10-20,1,BOS,PHI,\n2026-10-21,1,DEN,PHI,\n2026-10-23,1,DEN,LAL,\n")
        dump(dict(date="2026-10-20", games=[dict(espn_id="g1", season_type=2)], players=[
            dict(name="Derrick White", pool_name="Derrick White", team="BOS", dnp=False, game="g1",
                 **box(fgm=4, fga=9, ftm=2, fta=2, tpm=3, pts=13, reb=4, ast=5, stl=2, blk=1, tov=1)),
            dict(name="Tyrese Maxey", pool_name="Tyrese Maxey", team="PHI", dnp=False, game="g1",
                 **box(fgm=10, fga=21, ftm=6, fta=7, tpm=4, pts=30, reb=3, ast=6, stl=1, blk=0, tov=2)),
            dict(name="Joel Embiid", pool_name="Joel Embiid", team="PHI", dnp=False, game="g1",
                 **box(fgm=9, fga=15, ftm=10, fta=12, tpm=0, pts=28, reb=11, ast=3, stl=0, blk=2, tov=4))]),
            os.path.join(self.d, "actuals", "2026-10-20.json"))
        dump(dict(date="2026-10-21", rows=[dict(player="Nikola Jokic", availability=0.5, yahoo_status="Q")]),
             os.path.join(self.d, "status", "status_2026-10-21.json"))
        self.paths = dict(state=self.state, schedule=self.sched, games=os.path.join(self.d, "games.csv"),
                          actuals=os.path.join(self.d, "actuals"), status=os.path.join(self.d, "status"))
        saved = os.environ.get("SEASON_POOL")
        self.addCleanup(lambda: os.environ.__setitem__("SEASON_POOL", saved) if saved is not None else os.environ.pop("SEASON_POOL", None))
        os.environ["SEASON_POOL"] = os.path.join(os.path.dirname(HERE), "data", "season", "pool_season.csv")

    def test_lineup_check_alerts_when_a_bench_player_plays_and_a_starter_does_not(self):
        # 2026-10-21: DEN plays, BOS does not; Jokic on the bench, White (no game) in a starting slot
        st = json.load(open(self.state))
        st["teams"][0]["players"][0]["slot"], st["teams"][0]["players"][1]["slot"] = "BN", "UTIL"
        dump(st, self.state)
        out = os.path.join(self.d, "news")
        r = subprocess.run([sys.executable, os.path.join(HERE, "lineup_check.py"), "--date", "2026-10-21",
                            "--state", self.state, "--schedule", self.sched, "--games", self.paths["games"],
                            "--actuals", self.paths["actuals"], "--status-dir", self.paths["status"],
                            "--yahoo-pull", os.path.join(self.d, "none.json"), "--out-dir", out],
                           capture_output=True, text=True)
        self.assertIn("LINEUP CHECK: ALERT", r.stdout, r.stdout + r.stderr)
        self.assertIn("PUSH: Lineup — Start Nikola Jokic (DEN) for Derrick White", r.stdout)
        rec = json.load(open(os.path.join(out, "lineup_2026-10-21.json")))
        self.assertEqual([(m["start"], m["sit"], m["kind"]) for m in rec["alerts"]], [("Nikola Jokic", "Derrick White", "empty")])

    def test_lineup_check_is_quiet_when_the_lineup_is_already_the_best(self):
        out = os.path.join(self.d, "news")
        r = subprocess.run([sys.executable, os.path.join(HERE, "lineup_check.py"), "--date", "2026-10-21",
                            "--state", self.state, "--schedule", self.sched, "--games", self.paths["games"],
                            "--actuals", self.paths["actuals"], "--status-dir", self.paths["status"],
                            "--yahoo-pull", os.path.join(self.d, "none.json"), "--out-dir", out],
                           capture_output=True, text=True)
        self.assertIn("LINEUP CHECK: OK", r.stdout, r.stdout + r.stderr)
        self.assertNotIn("PUSH:", r.stdout)

    def test_the_record_carries_to_date_projection_and_leaders_for_both_teams(self):
        rec = WM.build("2026-10-21", self.paths)
        self.assertEqual((rec["week"], rec["window"]), (1, ["2026-10-20", "2026-10-25"]))
        self.assertEqual(rec["to_date_days"], ["2026-10-20"]); self.assertEqual(rec["missing_days"], [])
        cats = {c["cat"]: c for c in rec["cats"]}
        self.assertEqual(list(cats), WM.CATS)
        self.assertEqual(cats["PTS"]["me_to_date"], 13)            # White only; Strus is IL
        self.assertEqual(cats["PTS"]["opp_to_date"], 30)           # Maxey only; Embiid is IL
        self.assertAlmostEqual(cats["FG%"]["me_to_date"], 4 / 9, places=3)
        # Jokic: 2 DEN games left x availability 0.5 = one expected game of his season line
        self.assertEqual(rec["games"]["me"]["remaining_by_player"], {"Nikola Jokic": 2})
        self.assertEqual(rec["games"]["opp"]["remaining_by_player"], {"Tyrese Maxey": 1})
        self.assertIn(cats["PTS"]["leader"], ("me", "opp", "tie"))
        self.assertGreater(cats["PTS"]["me_final"], 13)
        self.assertEqual(rec["opponent"], dict(name="THEIRS", seat=11))
        # White (BOS) has no game after 10/20 and sits below the active roster's median value: the scan runs
        self.assertEqual(rec["pickups"]["status"], "ran")
        self.assertEqual(rec["pickups"]["drop"]["player"], "Derrick White")
        self.assertTrue(rec["pickups"]["top"]); self.assertGreater(rec["pickups"]["pool_size"], 300)
        self.assertNotIn("Joel Embiid", [r["add"] for r in rec["pickups"]["top"]])   # rostered (IL) is not a free agent

    def test_an_auto_row_player_on_the_roster_is_projected_and_an_il_auto_row_is_not(self):
        # owner 2026-11-16 (card: "Build both fixes"): a rostered player outside the pooled list sits in the team's
        # "unpooled" rows (Mario Hezonja, 2026-11-15); his pool line (an auto row) now counts in the week card
        st = json.load(open(self.state))
        st["teams"][0]["unpooled"] = [dict(player="Anthony Edwards", slot="UTIL", nba_team="MIN", positions=["SG"], status=None),
                                      dict(player="Tyrese Haliburton", slot="IL", nba_team="IND", positions=["PG"], status=None)]
        dump(st, self.state)
        with open(self.paths["games"], "a") as f:
            f.write("2026-10-22,1,MIN,IND,\n")
        rec = WM.build("2026-10-21", self.paths)
        self.assertEqual(rec["games"]["me"]["remaining_by_player"], {"Nikola Jokic": 2, "Anthony Edwards": 1})

    def test_the_espn_return_date_reaches_the_card_from_the_days_feed_file(self):
        dump(dict(date="2026-10-21", rows=[dict(player="Nikola Jokic", team="DEN", status="Out", return_date="2026-10-23")]),
             os.path.join(self.paths["status"], "espn_injuries_2026-10-21.json"))
        st = json.load(open(os.path.join(self.paths["status"], "status_2026-10-21.json")))
        st["rows"][0]["availability"] = 0.0
        dump(st, os.path.join(self.paths["status"], "status_2026-10-21.json"))
        rec = WM.build("2026-10-21", self.paths)
        self.assertEqual(rec["games"]["me"]["remaining_by_player"], {"Nikola Jokic": 1})   # 10-23 only
        self.assertEqual(rec["return_dates"], dict(file="espn_injuries_2026-10-21.json", players={"Nikola Jokic": "2026-10-23"}))

    def test_no_feed_file_means_no_return_dates_and_the_record_and_the_printed_line_say_so(self):
        """Owner 2026-12-28 (council 4-1): on 12-26 a scratch run without the injury feed beside the status file quoted
        week-9 odds of 43.2% that the same day's records put at 35.0%, and nothing on the page said a file was missing."""
        rec = WM.build("2026-10-21", self.paths)
        self.assertEqual((rec["return_dates"]["file"], rec["return_dates"]["players"]), (None, {}))
        w = rec["return_dates"]["warning"]
        self.assertIn("espn_injuries_2026-10-21.json is not beside status_2026-10-21.json", w)
        self.assertIn("keeps today's tag all week", w)
        self.assertIn(w, self.cli().stdout)
        dump(dict(date="2026-10-21", rows=[dict(player="Nikola Jokic", status="Out", return_date="2026-10-23")]),
             os.path.join(self.paths["status"], "espn_injuries_2026-10-21.json"))
        self.assertNotIn("warning", WM.build("2026-10-21", self.paths)["return_dates"])
        out = self.cli().stdout
        self.assertRegex(out, r"(?m)^WEEK MATCHUP: PASS"); self.assertNotIn("WARNING", out)

    def feed(self, dated, blank):
        """An injury feed with `dated` rows that carry a date (Jokic first) and `blank` rows that carry none."""
        names = ["Nikola Jokic"] + [f"Made Up {i}" for i in range(dated + blank)]
        dump(dict(date="2026-10-21", rows=[dict(player=n, status="Out", return_date="2026-10-23" if i < dated else None)
                                           for i, n in enumerate(names[:dated + blank])]),
             os.path.join(self.paths["status"], "espn_injuries_2026-10-21.json"))
        return WM.build("2026-10-21", self.paths)["return_dates"]

    def test_a_feed_that_arrives_with_blank_dates_warns_and_the_dates_it_has_are_used(self):
        # owner 2026-12-28 ("1"): the file was there and its dates were empty, and nothing said so; the check read only
        # whether the file existed. Every one of the 121 files on season/daily holds a date in 98.9% of its rows or more
        r = self.feed(dated=0, blank=100)
        self.assertEqual((r["file"], r["players"]), ("espn_injuries_2026-10-21.json", {}))
        self.assertIn("ESPN's return dates are missing: 0 of 100 rows in espn_injuries_2026-10-21.json carry one", r["warning"])
        self.assertIn("keeps today's tag all week", r["warning"])
        self.assertIn(r["warning"], self.cli().stdout)
        r = self.feed(dated=79, blank=21)
        self.assertIn("79 of 100 rows", r["warning"]); self.assertEqual(r["players"], {"Nikola Jokic": "2026-10-23"})
        self.assertNotIn("warning", self.feed(dated=80, blank=20))

    def test_a_feed_with_no_rows_at_all_warns(self):
        self.assertIn("0 of 0 rows", self.feed(dated=0, blank=0)["warning"])

    def tips(self, state, name, tip="2026-10-21T18:00Z"):
        p = os.path.join(self.paths["status"], "tips_2026-10-21_pm.json")
        return dump(dict(date="2026-10-21", fetched="2026-10-21T22:03:40Z",
                         games=[dict(away="DEN", home="PHI", tip_utc=tip, state=state, status=name)]), p)

    def test_the_afternoon_card_names_no_move_for_a_game_that_has_started(self):
        # owner 2026-12-28 ("1"): DEN at PHI is today's only game; Jokic sits on the bench, White (no game) holds a slot
        st = json.load(open(self.state))
        st["teams"][0]["players"][0]["slot"], st["teams"][0]["players"][1]["slot"] = "BN", "UTIL"
        dump(st, self.state)
        build = lambda **k: WM.build("2026-10-21", dict(self.paths, pairs=[dict(add="Austin Reaves", drop="Derrick White")], **k), now="2026-10-21T22:04Z")
        plain = build()
        self.assertNotIn("tips", plain)                                    # the 5 AM card: nothing has started, nothing is said
        self.assertEqual([m["start"] for m in plain["lineup_today"]["moves"]], ["Nikola Jokic"])
        before = build(tips=self.tips("pre", "STATUS_SCHEDULED", tip="2026-10-21T23:00Z"))
        self.assertEqual((before["tips"]["started"], before["tips"]["mine"]), ([], []))
        self.assertEqual(before["lineup_today"], plain["lineup_today"]); self.assertEqual(before["pickups"], plain["pickups"])
        rec = build(tips=self.tips("in", "STATUS_IN_PROGRESS"))
        self.assertEqual((rec["tips"]["started"], rec["tips"]["mine"], rec["tips"]["games"]), (["DEN at PHI"], ["Nikola Jokic"], 1))
        self.assertEqual((rec["lineup_today"]["moves"], rec["lineup_today"]["alerts"], rec["lineup_today"]["replacements"]), ([], [], {}))
        same = lambda r: {x["team"] for x in r["pickups"]["this_week"]["rows"] if x["timing"] == "same day"}
        self.assertEqual(same(plain), {"DEN", "PHI"}); self.assertEqual(same(rec), set())
        self.assertEqual(rec["games"], plain["games"]); self.assertEqual(rec["cats"], plain["cats"])   # the forecast is untouched
        self.assertTrue(rec["inputs"]["tips"]["path"].endswith("tips_2026-10-21_pm.json")); self.assertTrue(rec["inputs"]["tips"]["sha256"])

    def test_a_postponed_game_is_no_game_today(self):
        rec = WM.build("2026-10-21", dict(self.paths, tips=self.tips("post", "STATUS_POSTPONED")), now="2026-10-21T22:04Z")
        self.assertEqual((rec["tips"]["off"], rec["tips"]["started"]), (["DEN at PHI"], []))
        self.assertEqual(rec["games"]["me"]["remaining_by_player"], {"Nikola Jokic": 1})             # 10-23 is left
        self.assertFalse(rec["lineup_today"]["games_today"])

    def test_tip_times_that_cannot_be_read_leave_the_card_as_it_was_and_say_so(self):
        plain = WM.build("2026-10-21", self.paths)
        rec = WM.build("2026-10-21", dict(self.paths, tips=os.path.join(self.d, "none.json")))
        self.assertIn("tip times could not be read", rec["tips"]["warning"])
        self.assertEqual(rec["pickups"], plain["pickups"]); self.assertEqual(rec["lineup_today"], plain["lineup_today"])

    def cli(self):
        return subprocess.run([sys.executable, os.path.join(HERE, "week_matchup.py"), "--date", "2026-10-21", "--out-dir", os.path.join(self.d, "out"),
                               "--state", self.state, "--schedule", self.sched, "--games", self.paths["games"],
                               "--actuals", self.paths["actuals"], "--status-dir", self.paths["status"],
                               "--yahoo-pull", os.path.join(self.d, "no_pull.json")], capture_output=True, text=True, env=dict(os.environ))

    def test_a_line_the_kits_file_spells_differently_still_counts_for_its_roster(self):
        # owner 2026-10-22 (the name-mismatch fix): Darius Acuff Jr.'s 10/21 game was missing from the rebuild because
        # the box pull left it unpooled ("Darius Acuff" in the kit's file); his 12 points now count for THEIRS
        st = json.load(open(self.state))
        st["teams"][1]["players"].append(dict(player="Darius Acuff Jr.", slot="UTIL", yahoo_nba_team="SAC", positions=["PG"], status=None))
        dump(st, self.state)
        f = os.path.join(self.paths["actuals"], "2026-10-20.json"); box_rec = json.load(open(f))
        box_rec["players"].append(dict(name="Darius Acuff Jr.", pool_name=None, team="SAC", dnp=False, game="g1",
                                       **box(fgm=5, fga=24, ftm=2, fta=5, tpm=0, pts=12, reb=3, ast=3, stl=3, blk=0, tov=4)))
        dump(box_rec, f)
        cats = {c["cat"]: c for c in WM.build("2026-10-21", self.paths)["cats"]}
        self.assertEqual(cats["PTS"]["opp_to_date"], 42)            # Maxey 30 + Acuff 12

    def test_the_card_carries_each_categorys_chance_and_the_this_week_scan_runs_before_anyone_finishes(self):
        rec = WM.build("2026-10-20", self.paths)
        ps = [c["p_win"] for c in rec["cats"]]
        self.assertTrue(all(0.0 <= x <= 1.0 for x in ps))
        self.assertAlmostEqual(rec["exp_cats"], sum(ps), places=3)    # each p_win is rounded to 4 places on the card
        self.assertAlmostEqual(rec["p_5plus"], WM.win_week_chance([c["p_win"] for c in rec["cats"]]), places=3)
        tw = rec["pickups"]["this_week"]
        self.assertEqual(tw["status"], "ran")
        self.assertEqual(tw["drops"], ["Derrick White"])           # below the median, not finished on 10/20
        self.assertTrue(tw["rows"])
        self.assertTrue(all(r["games"] > 0 for r in tw["rows"]))   # no playable game: listed apart, not ranked
        self.assertIsInstance(tw["no_games"], list)
        top = tw["rows"][0]
        self.assertEqual(sorted(top["d_cat"]), sorted(WM.CATS))
        self.assertIsInstance(top["season_d_ecw"], float)
        self.assertNotIn("Joel Embiid", [r["add"] for r in tw["rows"]])

    def test_before_anyone_finishes_the_scan_says_so_and_names_who_finishes_next(self):
        rec = WM.build("2026-10-20", self.paths)
        self.assertEqual(rec["to_date_days"], [])
        self.assertEqual(rec["pickups"]["status"], "no finished low-value player")
        self.assertIn("Derrick White", [x["player"] for x in rec["pickups"]["next_finish"]])

    def test_a_weeks_last_day_scans_every_drop_for_a_swap_that_costs_the_season_nothing(self):
        # owner 2026-12-28 (council 4-1): the table keeps each add's best drop only, and that drop may cost the season
        with open(self.paths["games"], "a") as f:
            f.write("2026-10-25,1,LAL,DEN,\n")
        tw = WM.build("2026-10-25", self.paths)["pickups"]["this_week"]
        self.assertTrue(tw["last_day"])
        r = tw["no_cost"]
        self.assertGreaterEqual(round(r["season_d_ecw"], 2), 0.0); self.assertGreater(r["d_exp"], 0.005); self.assertEqual(r["games"], 1)
        better = [x for x in tw["rows"] if x["d_exp"] > r["d_exp"] + 1e-9 and round(x["season_d_ecw"], 2) >= 0]
        self.assertEqual(better, [])                                          # no table row beats it at no season cost
        other = WM.build("2026-10-21", self.paths)["pickups"]["this_week"]
        self.assertFalse(other["last_day"]); self.assertIsNone(other["no_cost"])

    def test_a_week_day_with_games_and_no_box_score_file_is_named_missing(self):
        rec = WM.build("2026-10-22", self.paths)
        self.assertEqual(rec["to_date_days"], ["2026-10-20"])
        self.assertEqual(rec["missing_days"], ["2026-10-21"])

    def test_cli_writes_the_record_and_prints_pass(self):
        out = os.path.join(self.d, "out")
        p = subprocess.run([sys.executable, os.path.join(HERE, "week_matchup.py"), "--date", "2026-10-21", "--out-dir", out,
                            "--state", self.state, "--schedule", self.sched, "--games", self.paths["games"],
                            "--actuals", self.paths["actuals"], "--status-dir", self.paths["status"],
                            "--yahoo-pull", os.path.join(self.d, "no_pull.json")],
                           capture_output=True, text=True, env=dict(os.environ))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertRegex(p.stdout, r"(?m)^WEEK MATCHUP: PASS")
        self.assertTrue(os.path.exists(os.path.join(out, "week_matchup_2026-10-21.json")))
        # owner 2026-12-22: the line the morning report copies names the best pickup, in the record's own words
        rec = json.load(open(os.path.join(out, "week_matchup_2026-10-21.json"), encoding="utf-8"))
        self.assertIn("best pickup: " + rec["best_pickup"]["text"], p.stdout)
        self.assertEqual(rec["best_pickup"]["add"], rec["pickups"]["this_week"]["rows"][0]["add"])
        self.assertIn(f"({rec['pickups']['this_week']['pool_size']} free agents scored from the kit pool)", p.stdout)
        self.assertNotIn("no finished low-value player", p.stdout)

    # ---- A: Yahoo's own week totals for the to-date column, the rebuild kept as the cross-check (owner 2026-10-21)
    def pull(self, me_pts=13, names=("MINE", "THEIRS"), fas=None):
        """A Flaim pull: the week-1 matchup between `names` (MINE's line is White's 10/20 box score with PTS
        `me_pts`; THEIRS's is Maxey's) and, when given, Yahoo's available-player list."""
        me = TFL.side(11, names[0], 9, 4, 2, 2, (3, me_pts, 4, 5, 2, 1, 1), 2)
        opp = TFL.side(10, names[1], 21, 10, 7, 6, (4, 30, 3, 6, 1, 0, 2), 1)
        p = dict(source="flaim", matchups={"1": TFL.matchups(1, [(opp, me)])["data"]}, rosters={},
                 free_agents=TFL.free_agents(fas)["data"] if fas is not None else None)
        return dump(p, os.path.join(self.d, f"pull_{me_pts}_{names[0]}.json"))

    def test_yahoos_totals_are_the_to_date_column_and_a_rebuild_difference_is_listed(self):
        rec = WM.build("2026-10-21", dict(self.paths, yahoo_pull=self.pull(me_pts=15)))
        cats = {c["cat"]: c for c in rec["cats"]}
        self.assertEqual(cats["PTS"]["me_to_date"], 15)                      # Yahoo's figure, not the rebuild's 13
        self.assertEqual(cats["PTS"]["opp_to_date"], 30)
        src = rec["to_date_source"]
        self.assertEqual(src["source"], "yahoo")
        self.assertFalse(src["rebuild_agrees"])
        self.assertEqual(src["differences"], [dict(side="me", stat="pts", yahoo=15, rebuild=13)])
        self.assertEqual(src["yahoo_games_remaining"], dict(me=2, opp=1))
        self.assertEqual(rec["totals"]["me"]["to_date"]["pts"], 15)
        self.assertEqual(rec["totals"]["me"]["rebuild_to_date"]["pts"], 13)
        # the final adds the projection to Yahoo's figure: 15 + Jokic's expected points
        self.assertAlmostEqual(cats["PTS"]["me_final"], round(15 + rec["totals"]["me"]["remaining"]["pts"], 1), places=1)

    def test_when_the_rebuild_matches_yahoo_on_every_stat_the_record_says_so(self):
        src = WM.build("2026-10-21", dict(self.paths, yahoo_pull=self.pull()))["to_date_source"]
        self.assertEqual((src["source"], src["rebuild_agrees"], src["differences"]), ("yahoo", True, []))

    # ---- the rebuild reads each past day's Yahoo lineup (owner 2026-10-22, "Read daily rosters")
    def daily_pull(self, fname, days, matchup=True):
        """A Flaim pull carrying Yahoo's lineups by day; days is {(team id, Yahoo name): {date: [(player, slot)]}}."""
        p = json.load(open(self.pull())) if matchup else dict(source="flaim", matchups={}, rosters={}, free_agents=None)
        p["daily"] = {}
        for (tid, name), by_day in days.items():
            for day, players in by_day.items():
                r = TFL.roster(tid, name, [(n, "PHI", "PG", slot, None) for n, slot in players], snapshot=day)["data"]
                p["daily"].setdefault(r["teamKey"], {})[day] = r
        return dump(p, os.path.join(self.d, fname))

    def test_a_days_yahoo_lineup_counts_its_active_slots_and_not_its_bench(self):
        # that day Maxey sat on THEIRS's bench and Embiid (IL in today's state) started at C: Embiid's 28 count
        pull = self.daily_pull("pull_2026-10-21.json", {(10, "THEIRS"): {"2026-10-20": [("Tyrese Maxey", "BN"), ("Joel Embiid", "C")]}})
        rec = WM.build("2026-10-21", dict(self.paths, yahoo_pull=pull))
        self.assertEqual(rec["totals"]["opp"]["rebuild_to_date"]["pts"], 28)
        self.assertEqual(rec["games"]["opp"]["to_date_benched"], [["2026-10-20", "Tyrese Maxey"]])
        self.assertEqual(rec["rebuild_rosters"]["opp"], {"2026-10-20": "yahoo"})

    def test_a_player_dropped_after_playing_still_counts_on_his_day(self):
        # Darius Acuff Jr. started for THEIRS on 10/20 and is on no roster in today's state
        f = os.path.join(self.paths["actuals"], "2026-10-20.json"); box_rec = json.load(open(f))
        box_rec["players"].append(dict(name="Darius Acuff Jr.", pool_name=None, team="SAC", dnp=False, game="g1",
                                       **box(fgm=5, fga=24, ftm=2, fta=5, tpm=0, pts=12, reb=3, ast=3, stl=3, blk=0, tov=4)))
        dump(box_rec, f)
        pull = self.daily_pull("pull_2026-10-21.json", {(10, "THEIRS"): {"2026-10-20": [("Tyrese Maxey", "PG"), ("Darius Acuff Jr.", "Util")]}})
        rec = WM.build("2026-10-21", dict(self.paths, yahoo_pull=pull))
        self.assertEqual(rec["totals"]["opp"]["rebuild_to_date"]["pts"], 42)       # Maxey 30 + Acuff 12

    def test_a_day_without_a_yahoo_lineup_falls_back_to_todays_roster_and_says_so(self):
        pull = self.daily_pull("pull_2026-10-21.json", {(11, "MINE"): {"2026-10-20": [("Derrick White", "SG"), ("Nikola Jokic", "C")]}})
        rec = WM.build("2026-10-21", dict(self.paths, yahoo_pull=pull))
        self.assertEqual(rec["rebuild_rosters"], dict(me={"2026-10-20": "yahoo"}, opp={"2026-10-20": "today"}))
        self.assertEqual(rec["totals"]["opp"]["rebuild_to_date"]["pts"], 30)       # Maxey, today's rule
        self.assertEqual(rec["totals"]["me"]["rebuild_to_date"]["pts"], 13)

    def test_a_lineup_pinned_by_an_earlier_run_this_week_is_read(self):
        self.daily_pull("pull_2026-10-21.json", {(10, "THEIRS"): {"2026-10-20": [("Tyrese Maxey", "BN"), ("Joel Embiid", "C")]}},
                        matchup=False)
        run = dump(json.load(open(self.pull())), os.path.join(self.d, "pull_2026-10-22.json"))   # today's: no lineups
        rec = WM.build("2026-10-22", dict(self.paths, yahoo_pull=run))
        self.assertEqual(rec["totals"]["opp"]["rebuild_to_date"]["pts"], 28)
        self.assertEqual(rec["rebuild_rosters"]["opp"], {"2026-10-20": "yahoo"})

    def test_no_pull_file_falls_back_to_the_rebuild_and_says_why(self):
        rec = WM.build("2026-10-21", dict(self.paths, yahoo_pull=os.path.join(self.d, "absent.json")))
        self.assertEqual(rec["to_date_source"]["source"], "rebuild")
        self.assertIn("no Yahoo pull", rec["to_date_source"]["reason"])
        self.assertEqual({c["cat"]: c for c in rec["cats"]}["PTS"]["me_to_date"], 13)

    def test_an_unreadable_pull_falls_back_and_the_card_still_builds(self):
        bad = os.path.join(self.d, "torn.json")
        with open(bad, "w") as f:
            f.write('{"source": "flaim", "matchups": {')
        rec = WM.build("2026-10-21", dict(self.paths, yahoo_pull=bad))
        self.assertEqual(rec["to_date_source"]["source"], "rebuild")
        self.assertIn("unreadable", rec["to_date_source"]["reason"])
        self.assertEqual(rec["pickups"]["pool"]["source"], "kit")

    def test_a_matchup_that_does_not_name_both_teams_falls_back_and_names_them(self):
        src = WM.build("2026-10-21", dict(self.paths, yahoo_pull=self.pull(names=("Renamed", "THEIRS"))))["to_date_source"]
        self.assertEqual(src["source"], "rebuild")
        self.assertIn("MINE", src["reason"]); self.assertIn("THEIRS", src["reason"])

    def test_a_team_renamed_on_yahoo_is_found_by_its_roster_in_the_pull(self):
        p = json.load(open(self.pull(names=("Renamed", "THEIRS"))))
        p["rosters"] = {"t11": TFL.roster(11, "Renamed", [("Nikola Jokić", "DEN", "C", "C", None),
                                                          ("Derrick White", "BOS", "PG,SG", "Util", None),
                                                          ("Max Strus", "LAC", "SF", "IL", None)])["data"]}
        src = WM.build("2026-10-21", dict(self.paths, yahoo_pull=dump(p, os.path.join(self.d, "renamed.json"))))["to_date_source"]
        self.assertEqual((src["source"], src["yahoo_names"]), ("yahoo", dict(me="Renamed", opp="THEIRS")))

    # ---- D: Yahoo's available-player list is the pickup pool (owner 2026-10-21)
    def test_yahoos_free_agent_list_is_the_pickup_pool_and_every_exclusion_is_named(self):
        fas = [("Jrue Holiday", "POR", "PG,SG", None), ("Not In The Pool", "BOS", "C", None),
               ("Isaiah Stewart", "MEM", "PF,C", "D"), ("Anthony Black", "ORL", "PG,SG,SF", "O"),
               ("Derrick White", "BOS", "PG,SG", None), ("A Made-Up Letter", "BOS", "C", "ZZ")]
        rec = WM.build("2026-10-21", dict(self.paths, yahoo_pull=self.pull(fas=fas)))
        pk = rec["pickups"]
        self.assertEqual(pk["status"], "ran")
        pool = pk["pool"]
        self.assertEqual((pool["source"], pool["listed"], pk["pool_size"]), ("yahoo", 6, 2))
        self.assertEqual(sorted(r["add"] for r in pk["top"]), ["Isaiah Stewart", "Jrue Holiday"])
        self.assertEqual({r["add"]: r["status"] for r in pk["top"]}["Isaiah Stewart"], "D")  # doubtful, scored at 0.25
        self.assertEqual([x["name"] for x in pool["unknown_status"]], ["A Made-Up Letter"])  # unknown: never guessed
        self.assertEqual([x["name"] for x in pool["out"]], ["Anthony Black"])
        self.assertEqual([x["name"] for x in pool["not_projected"]], ["Not In The Pool"])
        self.assertEqual([x["name"] for x in pool["skipped"]], ["Derrick White"])           # rostered in the state
        self.assertGreater(pool["kit_pool_not_listed"], 300)

    def test_without_a_yahoo_list_the_pool_is_the_kits_and_says_so(self):
        pk = WM.build("2026-10-21", dict(self.paths, yahoo_pull=self.pull()))["pickups"]
        self.assertEqual(pk["pool"]["source"], "kit")
        self.assertGreater(pk["pool_size"], 300)

    def test_a_rostered_player_outside_the_pool_never_enters_the_kits_pickup_pool(self):
        # owner 2026-11-16: an auto-row player rostered in the league sits in state["unpooled"], not in a team's
        # players; the kit-pool fallback must not offer him (the waiver-scan twin was fixed in #273)
        base = WM.build("2026-10-21", dict(self.paths, yahoo_pull=self.pull()))["pickups"]["pool_size"]
        st = json.load(open(self.state))
        st["unpooled"] = [dict(player="Jrue Holiday", fantasy_team="THEIRS", seat=10, slot="BN", nba_team="POR")]
        dump(st, self.state)
        pk = WM.build("2026-10-21", dict(self.paths, yahoo_pull=self.pull()))["pickups"]
        self.assertEqual(pk["pool_size"], base - 1)
        self.assertNotIn("Jrue Holiday", [r["add"] for r in pk["top"]])


class MatchupBoard(Record):
    """Owner 2026-10-23 (the Today page as a matchup board): both teams' players by today's slot, each with his week
    to date rebuilt from the box scores and today's game; the totals row stays Yahoo's (or the rebuild's) figure."""

    def board(self, date="2026-10-21"):
        return WM.build(date, self.paths)["board"]

    def test_each_side_lists_its_players_in_slot_order_with_slot_status_and_team(self):
        b = self.board()
        me = [(r["slot"], r["player"], r["team"]) for r in b["me"]["rows"]]
        self.assertEqual(me, [("C", "Nikola Jokic", "DEN"), ("UTIL", "Derrick White", "BOS"), ("IL", "Max Strus", "LAC")])
        opp = [(r["slot"], r["player"]) for r in b["opp"]["rows"]]
        self.assertEqual(opp, [("BN", "Tyrese Maxey"), ("IL", "Joel Embiid")])
        self.assertEqual((b["me"]["name"], b["opp"]["name"]), ("MINE", "THEIRS"))

    def test_a_players_week_line_is_his_counted_box_scores_and_none_when_he_has_not_counted(self):
        rows = {r["player"]: r for side in ("me", "opp") for r in self.board()[side]["rows"]}
        self.assertEqual(rows["Derrick White"]["to_date"]["pts"], 13)
        self.assertEqual(rows["Derrick White"]["to_date"]["tpm"], 3)
        self.assertEqual(rows["Derrick White"]["games"], 1)
        self.assertEqual(rows["Tyrese Maxey"]["to_date"]["pts"], 30)   # a fallback day counts every non-IL player who played
        self.assertIsNone(rows["Nikola Jokic"]["to_date"])                # DEN had no game on 10/20
        self.assertIsNone(rows["Joel Embiid"]["to_date"])                 # IL: his 28 points do not count
        self.assertEqual(rows["Joel Embiid"]["games"], 0)

    def test_the_rows_plus_departed_players_sum_to_the_rebuild_and_the_board_says_whether_yahoo_agrees(self):
        rec = WM.build("2026-10-21", self.paths)
        for side in ("me", "opp"):
            s = rec["board"][side]
            tot = {k: sum((r["to_date"] or {}).get(k, 0) for r in s["rows"]) + s["departed"]["to_date"].get(k, 0)
                   for k in WM.STATS}
            self.assertEqual(tot, rec["totals"][side]["rebuild_to_date"])
            self.assertEqual(s["totals"], rec["totals"][side]["to_date"])
            self.assertIs(s["rows_match_totals"], tot == rec["totals"][side]["to_date"])

    def test_todays_game_reads_vs_at_home_and_at_on_the_road_and_none_without_a_game(self):
        rows = {r["player"]: r for side in ("me", "opp") for r in self.board()[side]["rows"]}
        self.assertEqual(rows["Nikola Jokic"]["today"], "@ PHI")    # 2026-10-21: DEN at PHI
        self.assertEqual(rows["Tyrese Maxey"]["today"], "vs DEN")
        self.assertIsNone(rows["Derrick White"]["today"])

    def test_the_score_counts_the_categories_each_side_leads_to_date(self):
        rec = WM.build("2026-10-21", self.paths)
        lead = [c["leader_to_date"] for c in rec["cats"]]
        self.assertEqual(rec["board"]["score"], dict(me=lead.count("me"), opp=lead.count("opp"), tie=lead.count("tie")))


class YahooFreeAgents(unittest.TestCase):
    def test_letters_tier_names_resolve_and_unknowns_are_set_aside(self):
        pool = [dict(player="Jrue Holiday"), dict(player="Nikola Vucevic"), dict(player="Max Strus")]
        entries = [dict(name="Jrue Holiday", team="POR", position="PG,SG"),
                   dict(name="Nikola Vučević", team="ORL", position="C", status="Q"),
                   dict(name="Max Strus", team="CLE", position="SF", status="NA"),
                   dict(name="Isaiah Stewart", team="MEM", position="PF,C", status="D"),
                   dict(name="A Made-Up Letter", team="BOS", position="C", status="ZZ"),
                   dict(name="Hugo González", team="BOS", position="SF")]
        pool.append(dict(player="Isaiah Stewart"))
        scored, out, unknown, notp = WM.yahoo_free_agents(entries, pool)
        self.assertEqual([(s["player"], s["availability"], s["positions"]) for s in scored],
                         [("Jrue Holiday", 1.0, ["PG", "SG"]), ("Nikola Vucevic", 0.5, ["C"]),
                          ("Isaiah Stewart", 0.25, ["PF", "C"])])                # D = doubtful (owner 2026-10-21)
        self.assertEqual([x["name"] for x in out], ["Max Strus"])
        self.assertEqual([x["name"] for x in unknown], ["A Made-Up Letter"])
        self.assertEqual([x["name"] for x in notp], ["Hugo González"])


class TeamKeys(unittest.TestCase):
    """F3 (owner 2026-11-10): a team is followed by its Yahoo team key, so a rename cannot lose its records."""
    K = "478.l.36464.t.11"

    def pulls(self):
        d = tempfile.mkdtemp()
        def pin(day, name, lineup_day, extra=None):
            rec = dict(source="flaim", rosters={self.K: dict(teamKey=self.K, teamName=name, players=[dict(name="A One"), dict(name="B Two")])},
                       daily={self.K: {lineup_day: dict(teamKey=self.K, teamName=name, players=[dict(name="A One", selectedPosition="PG")])}},
                       matchups={}, free_agents=None)
            rec.update(extra or {})
            p = os.path.join(d, f"pull_{day}.json")
            json.dump(rec, open(p, "w"))
            return p
        pin("2026-11-10", "Old Name", "2026-11-09")
        return pin("2026-11-11", "New Name", "2026-11-10")

    def test_dated_lineups_follow_the_key_across_a_rename(self):
        run = self.pulls()
        by_name = WM.week_lineups(run, "2026-11-09", "2026-11-11")
        self.assertEqual(sorted(by_name), ["New Name", "Old Name"])                 # the name splits the week in two
        by_key = WM.week_lineups(run, "2026-11-09", "2026-11-11", by="key")
        self.assertEqual(sorted(by_key[self.K]), ["2026-11-09", "2026-11-10"])

    def test_team_key_reads_the_pulled_roster_and_survives_a_stale_state_name(self):
        pull = json.load(open(self.pulls()))
        self.assertEqual(WM.team_key(dict(name="New Name", players=[]), pull), self.K)
        stale = dict(name="Old Name", players=[dict(player="A One"), dict(player="B Two")])
        self.assertEqual(WM.team_key(stale, pull), self.K)                          # by roster overlap (yahoo_name)
        self.assertIsNone(WM.team_key(dict(name="Nobody", players=[dict(player="Z")]), pull))
        self.assertIsNone(WM.team_key(dict(name="New Name", players=[]), dict(rosters={})))
        self.assertIsNone(WM.team_key(dict(name="New Name", players=[]), None))

    def test_team_lineups_use_the_key_and_fall_back_to_the_name(self):
        run = self.pulls()
        pull = json.load(open(run))
        team = dict(name="New Name", players=[])
        got = WM.team_lineups(team, pull, run, "2026-11-09", "2026-11-11", "New Name")
        self.assertEqual(sorted(got), ["2026-11-09", "2026-11-10"])
        # a pull with no rosters gives no key: the name is used, as before
        got = WM.team_lineups(team, dict(rosters={}), run, "2026-11-09", "2026-11-11", "New Name")
        self.assertEqual(sorted(got), ["2026-11-10"])

    def test_the_adds_counter_finds_my_key_under_a_stale_state_name(self):
        pull = json.load(open(self.pulls()))
        pull["league_info"] = dict(maxWeeklyAdds=4)
        d = tempfile.mkdtemp(); tx = os.path.join(d, "tx.json")
        json.dump(dict(rows=[dict(type="add", date="2026-11-10", team_ids=[self.K], players_added=[dict(name="A One")], players_dropped=[])]), open(tx, "w"))
        stale = dict(name="Old Name", players=[dict(player="A One"), dict(player="B Two")])
        r = WM._adds_block("2026-11-11", "2026-11-09", pull, dict(league_tx=tx), stale)
        self.assertEqual((r["used"], r["left"]), (1, 3))


class LineupGap(unittest.TestCase):
    """Owner 2026-11-11 (audit pick D): Yahoo's games-left counts players in active slots on the coming days; the
    card's own count is the best daily fill. A wide gap means lineups are not set (a new add starts on the bench)."""
    def test_a_wide_gap_is_recorded_with_both_counts(self):
        self.assertEqual(WM.lineup_gap(22, 31), dict(yahoo=22, kit=31, short=9))

    def test_a_small_gap_or_no_yahoo_count_is_no_warning(self):
        self.assertIsNone(WM.lineup_gap(29, 31))     # under LINEUP_GAP_GAMES
        self.assertIsNone(WM.lineup_gap(None, 31))
        self.assertIsNone(WM.lineup_gap(33, 31))     # Yahoo above the card: nothing to set
        self.assertEqual(WM.LINEUP_GAP_GAMES, 3)


class CaptureInputs(unittest.TestCase):
    """Owner 2026-11-11 (audit pick C): the package scan reads the week card's own inputs, handed out by build."""
    def test_default_paths_are_the_command_lines(self):
        p = WM.default_paths("2026-11-11")
        self.assertEqual(os.path.basename(p["yahoo_pull"]), "pull_2026-11-11.json")
        self.assertEqual(set(p), {"state", "schedule", "games", "actuals", "status", "yahoo_pull", "league_tx", "news_dir", "pairs"})
        self.assertEqual(WM.default_paths("2026-11-11", yahoo_pull="/x/p.json")["yahoo_pull"], "/x/p.json")

    def test_build_takes_a_capture_argument(self):
        import inspect
        self.assertIn("capture", inspect.signature(WM.build).parameters)
        self.assertIsNone(inspect.signature(WM.build).parameters["capture"].default)


if __name__ == "__main__":
    unittest.main(verbosity=2)


class PoolDefault(Record):
    """Owner 2026-10-23 (D2): a hand run of week_matchup.py or lineup_check.py uses the season pool
    (data/season/pool_season.csv) when it exists and SEASON_POOL is unset, and names the pool it ran on."""
    def setUp(self):
        super().setUp()
        os.environ.pop("SEASON_POOL", None)

    def test_build_defaults_to_the_season_pool_when_present_and_names_it(self):
        rec = WM.build("2026-10-21", self.paths)
        self.assertTrue(str(rec["inputs"]["pool"]["path"]).endswith(os.path.join("data", "season", "pool_season.csv")), rec["inputs"]["pool"])

    def test_the_lineup_check_names_the_pool_it_ran_on(self):
        out = os.path.join(self.d, "news")
        r = subprocess.run([sys.executable, os.path.join(HERE, "lineup_check.py"), "--date", "2026-10-21",
                            "--state", self.state, "--schedule", self.sched, "--games", self.paths["games"],
                            "--actuals", self.paths["actuals"], "--status-dir", self.paths["status"],
                            "--yahoo-pull", os.path.join(self.d, "none.json"), "--out-dir", out],
                           capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "SEASON_POOL"})
        self.assertIn("pool pool_season.csv", r.stdout, r.stdout + r.stderr)


class StatusFileOverride(Record):
    """Owner 2026-11-06: an afternoon refresh names its status file (status_<date>_pm.json) instead of the newest one
    dated on or before the day."""
    def test_a_named_status_file_is_the_one_read(self):
        pm = os.path.join(self.d, "status", "status_2026-10-21_pm.json")
        dump(dict(date="2026-10-21", rows=[dict(player="Nikola Jokic", availability=0.0, tier="out")]), pm)
        rec = WM.build("2026-10-21", dict(self.paths, status_file=pm))
        self.assertEqual(rec["status_file"], "status_2026-10-21_pm.json")
        rec_am = WM.build("2026-10-21", self.paths)
        self.assertNotEqual(rec_am["status_file"], "status_2026-10-21_pm.json")   # the newest dated <= day: the morning's


class SeasonCostRoster(Record):
    """Owner 2026-11-10 (audit F1): the week card's season cost of a drop is measured against rosters built the
    simulator's way: a rival's unpooled player with a pool row counts."""
    def test_a_rivals_auto_row_player_is_in_the_season_cost_rosters(self):
        st = json.load(open(self.state))
        other = next(t for t in st["teams"] if t["seat"] == 3)
        other["unpooled"] = [dict(player="Kevin Durant", slot="BN", nba_team="HOU", positions=["SF"], status=None)]
        dump(st, self.state)
        seen, real = [], WM.CG.arena.team_week_model
        WM.CG.arena.team_week_model = lambda r, cv: (seen.append([p["player"] for p in r]), real(r, cv))[1]
        try:
            WM.build("2026-10-21", self.paths)
        finally:
            WM.CG.arena.team_week_model = real
        self.assertTrue(seen, "the season-cost block did not run on this fixture")
        self.assertTrue(any("Kevin Durant" in r for r in seen))


class StatusRange(Record):
    """Owner 2026-11-10 (audit F2, council ruling): when one of my players with a game left is tagged between out and
    healthy (a Questionable, counted at part of his games), the card records both ends beside its figure: he plays
    every game, he sits every game. On 11-10 one Q tag moved the card from 82.4% to 69.3% with no word why."""
    def _q(self, a):
        f = os.path.join(self.d, "status", "status_2026-10-21_pm.json")
        dump(dict(date="2026-10-21", rows=[dict(player="Nikola Jokic", availability=a, tier="questionable")]), f)
        return WM.build("2026-10-21", dict(self.paths, status_file=f))

    def test_a_questionable_player_of_mine_gives_both_ends(self):
        rec, healthy, out = self._q(0.5), self._q(1.0), self._q(0.0)
        r = rec["status_range"]
        self.assertEqual([p["player"] for p in r["players"]], ["Nikola Jokic"])
        self.assertEqual(r["players"][0]["availability"], 0.5)
        self.assertAlmostEqual(r["plays"]["p_5plus"], healthy["p_5plus"], places=9)
        self.assertAlmostEqual(r["plays"]["exp_cats"], healthy["exp_cats"], places=9)
        self.assertAlmostEqual(r["sits"]["p_5plus"], out["p_5plus"], places=9)
        self.assertAlmostEqual(r["sits"]["exp_cats"], out["exp_cats"], places=9)
        self.assertGreater(r["plays"]["exp_cats"], r["sits"]["exp_cats"])

    def test_the_card_figure_itself_does_not_move(self):
        f = os.path.join(self.d, "status", "status_2026-10-21_pm.json")
        dump(dict(date="2026-10-21", rows=[dict(player="Nikola Jokic", availability=0.5, tier="questionable")]), f)
        rec = WM.build("2026-10-21", dict(self.paths, status_file=f))
        self.assertTrue(rec["status_range"]["sits"]["p_5plus"] <= rec["p_5plus"] <= rec["status_range"]["plays"]["p_5plus"])

    def test_no_range_without_a_part_tag_on_my_roster(self):
        self.assertIsNone(self._q(1.0)["status_range"])
        self.assertIsNone(self._q(0.0)["status_range"])                 # out is not a range: he sits
        # the fixture's own morning status file tags Jokic Q (0.5): the morning card carries the range too
        self.assertEqual(WM.build("2026-10-21", self.paths)["status_range"]["players"][0]["player"], "Nikola Jokic")

    def test_an_opponent_tag_gives_no_range(self):
        f = os.path.join(self.d, "status", "status_2026-10-21_pm.json")
        dump(dict(date="2026-10-21", rows=[dict(player="Tyrese Maxey", availability=0.5, tier="questionable")]), f)
        self.assertIsNone(WM.build("2026-10-21", dict(self.paths, status_file=f))["status_range"])


class PairChecks(Record):
    """Owner 2026-11-10 (decision card, P3): the week card scores the brief's own pairs (the add counted from
    tomorrow, as its pickup scan counts every add), so the card can show this week beside the season."""
    def test_a_named_pair_is_scored_and_the_card_is_otherwise_unchanged(self):
        plain = WM.build("2026-10-21", self.paths)
        rec = WM.build("2026-10-21", dict(self.paths, pairs=[dict(add="Austin Reaves", drop="Derrick White")]))
        self.assertIsNone(plain["pair_checks"])
        c = rec["pair_checks"][0]
        self.assertEqual((c["add"], c["drop"]), ("Austin Reaves", "Derrick White"))
        self.assertAlmostEqual(c["d_p_5plus"], c["p_5plus"] - rec["p_5plus"], places=9)
        self.assertGreater(c["d_exp"], 0)        # White has no game left this week; Reaves (LAL) plays 10-23
        self.assertEqual(c["games"], 1)
        self.assertEqual(rec["p_5plus"], plain["p_5plus"]); self.assertEqual(rec["cats"], plain["cats"])

    def test_on_a_weeks_last_day_a_pair_is_priced_the_day_it_is_made(self):
        """Owner 2026-12-28 (council 4-1, "price a pickup from the day it is made"): every swap was priced from
        tomorrow, so on a week's last day each pair read 0.00 (11-22, 11-29, 12-13 and 12-27), whatever it was worth."""
        with open(self.paths["games"], "a") as f:
            f.write("2026-10-25,1,LAL,DEN,\n")
        rec = WM.build("2026-10-25", dict(self.paths, pairs=[dict(add="Austin Reaves", drop="Derrick White")]))
        c = rec["pair_checks"][0]
        self.assertEqual((c["timing"], c["games"]), ("same day", 1))
        self.assertNotAlmostEqual(c["d_exp"], 0.0, places=4)
        row = next(r for r in rec["pickups"]["this_week"]["rows"] if r["add"] == "Austin Reaves")
        self.assertAlmostEqual(c["d_exp"], row["d_exp"], places=9)          # the scan's own price for the same swap

    def test_a_pair_is_priced_by_the_scan_the_same_day_or_from_its_waiver_day(self):
        me_now, opp_now, roster, lines, sched, fas = ThisWeek._fixture(None)
        opp_rem = dict(totals=box(), var={k: 0.0 for k in ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO", "fg_mk", "ft_mk")})
        base = WM.win_week_chance(list(WM.cat_chances(me_now, WM.remaining(roster, sched, {}, lines), opp_now, opp_rem).values()))
        check = lambda fa: WM.pair_checks([dict(add="Rim", drop="Done")], roster, [fa], sched, "t0", {}, lines, me_now, opp_now, opp_rem, base)[0]
        scan = lambda fa: WM.scan_this_week(me_now, opp_now, opp_rem, roster, ["Done"], [fa], sched, "t0", {}, lines)[0]
        free = check(dict(fas[0]))                                   # Rim (LAL) plays t0, t1 and t2
        self.assertEqual((free["timing"], free["games"]), ("same day", 3))
        self.assertAlmostEqual(free["d_exp"], scan(dict(fas[0]))["d_exp"], places=12)
        self.assertAlmostEqual(free["d_p_5plus"], free["p_5plus"] - base, places=12)
        self.assertNotAlmostEqual(free["d_p_5plus"], 0.0, places=6)
        held = check(dict(fas[0], waiver_date="t2"))                  # on waivers until t2: never priced before it
        self.assertEqual((held["timing"], held["games"]), ("after waivers", 1))
        self.assertAlmostEqual(held["d_exp"], scan(dict(fas[0], waiver_date="t2"))["d_exp"], places=12)

    def test_a_pair_the_card_cannot_score_says_why(self):
        rec = WM.build("2026-10-21", dict(self.paths, pairs=[dict(add="No Such Player", drop="Derrick White"),
                                                             dict(add="Austin Reaves", drop="Not Mine")]))
        self.assertEqual([c.get("skipped") for c in rec["pair_checks"]],
                         ["add not in today's free-agent pool", "drop not on my active roster"])
        self.assertTrue(all(c.get("d_exp") is None for c in rec["pair_checks"]))



class AddsThisWeek(unittest.TestCase):
    """Owner 2026-11-10 (pick "P5 + P7"): the adds used against the league's weekly limit (Yahoo maxWeeklyAdds, pinned
    with the pull), counted from the league's transaction record and the day's own move records."""
    KEY = "478.l.36464.t.11"
    TX = [dict(type="add", date="2026-11-10", team_ids=[KEY], players_added=[dict(name="Alex Caruso")], players_dropped=[]),
          dict(type="add", date="2026-11-08", team_ids=[KEY], players_added=[dict(name="Cameron Johnson")], players_dropped=[]),
          dict(type="add", date="2026-11-10", team_ids=["478.l.36464.t.8"], players_added=[dict(name="Klay Thompson")], players_dropped=[]),
          dict(type="drop", date="2026-11-10", team_ids=[KEY], players_added=[], players_dropped=[dict(name="X")])]

    def test_only_my_adds_inside_the_week_count(self):
        r = WM.adds_this_week("2026-11-09", "2026-11-11", self.KEY, self.TX, [], 4)
        self.assertEqual((r["used"], r["limit"], r["left"]), (1, 4, 3)); self.assertEqual(r["players"], ["Alex Caruso"])

    def test_todays_move_record_adds_what_the_transaction_record_lacks_once(self):
        moves = [dict(date="2026-11-11", moves=[dict(seat=10, added=["John Collins"], dropped=["Cameron Johnson"]),
                                                dict(seat=3, added=["Someone Else"], dropped=[])]),
                 dict(date="2026-11-10", moves=[dict(seat=10, added=["Alex Caruso"], dropped=[])]),       # already counted
                 dict(date="2026-11-08", moves=[dict(seat=10, added=["Old Add"], dropped=[])])]            # before the week
        r = WM.adds_this_week("2026-11-09", "2026-11-11", self.KEY, self.TX, moves, 4)
        self.assertEqual(r["used"], 2); self.assertEqual(r["players"], ["Alex Caruso", "John Collins"]); self.assertEqual(r["left"], 2)

    def test_names_match_across_accents(self):
        tx = [dict(type="add", date="2026-11-10", team_ids=[self.KEY], players_added=[dict(name="Karlo Matković")], players_dropped=[])]
        moves = [dict(date="2026-11-10", moves=[dict(seat=10, added=["Karlo Matkovic"], dropped=[])])]
        self.assertEqual(WM.adds_this_week("2026-11-09", "2026-11-11", self.KEY, tx, moves, 4)["used"], 1)

    def test_no_limit_on_record_is_said_not_guessed(self):
        r = WM.adds_this_week("2026-11-09", "2026-11-11", self.KEY, self.TX, [], None)
        self.assertEqual(r["used"], 1); self.assertIsNone(r["limit"]); self.assertIsNone(r["left"])
        self.assertIn("limit is not on record", r["note"])

    def test_no_team_key_counts_the_move_records_only_and_says_so(self):
        moves = [dict(date="2026-11-10", moves=[dict(seat=10, added=["Alex Caruso"], dropped=[])])]
        r = WM.adds_this_week("2026-11-09", "2026-11-11", None, self.TX, moves, 4)
        self.assertEqual(r["used"], 1); self.assertIn("move records only", r["note"])


class AddsOnTheCard(Record):
    def test_the_card_carries_the_block_and_reads_the_limit_from_the_pull(self):
        rec = WM.build("2026-10-21", self.paths)
        self.assertEqual(rec["adds_this_week"]["used"], 0); self.assertIsNone(rec["adds_this_week"]["limit"])
        news = os.path.join(self.d, "news"); os.makedirs(news)
        dump(dict(date="2026-10-21", moves=[dict(team="MINE", seat=10, added=["Austin Reaves"], dropped=[])]),
             os.path.join(news, "league_moves_2026-10-21.json"))
        pull = os.path.join(self.d, "pull_2026-10-21.json")
        dump(dict(source="flaim", league_key="478.l.36464", rosters={}, daily={}, matchups={}, free_agents=None, standings=None,
                  league_info=dict(maxWeeklyAdds=4)), pull)
        rec = WM.build("2026-10-21", dict(self.paths, news_dir=news, yahoo_pull=pull))
        a = rec["adds_this_week"]
        self.assertEqual((a["used"], a["limit"], a["left"], a["players"]), (1, 4, 3, ["Austin Reaves"]))


class CupUndated(unittest.TestCase):
    """Owner 2026-12-02 ("Fix Cup-games count now"): the NBA Cup knockout window (Dec 4-11) has no dated games until
    group play ends, but every team plays two counted games in it (report/schedule/games-per-week, undated_knockout).
    The week card's remaining games count them: missing games only, the share of the window still ahead, on the last
    remaining window days."""
    WEEK = ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06",
            "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13"]

    def days(self, start):
        return [d for d in self.WEEK if d >= start]

    def test_reads_two_per_team_from_the_schedule_file(self):
        und = WM.cup_undated_games()
        self.assertEqual(len(und), 30)
        self.assertTrue(all(n == 2 for n in und.values()))

    def test_whole_window_ahead_adds_two_games_per_team(self):
        days = self.days("2026-12-02")
        games = [("2026-12-02", "ATL", "BOS"), ("2026-12-12", "ATL", "BOS")]
        sched = WM.add_cup_undated(WM._sched(games, days), games, days, {"ATL": 2, "BOS": 2, "DEN": 2})
        for t in ("ATL", "BOS", "DEN"):
            self.assertEqual(sum(1 for d in days if t in sched[d] and "2026-12-04" <= d <= "2026-12-11"), 2, t)
        self.assertEqual(sum(1 for d in days if "ATL" in sched[d]), 4)   # 2 dated + 2 undated

    def test_dated_window_games_are_not_counted_twice(self):
        days = self.days("2026-12-02")
        games = [("2026-12-05", "ATL", "BOS"), ("2026-12-09", "ATL", "BOS")]
        sched = WM.add_cup_undated(WM._sched(games, days), games, days, {"ATL": 2, "BOS": 2})
        self.assertEqual(sum(1 for d in days if "ATL" in sched[d]), 2)

    def test_half_the_window_ahead_adds_half(self):
        days = self.days("2026-12-08")                     # 4 of the 8 window days remain
        sched = WM.add_cup_undated(WM._sched([], days), [], days, {"ATL": 2})
        self.assertEqual(sum(1 for d in days if "ATL" in sched[d]), 1)

    def test_outside_the_window_changes_nothing(self):
        days = ["2026-12-14", "2026-12-15"]
        sched = WM.add_cup_undated(WM._sched([], days), [], days, {"ATL": 2})
        self.assertEqual(sched, {d: set() for d in days})

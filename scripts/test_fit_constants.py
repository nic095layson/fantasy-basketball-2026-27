#!/usr/bin/env python3
"""Red-first tests for scripts/fit_constants.py (owner 2026-10-27, build 3): the two FRAGILE hand-set constants
measured from the finished weeks — the shared weekly games shock (TEAM_WEEK_SHOCK) and the availability tiers
(weekly_availability) — proposed with their error, never applied. Expected figures are hand-derived or recovered
from synthetic data with a known truth.

    python3 scripts/test_fit_constants.py
"""
import json
import math
import os
import random
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fit_constants as FC  # noqa: E402

CATS = ("3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO")


def synthetic(n, shock, seed):
    """n team-weeks: per cat an expected mu and model var (no shock), an actual drawn as mu*(1+s)+noise, s~N(0,shock)."""
    rng = random.Random(seed); rows = []
    mu = {"3PTM": 60, "PTS": 550, "REB": 200, "AST": 125, "ST": 35, "BLK": 22, "TO": 75}
    cv = {"3PTM": 0.12, "PTS": 0.07, "REB": 0.08, "AST": 0.10, "ST": 0.18, "BLK": 0.22, "TO": 0.12}
    for _ in range(n):
        s = rng.gauss(0, shock) if shock else 0.0
        rows.append({c: dict(actual=mu[c] * (1 + s) + rng.gauss(0, cv[c] * mu[c]), mu=mu[c], var=(cv[c] * mu[c]) ** 2) for c in CATS})
    return rows


class Shock(unittest.TestCase):
    def test_a_known_shock_is_recovered_within_its_error(self):
        r = FC.shock_estimate(synthetic(1200, 0.06, 1), boots=200, seed=1)
        self.assertIsNotNone(r["shock"])
        self.assertLess(abs(r["shock"] - 0.06), 0.012)
        self.assertLess(abs(r["shock"] - 0.06), 3 * r["se"] + 0.004)
        self.assertEqual(r["n"], 1200)

    def test_no_shock_reports_none_detectable_not_a_number(self):
        r = FC.shock_estimate(synthetic(1200, 0.0, 2), boots=200, seed=2)
        self.assertIsNone(r["shock"]); self.assertIn("no shock detectable", r["note"])

    def test_a_season_sized_sample_recovers_the_live_value_roughly(self):
        # 144 team-weeks (12 teams x 12 weeks): the error is wide, but 0.06 is inside two SE of the estimate
        r = FC.shock_estimate(synthetic(144, 0.06, 3), boots=300, seed=3)
        self.assertTrue(r["shock"] is None or abs(r["shock"] - 0.06) < 2 * r["se"] + 0.01, r)

    def test_the_factor_is_the_mean_ratio_over_counting_cats(self):
        row = {c: dict(actual=110.0, mu=100.0, var=25.0) for c in CATS}
        self.assertAlmostEqual(FC.factor(row), 1.10)
        self.assertAlmostEqual(FC.model_term(row), (25.0 / 100.0 ** 2) / 7)   # mean of var/mu^2 over 7 cats, / 7


class Availability(unittest.TestCase):
    def test_pooled_shares_with_binomial_error_and_the_live_value_inside_or_outside_2se(self):
        weeks = [{"0.88": dict(assumed=0.88, played=670, team_games=809), "0.75": dict(assumed=0.75, played=55, team_games=96)},
                 {"0.88": dict(assumed=0.88, played=700, team_games=800), "0.75": dict(assumed=0.75, played=60, team_games=100)}]
        a = FC.availability_pool(weeks)
        p = (670 + 700) / (809 + 800)
        self.assertAlmostEqual(a["0.88"]["measured"], p); self.assertEqual(a["0.88"]["n"], 1609)
        self.assertAlmostEqual(a["0.88"]["se"], math.sqrt(p * (1 - p) / 1609))
        self.assertFalse(a["0.88"]["live_within_2se"])          # 0.88 is far above ~0.85 at n=1609
        q = (55 + 60) / 196
        self.assertAlmostEqual(a["0.75"]["measured"], q)
        self.assertFalse(a["0.75"]["live_within_2se"])          # 0.75 vs ~0.59 at n=196

    def test_a_tier_is_pooled_across_a_change_of_its_assumed_value(self):
        # Council 2026-11-16 (owner: "proceed with their vote"): the share played is the players', not the
        # assumption's, so a tier's weeks recorded under its old value (healthy 0.88, risk 0.75) pool with the
        # weeks under its live value (0.80, 0.65), keyed and judged by the live value, the per-value counts kept
        weeks = [{"0.88": dict(assumed=0.88, played=670, team_games=809), "0.75": dict(assumed=0.75, played=55, team_games=96),
                  "0.79": dict(assumed=0.79, played=5, team_games=6), "0.00": dict(assumed=0.0, played=1, team_games=20)},
                 {"0.80": dict(assumed=0.80, played=700, team_games=800), "0.65": dict(assumed=0.65, played=60, team_games=100)}]
        # keyed by tier name since the owner's 2026-12-15 "Set to 0.75, = healthy" (value keys before)
        a = FC.availability_pool(weeks, live=dict(healthy=0.80, risk=0.65, mild=0.79))
        self.assertEqual(sorted(a), ["0.00", "healthy", "mild", "risk"])
        p = (670 + 700) / (809 + 800)
        self.assertAlmostEqual(a["healthy"]["measured"], p); self.assertEqual(a["healthy"]["n"], 1609)
        self.assertEqual(a["healthy"]["live"], 0.80); self.assertFalse(a["healthy"]["live_within_2se"])  # 0.80 vs ~0.852: ~5.8 SE
        self.assertEqual(a["healthy"]["pooled_from"], {"0.88": 809, "0.80": 800})
        self.assertEqual(a["risk"]["pooled_from"], {"0.75": 96, "0.65": 100}); self.assertEqual(a["risk"]["live"], 0.65)
        self.assertEqual(a["mild"]["n"], 6); self.assertEqual(a["0.00"]["n"], 20)   # untouched tiers stay as they were

    def test_without_live_keys_the_pool_is_by_value_as_before(self):
        a = FC.availability_pool([{"0.88": dict(assumed=0.88, played=7, team_games=8)}, {"0.80": dict(assumed=0.8, played=3, team_games=4)}])
        self.assertEqual(sorted(a), ["0.80", "0.88"])


class TierField(unittest.TestCase):
    def test_a_named_row_pools_by_its_name_not_its_value(self):
        # D-AV-1 (owner 2026-12-15): healthy 0.75 is risk's pre-2026-11-16 value; a row that names its tier pools by the
        # name, and a row without one (weeks 1-9) keeps the value map, where 0.75 is risk
        weeks = [{"0.75": dict(assumed=0.75, played=55, team_games=96)},
                 {"0.75": dict(assumed=0.75, played=700, team_games=900, tier="healthy"),
                  "0.59": dict(assumed=0.59, played=60, team_games=100, tier="risk")}]
        a = FC.availability_pool(weeks, live=dict(healthy=0.75, risk=0.59, mild=0.79))
        self.assertEqual(a["healthy"]["n"], 900); self.assertEqual(a["healthy"]["played"], 700)
        self.assertEqual(a["risk"]["n"], 196); self.assertEqual(a["risk"]["pooled_from"], {"0.75": 96, "0.59": 100})

    def test_healthy_and_mild_at_one_value_pool_apart(self):
        # owner 2026-12-15 "Set to 0.75, = healthy": from week 10 rows are keyed by tier name, and the pool keeps them apart
        weeks = [{"0.80": dict(assumed=0.8, played=80, team_games=100), "0.79": dict(assumed=0.79, played=8, team_games=10)},
                 {"healthy": dict(assumed=0.75, played=70, team_games=100, tier="healthy"),
                  "mild": dict(assumed=0.75, played=9, team_games=10, tier="mild")}]
        a = FC.availability_pool(weeks, live=dict(healthy=0.75, risk=0.59, mild=0.75))
        self.assertEqual((a["healthy"]["n"], a["healthy"]["live"]), (200, 0.75))
        self.assertEqual((a["mild"]["n"], a["mild"]["played"], a["mild"]["live"]), (20, 17, 0.75))
        self.assertEqual(a["mild"]["pooled_from"], {"0.79": 10, "mild": 10})

    def test_the_live_tiers_are_the_engines_named_tiers(self):
        import co_gm as CG
        self.assertEqual(FC.tier_values(), {t: CG.arena.WEEKLY_TIERS[t] for t in ("healthy", "risk", "mild")})


class Gate(unittest.TestCase):
    def test_fewer_than_four_weeks_is_reported_not_proposed(self):
        self.assertEqual(FC.proposal_status(1), "too few weeks to propose (1 of 4)")
        self.assertEqual(FC.proposal_status(4), "proposal")

    def test_the_record_is_append_only(self):
        d = tempfile.mkdtemp(); p = os.path.join(d, "fit_week1.json")
        FC.write_fit(p, dict(week=1))
        with self.assertRaises(FC.FitError):
            FC.write_fit(p, dict(week=1))


class BoardComparison(unittest.TestCase):
    """Owner 2026-10-27 ("Fold into the week-4 fit"): the realized risk/healthy and mild/healthy ratios, by the frozen
    preseason tag, beside the same ratios on the deck board, the simulator and the kit board; proposals only."""
    WEEKS = [{"0.88": dict(assumed=0.88, played=670, team_games=809), "0.75": dict(assumed=0.75, played=55, team_games=96),
              "0.79": dict(assumed=0.79, played=4, team_games=5)}]
    INSTR = {"risk": dict(deck=0.78, simulator=0.8523, kit=0.95), "mild": dict(deck=0.85, simulator=0.8977, kit=None)}

    def test_the_ratio_and_its_delta_method_error(self):
        a = FC.availability_pool(self.WEEKS)
        c = FC.board_comparison(a, self.INSTR, keys=dict(healthy="0.88", risk="0.75", mild="0.79"))
        p, q = 670 / 809, 55 / 96
        r = q / p
        se = r * math.sqrt((math.sqrt(q * (1 - q) / 96) / q) ** 2 + (math.sqrt(p * (1 - p) / 809) / p) ** 2)
        self.assertAlmostEqual(c["risk"]["measured"], r); self.assertAlmostEqual(c["risk"]["se"], se)
        self.assertEqual(c["risk"]["deck"], 0.78)
        # by hand: r = 0.5729/0.8282 = 0.692, SE 0.062, 2 SE 0.124: the deck's 0.78 is 0.088 away (inside),
        # the simulator's 0.852 is 0.160 away (outside)
        self.assertTrue(c["risk"]["within_2se"]["deck"]); self.assertFalse(c["risk"]["within_2se"]["simulator"])
        self.assertIsNone(c["mild"]["within_2se"]["kit"])      # no kit number: no verdict, never a guess

    def test_a_missing_tier_is_named_not_dropped(self):
        a = FC.availability_pool([{"0.88": dict(assumed=0.88, played=670, team_games=809)}])
        c = FC.board_comparison(a, self.INSTR, keys=dict(healthy="0.88", risk="0.75", mild="0.79"))
        self.assertIsNone(c["risk"]["measured"]); self.assertIn("no risk", c["risk"]["note"])

    def test_the_instruments_are_read_from_the_engines(self):
        i = FC.board_instruments()
        self.assertEqual(i["risk"]["deck"], 0.78); self.assertEqual(i["mild"]["deck"], 0.85)
        self.assertAlmostEqual(i["risk"]["simulator"], round(0.78 / 0.89, 4))   # live tiers, D-AV-2 2027-01-04 (0.59 / 0.75 before)
        self.assertIn("kit", i["risk"])

    def test_the_weekly_record_carries_the_comparison(self):
        d = tempfile.mkdtemp(); acc = os.path.join(d, "accuracy.json")
        json.dump({"weeks": {"1": {"availability": self.WEEKS[0]}}}, open(acc, "w"))
        r = FC.run(1, weeks_dir=d, snapshots=d, accuracy=acc, out_dir=os.path.join(d, "fits"), boots=10)
        self.assertIn("risk", r["board_comparison"])
        self.assertIn("board comparison", open(os.path.join(d, "fits.md")).read())



class ActiveGroup(unittest.TestCase):
    """D-AV-2 (owner 2026-12-28): the tiers are judged on the players the simulator plays, those on active fantasy slots.
    D-AV-1's fit divided by the whole frozen pool (IL players and free agents too): 0.777 healthy where the active slots
    read 0.894. The pool's share stays: the draft boards are compared with it."""
    POOL = {"healthy": dict(tier="healthy", assumed=0.75, played=700, team_games=1000), "risk": dict(tier="risk", assumed=0.59, played=60, team_games=100)}
    ACTIVE = {"healthy": dict(tier="healthy", assumed=0.75, played=425, team_games=500), "risk": dict(tier="risk", assumed=0.59, played=39, team_games=50)}

    def fit(self, history):
        d = tempfile.mkdtemp(); acc = os.path.join(d, "accuracy.json"); wk = {"availability": self.POOL}
        if history:
            wk["availability_active"] = {"9": self.ACTIVE, "10": self.ACTIVE}
        json.dump({"weeks": {"10": wk}}, open(acc, "w"))
        return FC.run(10, weeks_dir=d, snapshots=d, accuracy=acc, out_dir=os.path.join(d, "fits"), boots=10), open(os.path.join(d, "fits.md")).read()

    def test_the_tiers_are_judged_on_active_slots_and_the_pool_stays_beside_them(self):
        r, md = self.fit(True)
        self.assertEqual((r["weekly_availability"]["healthy"]["played"], r["weekly_availability"]["healthy"]["n"]), (850, 1000))
        self.assertAlmostEqual(r["weekly_availability"]["risk"]["measured"], 0.78)
        self.assertEqual(r["weekly_availability_pool"]["healthy"]["n"], 1000); self.assertAlmostEqual(r["weekly_availability_pool"]["healthy"]["measured"], 0.70)
        self.assertIn("| 10 | active slots | healthy", md); self.assertIn("active slots", FC.summary(r))

    def test_rows_keyed_by_name_are_judged_by_the_live_value_not_the_first_weeks(self):
        # the real history starts at week 1's 0.88: pooled by name, the first week's value was read as the live one
        weeks = [{"healthy": dict(tier="healthy", assumed=0.88, played=85, team_games=100)}, {"healthy": dict(tier="healthy", assumed=0.85, played=85, team_games=100)}]
        a = FC.availability_pool(weeks, live=dict(healthy=0.85))["healthy"]
        self.assertEqual((a["live"], a["n"], a["live_within_2se"]), (0.85, 200, True))

    def test_the_boards_ratio_is_the_pools_and_the_simulators_is_the_active_slots(self):
        r, _ = self.fit(True)
        c = r["board_comparison"]["risk"]
        self.assertAlmostEqual(c["measured"], 0.60 / 0.70); self.assertAlmostEqual(c["measured_active"], 0.78 / 0.85)
        # these rows' active ratio is 0.918, the pool's 0.857; the simulator's 0.78 / 0.89 = 0.876 is within 2 SE of the active one
        self.assertTrue(c["within_2se"]["simulator"])

    def test_a_record_without_the_active_rows_says_whole_pool(self):
        r, md = self.fit(False)
        self.assertEqual(r["weekly_availability"]["healthy"]["n"], 1000); self.assertIn("| 10 | whole pool | healthy", md)
        self.assertIn("whole pool", FC.summary(r)); self.assertTrue(any("active slots" in n for n in r["notes"]), r["notes"])


class Recounted(unittest.TestCase):
    """D-SP-1 (owner 2026-12-29): the whole-pool rows of weeks 1-10 count about nine players a week as absent, their names being
    spelled another way in the box scores. Once a later row carries those weeks recounted, the boards are compared with that count,
    never with a mix of the two."""
    def test_the_boards_are_compared_with_the_recounted_weeks(self):
        av = lambda s, p, g, t: dict(tier=t, assumed=s, played=p, team_games=g)
        old, again, new = {"0.80": dict(assumed=0.80, played=70, team_games=100), "0.65": dict(assumed=0.65, played=40, team_games=100)}, \
            {"healthy": av(0.80, 80, 100, "healthy"), "risk": av(0.65, 50, 100, "risk")}, {"healthy": av(0.89, 82, 100, "healthy"), "risk": av(0.78, 54, 100, "risk")}
        d = tempfile.mkdtemp(); acc = os.path.join(d, "accuracy.json")
        json.dump({"weeks": {"10": {"availability": old}, "11": {"availability": new, "recounted": {"10": {"availability": again}}}}}, open(acc, "w"))
        fit = lambda w: FC.run(w, weeks_dir=d, snapshots=d, accuracy=acc, out_dir=os.path.join(d, "fits"), boots=10)["weekly_availability_pool"]
        r = fit(11)
        self.assertEqual((r["healthy"]["played"], r["healthy"]["n"], r["risk"]["played"], r["risk"]["n"]), (80 + 82, 200, 50 + 54, 200))
        self.assertEqual(fit(10)["healthy"]["played"], 70)      # a week-10 fit reads week 10's own record, as it did that Monday


class LongWeeks(unittest.TestCase):
    """Owner picks 2026-12-15 ("Fix the fit code", then "Games ratio, long weeks"; D-W7-1): a Yahoo matchup longer
    than 7 days is scored against an expectation scaled by its real game count, the week's NBA team-games over the
    mean of the fit's own 7-day weeks. Week 7 (11-30 to 12-13, the Cup window) had 148 team-games against 98-108 in
    weeks 2-6: unscaled, every team read about 1.66x its one-week expectation and the fit jumped from 0.123 to 0.232."""
    DAYS = {1: 6, 2: 7, 3: 7, 7: 14}
    GAMES = {1: 86, 2: 100, 3: 102, 7: 148}

    def test_only_a_week_longer_than_7_days_is_scaled_by_its_games_over_the_7_day_mean(self):
        s = FC.long_week_scales([1, 2, 3, 7], self.DAYS, self.GAMES)
        self.assertEqual(set(s), {7})                        # week 1 (6 days) and the 7-day weeks are untouched
        self.assertEqual(s[7]["days"], 14); self.assertEqual(s[7]["team_games"], 148)
        self.assertAlmostEqual(s[7]["standard"], 101.0)
        self.assertAlmostEqual(s[7]["scale"], 148 / 101.0)

    def test_a_long_week_that_cannot_be_measured_is_left_out_not_fitted_unscaled(self):
        s = FC.long_week_scales([7], {7: 14}, {7: 148})      # no 7-day week to compare with
        self.assertIsNone(s[7]["scale"]); self.assertIn("no 7-day week", s[7]["note"])
        s = FC.long_week_scales([2, 7], {2: 7, 7: 14}, {2: 100})   # no box-score games for the long week
        self.assertIsNone(s[7]["scale"]); self.assertIn("no box-score games", s[7]["note"])

    def test_scaling_puts_a_long_week_on_the_normal_weeks_level(self):
        rows = synthetic(12, 0.0, 3)
        long_rows = [{c: dict(actual=r[c]["actual"] * 1.46, mu=r[c]["mu"], var=r[c]["var"]) for c in CATS} for r in rows]
        scaled = FC.scale_rows(long_rows, 1.46)
        for a, b in zip(rows, scaled):
            self.assertAlmostEqual(FC.factor(a), FC.factor(b))
            self.assertAlmostEqual(FC.model_term(b), FC.model_term(a) / 1.46)   # var x L, mu^2 x L^2

    def test_a_scaled_long_week_does_not_inflate_the_shock(self):
        normal = synthetic(60, 0.10, 11)
        raw_long = [{c: dict(actual=r[c]["actual"] * 1.5, mu=r[c]["mu"], var=r[c]["var"]) for c in CATS} for r in synthetic(12, 0.10, 12)]
        bad = FC.shock_estimate(normal + raw_long, boots=50, seed=1)["shock"]
        good = FC.shock_estimate(normal + FC.scale_rows(raw_long, 1.5), boots=50, seed=1)["shock"]
        self.assertGreater(bad, 0.2)
        self.assertLess(abs(good - 0.10), 0.04)

    def test_the_week_lengths_come_from_the_kit_calendar(self):
        self.assertEqual(FC.week_days(1), 6); self.assertEqual(FC.week_days(2), 7)
        self.assertEqual(FC.week_days(7), 14); self.assertEqual(FC.week_days(17), 14)

    def test_the_record_carries_its_long_weeks(self):
        d = tempfile.mkdtemp(); acc = os.path.join(d, "accuracy.json")
        json.dump({"weeks": {}}, open(acc, "w"))
        r = FC.run(1, weeks_dir=d, snapshots=d, accuracy=acc, out_dir=os.path.join(d, "fits"), boots=10, actuals_dir=d)
        self.assertEqual(r["long_weeks"], {})
        self.assertIn("long_weeks", r["method"])


class CardShock(unittest.TestCase):
    """Council 2026-11-16 (owner: "Have council deliberate the two open decisions and proceed"), 5-0: the card's
    per-category edge is the simulator's marginal, so a counting category carries the shared games shock's variance
    (shock^2 * mu^2 per team); the percentages carry none."""
    def test_the_counting_edge_widens_by_the_shock_and_the_percentage_edge_does_not(self):
        import co_gm as CG
        m = ({"PTS": 600.0, "FG%": 0.48}, {"PTS": 3000.0, "FG%": 0.0004})
        o = ({"PTS": 560.0, "FG%": 0.46}, {"PTS": 2800.0, "FG%": 0.0004})
        s = CG.arena.TEAM_WEEK_SHOCK
        d = 40.0 / math.sqrt(3000.0 + 2800.0 + s ** 2 * (600.0 ** 2 + 560.0 ** 2))
        self.assertAlmostEqual(CG._pcat(m, o, "PTS", s), 0.5 * (1 + math.erf(d / math.sqrt(2))))
        d2 = 0.02 / math.sqrt(0.0008)
        self.assertAlmostEqual(CG._pcat(m, o, "FG%", s), 0.5 * (1 + math.erf(d2 / math.sqrt(2))))
        # the season card (pwins) carries it; the week card's in-week call (no shock argument) does not
        full = lambda t, k: ({c: t[0].get(c, k) for c in CG.CATS}, {c: t[1].get(c, 1.0) for c in CG.CATS})
        fm, fo = full(m, 10.0), full(o, 9.0)
        self.assertAlmostEqual(CG.pwins(fm, [fo]), sum(CG._pcat(fm, fo, c, s) for c in CG.CATS))
        d0 = 40.0 / math.sqrt(3000.0 + 2800.0)
        self.assertAlmostEqual(CG._pcat(m, o, "PTS"), 0.5 * (1 + math.erf(d0 / math.sqrt(2))))


class LevelAndInWeek(unittest.TestCase):
    """Council 2026-11-16, 4-1: the Monday fit records the model's level (actual / model per counting category) and
    each team's in-week roster factor (Yahoo total / the Sunday roster's box-score total), with the between-team F."""
    def test_level_is_the_mean_ratio_per_category_and_overall(self):
        rows = [{c: dict(actual=110.0, mu=100.0, var=1.0) for c in FC.COUNTING},
                {c: dict(actual=90.0, mu=100.0, var=1.0) for c in FC.COUNTING}]
        rows[0]["PTS"] = dict(actual=130.0, mu=100.0, var=1.0)
        lv = FC.level(rows)
        self.assertAlmostEqual(lv["by_cat"]["PTS"], 1.1); self.assertAlmostEqual(lv["by_cat"]["REB"], 1.0)
        self.assertAlmostEqual(lv["overall"], (1.1 + 6 * 1.0) / 7); self.assertEqual(lv["n"], 2)

    def test_the_in_week_factor_joins_names_across_suffix_and_punctuation(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "weeks")); os.makedirs(os.path.join(d, "snap")); os.makedirs(os.path.join(d, "actuals"))
        line = {"FG%": 0.5, "FT%": 0.8, "3PTM": 2, "PTS": 30, "REB": 10, "AST": 6, "ST": 2, "BLK": 1, "TO": 3}
        json.dump({"week": 4, "teams": {"A": {"seat": 1, "line": line}}}, open(os.path.join(d, "weeks", "week_4.json"), "w"))
        json.dump({"teams": [{"seat": 1, "players": [{"player": "Jaime Jaquez Jr.", "slot": "F"}, {"player": "Hurt Guy", "slot": "IL"}]}]},
                  open(os.path.join(d, "snap", "state_week4.json"), "w"))
        box = lambda name, pts: dict(name=name, pool_name=None, game="g", dnp=False, min=30, pts=pts, reb=5, ast=3, stl=1, blk=0, tpm=1, tov=2)
        day = lambda date, rows, kind=2: json.dump({"date": date, "games": [dict(espn_id="g", season_type=kind)], "players": rows},
                                                   open(os.path.join(d, "actuals", date + ".json"), "w"))
        day("2026-11-10", [box("Jaime Jaquez Jr", 12), box("Hurt Guy", 40)])
        day("2026-11-12", [box("Jaime Jaquez Jr", 13)])
        day("2026-11-13", [box("Jaime Jaquez Jr", 50)], kind="cup_final")       # Yahoo's total leaves it out, so the roster's does too
        f = FC.in_week_factors(4, os.path.join(d, "weeks"), os.path.join(d, "snap"), os.path.join(d, "actuals"))
        # PTS 30 / 25 = 1.2 (the IL player's 40 never counts); the other six counting categories each Yahoo / Sunday roster
        roster = dict(PTS=25, REB=10, AST=6, ST=2, BLK=0, **{"3PTM": 2}, TO=4)
        want = sum(line[c] / roster[c] for c in FC.COUNTING if roster[c]) / sum(1 for c in FC.COUNTING if roster[c])
        self.assertAlmostEqual(f["1"], want)

    def test_the_cup_final_is_not_one_of_the_weeks_team_games(self):
        # the 2026-12-11 Cup final counts in no season stat: week 7 has 146 team-games, not 148 (owner 2026-12-29)
        d = tempfile.mkdtemp()
        for day, kinds in (("2026-12-10", (2, 2, 2)), ("2026-12-11", ("cup_final",))):
            json.dump(dict(date=day, players=[], games=[dict(espn_id=str(i), season_type=k) for i, k in enumerate(kinds)]),
                      open(os.path.join(d, day + ".json"), "w"))
        self.assertEqual(FC.team_games(7, d), 6)

    def test_the_shock_is_also_read_relative_to_the_level(self):
        # the Council of 2026-11-16 set the shock from its level-relative value (raw shock / mean actual-over-model)
        self.assertAlmostEqual(FC.level_relative(dict(shock=0.1177), dict(overall=1.103)), 0.1177 / 1.103)
        self.assertIsNone(FC.level_relative(dict(shock=None), dict(overall=1.1)))

    def test_between_team_f_is_the_one_way_anova(self):
        same = {"1": [1.0, 1.1], "2": [1.0, 1.1]}
        self.assertAlmostEqual(FC.between_team_f(same)["F"], 0.0)
        apart = {"1": [1.0, 1.0, 1.0], "2": [1.2, 1.2, 1.21]}
        r = FC.between_team_f(apart)
        self.assertGreater(r["F"], 100); self.assertEqual((r["df_between"], r["df_within"]), (1, 4))

if __name__ == "__main__":
    unittest.main(verbosity=2)


class SharedRosterBuild(unittest.TestCase):
    """Owner 2026-11-10 (audit F1, council ruling): the fit's model roster is the simulator's roster. A rostered
    player the intake carried as unpooled counts when the week's lines carry his row (an auto season line); the
    week's actual totals already hold his box lines, so leaving him out of the model biased actual/mu upward."""
    def setUp(self):
        import shutil
        import co_gm as CG
        self.CG = CG
        self.d = tempfile.mkdtemp(); self.weeks = os.path.join(self.d, "weeks"); self.snaps = os.path.join(self.d, "snaps")
        os.makedirs(self.weeks); os.makedirs(self.snaps)
        shutil.copyfile(os.path.join(CG.DECK, "arena", "results", f"players_{CG.LINES_TAG}.csv"), os.path.join(self.snaps, "lines_week1.csv"))
        line = {"FG%": 0.48, "FT%": 0.78, "3PTM": 30, "PTS": 300, "REB": 110, "AST": 70, "ST": 20, "BLK": 12, "TO": 35}
        json.dump(dict(week=1, teams={"T": dict(seat=10, line=line)}), open(os.path.join(self.weeks, "week_1.json"), "w"))
        self._old = CG.hoops.DATA_PATH

    def tearDown(self):
        self.CG.hoops.DATA_PATH = self._old

    def _mu(self, unpooled):
        team = dict(seat=10, players=[dict(player="Nikola Jokic", slot="C"), dict(player="Derrick White", slot="PG")], unpooled=unpooled)
        json.dump(dict(teams=[team]), open(os.path.join(self.snaps, "state_week1.json"), "w"))
        rows, note = FC.team_week_rows(1, self.weeks, self.snaps)
        self.assertEqual(len(rows), 1, note)
        return rows[0]["PTS"]["mu"]

    def test_an_unpooled_player_with_a_line_counts_in_the_model(self):
        base = self._mu([])
        self.assertGreater(self._mu([dict(player="Kevin Durant", slot="BN")]), base + 10)   # about 3 games of his points

    def test_il_and_no_line_stay_out(self):
        base = self._mu([])
        self.assertAlmostEqual(self._mu([dict(player="Kevin Durant", slot="IL")]), base, places=9)
        self.assertAlmostEqual(self._mu([dict(player="No Such Player", slot="BN")]), base, places=9)

    def test_the_record_names_its_roster_build(self):
        import inspect
        self.assertIn("rosters=", inspect.getsource(FC.run))
        self.assertIn("team_roster", inspect.getsource(FC.run))

#!/usr/bin/env python3
"""Red-first tests for scripts/redteam/check_constants.py (post-mortem 2026-10-19, D-PM-1/D-PM-4).

The checker must refuse what a glance accepts: a registry value that no longer matches the
live engine (drift), a live constant nobody registered, and a hand-set constant that carries
neither a sensitivity band nor an open decision id.

    python3 scripts/test_constants_registry.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "redteam"))
import check_constants as C  # noqa: E402


def reg(*entries):
    return {"constants": list(entries)}


GOOD = {"module": "arena", "name": "TEAM_WEEK_SHOCK", "value": 0.06, "role": "shock",
        "status": "declared_band", "record": "rt_sensitivity.json shock 0/0.12", "decision": "D-PM-1",
        "band": [{"label": "no shock", "TEAM_WEEK_SHOCK": 0.0}, {"label": "doubled", "TEAM_WEEK_SHOCK": 0.12}]}
LIVE = {("arena", "TEAM_WEEK_SHOCK"): 0.06}


class DeclaredBand(unittest.TestCase):
    """Runner finding 1 (2026-11-02): two declared_band entries without a band passed this checker and crashed the
    Monday sweep. The checker now asks for the band, and the live registry must load through the sweep's own reader."""

    def test_declared_band_without_band_fails_the_checker(self):
        reg = {"constants": [dict(module="m", name="X", value=1, role="r", status="declared_band", record="rec")]}
        ok, problems = C.check(reg, {("m", "X"): 1})
        self.assertFalse(ok); self.assertTrue(any("needs a band" in p for p in problems), problems)
        reg["constants"][0]["band"] = [{"label": "doubled", "X": 2}]
        ok, problems = C.check(reg, {("m", "X"): 1})
        self.assertTrue(ok, problems)

    def test_the_live_registry_loads_through_the_sweeps_reader(self):
        import sweep as S
        reg = C.load_registry()
        variants = S.variants_from_registry(reg)
        self.assertTrue(variants)
        bands = {e["name"] for e in reg["constants"] if e["status"] == "declared_band"}
        self.assertEqual(bands, {v["constant"].split(".")[1] for v in variants})


class Drift(unittest.TestCase):
    def test_matching_registry_passes(self):
        ok, problems = C.check(reg(GOOD), LIVE)
        self.assertTrue(ok, problems)

    def test_stale_value_fails(self):
        stale = dict(GOOD, value=0.05)
        ok, problems = C.check(reg(stale), LIVE)
        self.assertFalse(ok)
        self.assertTrue(any("TEAM_WEEK_SHOCK" in p and "live" in p for p in problems), problems)

    def test_unregistered_live_constant_fails(self):
        live = dict(LIVE)
        live[("arena", "NEW_KNOB")] = 1.0
        ok, problems = C.check(reg(GOOD), live)
        self.assertFalse(ok)
        self.assertTrue(any("NEW_KNOB" in p and "not registered" in p for p in problems), problems)

    def test_registered_but_missing_live_fails(self):
        gone = dict(GOOD, name="RETIRED_KNOB")
        ok, problems = C.check(reg(GOOD, gone), LIVE)
        self.assertFalse(ok)
        self.assertTrue(any("RETIRED_KNOB" in p for p in problems), problems)

    def test_dict_values_compare_by_content(self):
        cv = {"module": "arena", "name": "CV", "value": {"PTS": 0.30, "REB": 0.35}, "role": "cv",
              "status": "declared_band", "record": "r", "decision": "d", "band": [{"label": "x", "CV": {"PTS": 0.3}}]}
        live = {("arena", "CV"): {"REB": 0.35, "PTS": 0.30}}
        self.assertTrue(C.check(reg(cv), live)[0])
        self.assertFalse(C.check(reg(cv), {("arena", "CV"): {"REB": 0.35, "PTS": 0.31}})[0])


class Status(unittest.TestCase):
    def test_uncalibrated_without_decision_fails(self):
        bare = dict(GOOD, status="uncalibrated")
        bare.pop("decision")
        ok, problems = C.check(reg(bare), LIVE)
        self.assertFalse(ok)
        self.assertTrue(any("decision" in p for p in problems), problems)

    def test_declared_band_without_record_fails(self):
        bare = dict(GOOD, record="")
        ok, problems = C.check(reg(bare), LIVE)
        self.assertFalse(ok)

    def test_unknown_status_fails(self):
        ok, problems = C.check(reg(dict(GOOD, status="fine")), LIVE)
        self.assertFalse(ok)
        self.assertTrue(any("status" in p for p in problems), problems)

    def test_measured_needs_a_record_path(self):
        ok, problems = C.check(reg(dict(GOOD, status="measured", record="")), LIVE)
        self.assertFalse(ok)


class LiveEngine(unittest.TestCase):
    """The shipped registry against the live deck (skipped when the deck is not beside the kit)."""
    def test_shipped_registry_matches_deck(self):
        if not os.path.isdir(C.DECK):
            self.skipTest("deck not present")
        live = C.read_live(C.DECK)
        ok, problems = C.check(C.load_registry(), live)
        self.assertTrue(ok, problems)
        self.assertIn(("arena", "GAMES_PER_WEEK"), live)
        self.assertIn(("hoops", "availability"), live)


class KitModules(unittest.TestCase):
    """In-season tool 2026-10-19: the registry also covers the kit's own judgment constants (season_lines)."""
    def test_live_includes_the_season_line_priors(self):
        if not os.path.isdir(C.DECK):
            self.skipTest("deck not present")
        live = C.read_live(C.DECK)
        self.assertIn(("season_lines", "PRIOR_GAMES"), live)
        self.assertIn(("season_lines", "SEASON_GAMES"), live)
        self.assertIn(("season_lines", "STABILITY"), live)


class StatusTiers(unittest.TestCase):
    """D-WS-1 (owner 2026-10-28, "proceed"): the waiver gate's status tiers and the short-Out line are judgment
    constants, so the checker covers co_gm and status_feed and each is registered with its status and decision."""
    def setUp(self):
        if not os.path.isdir(C.DECK):
            self.skipTest("deck not present")
        self.live = C.read_live(C.DECK)
        self.reg = {(e["module"], e["name"]): e for e in C.load_registry()["constants"]}

    def test_live_covers_the_status_tiers_and_the_waiver_knobs(self):
        for key in (("co_gm", "ESPN_TIERS"), ("co_gm", "SHORT_OUT_DAYS"), ("co_gm", "WAIVER_CANDIDATES"),
                    ("status_feed", "TIERS")):
            self.assertIn(key, self.live)

    def test_paths_and_identifiers_are_not_judgment_constants(self):
        for key in (("co_gm", "KIT"), ("co_gm", "OWNER_SEAT"), ("status_feed", "ESPN_INJURIES"), ("status_feed", "OUTDIR")):
            self.assertNotIn(key, self.live)

    def test_the_tiers_are_registered_uncalibrated_with_their_decisions(self):
        for key, dec in ((("co_gm", "ESPN_TIERS"), "D-WS-1"), (("status_feed", "TIERS"), "D-WS-1"),
                         (("co_gm", "SHORT_OUT_DAYS"), "D-WS-2")):
            self.assertEqual(self.reg[key]["status"], "uncalibrated")
            self.assertIn(dec, self.reg[key]["decision"])


class FactCheckWindows(unittest.TestCase):
    """D-FC-1 (owner 2026-12-29, "1": fix plus warning): the daily fact check's three windows are hand-set, so each is
    registered with its decision; its paths and the number of names the status line prints are not judgment constants."""
    def test_the_three_windows_are_covered_and_registered(self):
        if not os.path.isdir(C.DECK):
            self.skipTest("deck not present")
        live = {n for m, n in C.read_live(C.DECK) if m == "fact_check"}
        self.assertEqual(live, {"PLAYED_DAYS", "IDLE_DAYS", "IDLE_CLUB_GAMES"})
        reg = {e["name"]: e for e in C.load_registry()["constants"] if e["module"] == "fact_check"}
        self.assertEqual({n: (e["value"], e["status"], e["decision"][:6]) for n, e in reg.items()},
                         {"PLAYED_DAYS": (7, "uncalibrated", "D-FC-1"), "IDLE_DAYS": (30, "uncalibrated", "D-FC-1"),
                          "IDLE_CLUB_GAMES": (10, "uncalibrated", "D-FC-1")})


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""Red-first tests for weekly_preview.py's league-wide record (owner 2026-10-27, the weekly accuracy card): every
matchup's pre-week forecast, recorded before the week starts, append-only; a repeat is reported, not an error, so
the Sunday morning step can run every week whether or not a session already recorded the owner's matchup.

    python3 scripts/test_weekly_preview.py
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import weekly_preview as WP  # noqa: E402

PAIRS = [dict(a=1, b=2, p_win=0.6, exp_cats=5.0), dict(a=3, b=4, p_win=0.4, exp_cats=4.0)]


class LeagueRecord(unittest.TestCase):
    def setUp(self):
        self.p = os.path.join(tempfile.mkdtemp(), "calibration_league.json")

    def test_recorded_before_the_week(self):
        self.assertTrue(WP.record_league(self.p, 3, PAIRS, "2026-11-01T12:00:00Z", "2026-11-02"))
        w = json.load(open(self.p))["weeks"]["3"]
        self.assertEqual(w["pairs"], PAIRS); self.assertEqual(w["recorded_at"], "2026-11-01T12:00:00Z")

    def test_too_late_is_an_error(self):
        with self.assertRaises(WP.LedgerError):
            WP.record_league(self.p, 3, PAIRS, "2026-11-02T12:00:00Z", "2026-11-02")

    def test_a_repeat_is_reported_and_nothing_is_rewritten(self):
        WP.record_league(self.p, 3, PAIRS, "2026-11-01T12:00:00Z", "2026-11-02")
        self.assertFalse(WP.record_league(self.p, 3, [dict(PAIRS[0], p_win=0.99)], "2026-11-01T13:00:00Z", "2026-11-02"))
        self.assertEqual(json.load(open(self.p))["weeks"]["3"]["pairs"][0]["p_win"], 0.6)

    def test_the_owner_record_reports_a_repeat_when_asked(self):
        p = os.path.join(tempfile.mkdtemp(), "calibration.json")
        pred = dict(week=3, p_win=0.5)
        WP.record(p, pred, "2026-11-01T12:00:00Z", "2026-11-02")
        self.assertIsNone(WP.record(p, pred, "2026-11-01T13:00:00Z", "2026-11-02", if_absent=True))


class RealGamesLedger(unittest.TestCase):
    """Owner 2026-10-27 (build 5, first slice): the league forecast on each NBA team's real games is recorded in its
    own append-only ledger beside the flat one, by the same rules."""
    def test_the_real_games_ledger_is_a_separate_file_with_the_same_rules(self):
        d = tempfile.mkdtemp(); flat = os.path.join(d, "calibration_league.json"); real = os.path.join(d, "calibration_league_real.json")
        self.assertTrue(WP.record_league(flat, 3, PAIRS, "2026-11-01T12:00:00Z", "2026-11-02"))
        self.assertTrue(WP.record_league(real, 3, [dict(PAIRS[0], p_win=0.65)], "2026-11-01T12:00:00Z", "2026-11-02", method="real games"))
        self.assertEqual(json.load(open(real))["weeks"]["3"]["pairs"][0]["p_win"], 0.65)
        self.assertEqual(json.load(open(real))["weeks"]["3"]["method"], "real games")
        self.assertEqual(json.load(open(flat))["weeks"]["3"]["pairs"][0]["p_win"], 0.6)
        self.assertTrue(WP.LEAGUE_REAL.endswith("calibration_league_real.json"))

    def test_preview_league_takes_a_real_games_switch(self):
        import inspect
        self.assertIn("real_games", inspect.signature(WP.preview_league).parameters)

class ForecastSwitch(unittest.TestCase):
    """Owner 2026-12-10 ("Switch now", validation report D-RG-1): the real-games forecast had a lower league Brier in
    graded weeks 3-6 (.191/.163/.144/.281 against .222/.217/.162/.297), so the owner's weekly forecast runs on each
    NBA team's real games; the flat 3.5 forecast is still made beside it as a shadow, and each row names its method."""
    def test_the_owner_preview_runs_on_real_games_and_keeps_a_flat_shadow(self):
        p = WP.preview(3, n=20)
        self.assertEqual(p["method"], "real games, injury tags, measured returns")   # owner 2026-12-22; returns 2026-12-28
        self.assertEqual(p["shadow"]["method"], "flat 3.5")
        self.assertTrue(0.0 <= p["shadow"]["p_win"] <= 1.0)
        self.assertEqual(WP.FORECAST, "real_games")

    def test_asked_for_flat_it_is_flat_with_no_shadow(self):
        p = WP.preview(3, n=20, real_games=False)
        self.assertEqual(p["method"], "flat 3.5"); self.assertNotIn("shadow", p)

    def test_the_two_methods_differ_where_the_schedule_does(self):
        # the switch must change the model, not only the label: on real games the means follow each team's game count
        r, f = WP.preview(3, n=20), WP.preview(3, n=20, real_games=False)
        self.assertNotEqual(r["means"], f["means"])


class InjuryTags(unittest.TestCase):
    """Owner 2026-12-22 (council on the forecasting steps, card "Build the tag fix"): the pre-week forecast ignored Yahoo's
    tags. Week 9 counted Irving, Jerome, Gillespie and Harris as available and said 28%; the daily card said 8%."""
    GAMES = [("2026-12-21", "PHX", "MIN"), ("2026-12-23", "PHX", "LAL"), ("2026-12-26", "DAL", "PHX")]

    def state(self, **letters):
        return dict(teams=[dict(seat=10, players=[dict(player=n, yahoo_nba_team="PHX", slot="BN", status=v) for n, v in letters.items()])])

    def test_out_counts_only_games_from_the_return_date(self):
        got = WP.out_games(self.state(A="O", B="O", C="OFS", D="NA"), (10,), ("2026-12-21", "2026-12-27"), self.GAMES,
                           {"A": "2026-12-26", "B": "2026-12-20"})
        # B's date has already passed on the forecast's morning and he is still listed out: all three games, at the
        # measured share (owner 2026-12-28, "1"); until then his full schedule stood at the healthy rate
        self.assertEqual(got, {"A": 1, "B": 3, "C": 0, "D": 0})

    def test_a_player_ruled_out_plays_his_later_games_at_the_measured_share(self):
        self.assertEqual(WP.out_shares({"A": 1, "B": 3, "C": 0}), {"A": 0.40, "B": 0.40})
        import real_games as RG, co_gm as CG
        by = CG.load_pool()[1]; r = [by[n] for n in ("Nikola Jokic", "Anthony Edwards")]; g = {p["team"]: 4 for p in r}
        one = lambda **k: RG.team_week_model_games(r[:1], CG.arena.SEASON_CV, g, **k)[0]["PTS"]
        self.assertAlmostEqual(one(by_player={"Nikola Jokic": 2}, shares={"Nikola Jokic": 0.40}), r[0]["pts"] * 2 * 0.40, places=6)
        self.assertEqual(one(), one(shares={}))

    def test_questionable_doubtful_probable_and_healthy_are_left_alone(self):
        self.assertEqual(WP.out_games(self.state(A="Q", B="D", C="P", E=None), (10,), ("2026-12-21", "2026-12-27"), self.GAMES, {}), {})

    def test_another_seat_and_an_il_slot_are_not_read(self):
        st = self.state(A="O"); st["teams"][0]["players"][0]["slot"] = "IL"; st["teams"].append(dict(seat=3, players=[
            dict(player="Z", yahoo_nba_team="PHX", slot="BN", status="O")]))
        self.assertEqual(WP.out_games(st, (10,), ("2026-12-21", "2026-12-27"), self.GAMES, {}), {})

    def test_a_missing_espn_file_is_said_on_the_preview(self):
        # owner 2026-12-28 (council 4-1, "warn when the return dates are missing"): the page has said so since 12-22; pinned
        note = lambda f: WP._tag_note(dict(injuries=dict(file=f, out={"A": 0})))
        self.assertIn("(no ESPN file: out all week)", note(None))
        self.assertNotIn("no ESPN file", note("espn_injuries_2026-12-27.json"))

    def test_an_espn_file_with_blank_dates_is_said_on_the_preview(self):
        # owner 2026-12-28 ("1"): the file is there, its dates are not; the week card's own warning rides to the forecast
        import week_matchup as WM
        keep = WM._return_dates
        self.addCleanup(setattr, WM, "_return_dates", keep)
        WM._return_dates = lambda f, P: dict(file="espn_injuries_x.json", players={}, warning="WARNING: ESPN's return dates are missing: 0 of 90 rows")
        p = WP.preview(3, n=20)
        self.assertIn("0 of 90 rows", p["injuries"]["warning"])
        self.assertIn("(ESPN's return dates are missing: out all week)", WP._tag_note(p))
        WM._return_dates = lambda f, P: dict(file="espn_injuries_x.json", players={})
        p = WP.preview(3, n=20)
        self.assertNotIn("warning", p["injuries"]); self.assertNotIn("missing", WP._tag_note(p))

    def test_the_forecast_names_who_it_took_out_and_the_flat_shadow_is_unchanged(self):
        p = WP.preview(3, n=20)
        self.assertIn("injuries", p); self.assertIn("out", p["injuries"])
        self.assertEqual(p["shadow"]["method"], "flat 3.5")


class Snapshot(unittest.TestCase):
    """Owner 2026-10-27 (build 2): the Sunday snapshot copies the live pool and, beside it, the minutes-trend
    candidate pool when it exists; neither is ever overwritten."""
    def setUp(self):
        self.src = tempfile.mkdtemp(); self.dst = tempfile.mkdtemp()
        open(os.path.join(self.src, "pool_season.csv"), "w").write("player,pts\nA,10.0\n")

    def test_live_and_candidate_are_both_snapshotted(self):
        open(os.path.join(self.src, "pool_season_mt.csv"), "w").write("player,pts\nA,11.0\n")
        out = WP.snapshot(3, os.path.join(self.src, "pool_season.csv"), self.dst)
        self.assertEqual(sorted(os.path.basename(x) for x in out), ["lines_week3.csv", "lines_week3_mt.csv"])
        self.assertEqual(open(os.path.join(self.dst, "lines_week3_mt.csv")).read(), "player,pts\nA,11.0\n")

    def test_the_threes_candidate_is_snapshotted_when_it_exists(self):
        # owner 2026-11-12 (card: "Split threes into attempts and %"): pool_season_3s.csv beside the live pool
        open(os.path.join(self.src, "pool_season_3s.csv"), "w").write("player,tpm\nA,2.3\n")
        out = WP.snapshot(3, os.path.join(self.src, "pool_season.csv"), self.dst)
        self.assertEqual(sorted(os.path.basename(x) for x in out), ["lines_week3.csv", "lines_week3_3s.csv"])
        self.assertEqual(open(os.path.join(self.dst, "lines_week3_3s.csv")).read(), "player,tpm\nA,2.3\n")

    def test_the_usage_candidate_is_snapshotted_when_it_exists(self):
        # owner 2026-12-21 (card: "Shadow candidate now (Recommended)"): pool_season_usg.csv beside the live pool
        open(os.path.join(self.src, "pool_season_usg.csv"), "w").write("player,pts\nA,11.4\n")
        out = WP.snapshot(3, os.path.join(self.src, "pool_season.csv"), self.dst)
        self.assertEqual(sorted(os.path.basename(x) for x in out), ["lines_week3.csv", "lines_week3_usg.csv"])
        self.assertEqual(open(os.path.join(self.dst, "lines_week3_usg.csv")).read(), "player,pts\nA,11.4\n")

    def test_the_league_state_and_the_days_status_file_are_snapshotted_too(self):
        # owner 2026-10-27 (build 3): the Monday fit models each week on the rosters and tags true before it
        st = os.path.join(self.src, "league_state.json"); open(st, "w").write('{"as_of": "2026-11-01", "teams": []}')
        sd = os.path.join(self.src, "status"); os.makedirs(sd); open(os.path.join(sd, "status_2026-11-01.json"), "w").write("{}")
        out = WP.snapshot(3, os.path.join(self.src, "pool_season.csv"), self.dst, state=st, status=os.path.join(sd, "status_2026-11-01.json"))
        self.assertEqual(sorted(os.path.basename(x) for x in out), ["lines_week3.csv", "state_week3.json", "status_week3.json"])
        self.assertEqual(open(os.path.join(self.dst, "state_week3.json")).read(), '{"as_of": "2026-11-01", "teams": []}')

    def test_a_missing_state_or_status_file_is_skipped_not_fatal(self):
        out = WP.snapshot(3, os.path.join(self.src, "pool_season.csv"), self.dst, state=os.path.join(self.src, "nope.json"), status=None)
        self.assertEqual([os.path.basename(x) for x in out], ["lines_week3.csv"])

    def test_no_candidate_file_snapshots_the_live_pool_alone(self):
        out = WP.snapshot(3, os.path.join(self.src, "pool_season.csv"), self.dst)
        self.assertEqual([os.path.basename(x) for x in out], ["lines_week3.csv"])

    def test_an_existing_snapshot_is_not_overwritten(self):
        WP.snapshot(3, os.path.join(self.src, "pool_season.csv"), self.dst)
        open(os.path.join(self.src, "pool_season.csv"), "w").write("player,pts\nA,99.0\n")
        self.assertEqual(WP.snapshot(3, os.path.join(self.src, "pool_season.csv"), self.dst), [])
        self.assertEqual(open(os.path.join(self.dst, "lines_week3.csv")).read(), "player,pts\nA,10.0\n")

class LinesLabel(unittest.TestCase):
    """Owner 2026-10-27 ("Relabel future rows"): a new ledger row names the lines it ran on, by the brief's rule:
    the season pool when SEASON_POOL is set (the Sunday step sets it), else the frozen tag. Rows already written
    are never rewritten."""
    def _preview(self, pool):
        old = os.environ.pop("SEASON_POOL", None)
        if pool:
            os.environ["SEASON_POOL"] = pool
        try:
            return WP.preview(3, n=20)
        finally:
            os.environ.pop("SEASON_POOL", None)
            if old is not None:
                os.environ["SEASON_POOL"] = old

    def test_on_the_season_pool_the_row_says_so(self):
        pool = os.path.join(os.path.dirname(HERE), "data", "season", "pool_season.csv")
        self.assertEqual(self._preview(pool)["lines"], "season pool")

    def test_without_it_the_row_keeps_the_frozen_tag(self):
        self.assertEqual(self._preview(None)["lines"], WP.CG.LINES_TAG)



class StructuralBand(unittest.TestCase):
    """Owner 2026-11-09 (pick "Band + staleness"): the preview re-runs under each declared-band variant of
    weekly_availability and TEAM_WEEK_SHOCK, one at a time, and prints the P(win) range beside the seed spread; every
    patch is undone after its run."""
    def fake(self, week, n):
        # p_win reads the patched engine: the shock and the healthy tier each move it (0.80, the live healthy tier
        # since the owner's 2026-11-16 pick, is the zero point)
        a = WP.CG.arena
        return {"p_win": 0.40 + a.TEAM_WEEK_SHOCK + (a.weekly_availability({"note": ""}) - 0.80)}

    def test_each_variant_runs_once_and_the_engine_is_restored(self):
        a = WP.CG.arena
        shock, avail = a.TEAM_WEEK_SHOCK, a.weekly_availability
        b = WP.structural_band(4, 10, preview_fn=self.fake)
        self.assertEqual(a.TEAM_WEEK_SHOCK, shock); self.assertIs(a.weekly_availability, avail)
        labels = [v["label"] for v in b["variants"]]
        self.assertEqual(len(labels), 7)          # 3 shock variants (band of 2026-11-16) + 4 availability
        self.assertIn("no shared games shock (0.0)", labels); self.assertIn("healthy at its 95% low 0.87", labels)   # the band of 2026-12-28 (D-AV-2)
        v = {x["label"]: x for x in b["variants"]}
        # live shock 0.11 (Council 2026-11-16) + healthy at 0.89 (D-AV-2, owner pick 2026-12-28): 0.40 + 0.11 + 0.09
        self.assertAlmostEqual(b["baseline"], 0.60)
        self.assertAlmostEqual(v["no shared games shock (0.0)"]["p_win"], 0.49)
        self.assertAlmostEqual(v["healthy at its 95% low 0.87"]["p_win"], 0.58)
        self.assertAlmostEqual(v["healthy at its 95% high 0.91"]["p_win"], 0.62)
        self.assertAlmostEqual(v["risk at its 95% low 0.73"]["p_win"], 0.60)       # the fake reads only the healthy tier
        self.assertAlmostEqual(v["shock at the old 0.06"]["p_win"], 0.55)
        self.assertAlmostEqual(v["shock at the fit + 2 SE (0.13)"]["p_win"], 0.62)
        self.assertAlmostEqual(b["lo"], 0.49); self.assertAlmostEqual(b["hi"], 0.62)   # shock 0.0 -> 0.49; healthy 0.91 and shock 0.13 -> 0.62

    def test_the_preview_prints_the_band_and_says_what_it_is(self):
        p = {"week": 4, "opponent_team": "THEM", "opponent_manager": "M", "p_win": 0.41, "exp_cats": 4.22, "n_per_seed": 10000,
             "by_seed": {"2026": {"p_win": 0.41}, "2027": {"p_win": 0.41}}, "cat_p": {c: 0.5 for c in WP.CG.CATS},
             "means": {"owner": {c: 1.0 for c in WP.CG.CATS}, "opponent": {c: 1.0 for c in WP.CG.CATS}},
             "rosters_as_of": "2026-11-08", "lines": "season pool",
             "band": {"baseline": 0.41, "lo": 0.37, "hi": 0.46, "variants": [
                 {"constant": "arena.TEAM_WEEK_SHOCK", "label": "no shared games shock (0.0)", "p_win": 0.386, "shift": -0.024}]}}
        md = WP.render_preview(p, "2026-11-09", "2026-11-15")
        self.assertIn("Structural band: P(win) 37.0% to 46.0%", md)
        self.assertIn("no shared games shock (0.0) 38.6%", md)
        self.assertIn("±", md)                                    # the seed spread stays, named as such
        self.assertIn("seed spread only", md)


class Staleness(unittest.TestCase):
    """Owner 2026-11-09: on the Monday the week starts, the preview names the roster moves made since its rosters
    were taken; its forecast numbers (the pre-registered ledger entry) are never changed."""
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.news = os.path.join(self.d, "news"); os.makedirs(self.news)
        json.dump({"moves": [{"team": "SNOWTIME WHITE WALKERS", "seat": 3, "added": ["Jake LaRavia"], "dropped": ["Luguentz Dort"],
                              "to_il": ["Lauri Markkanen", "Luka Doncic"], "from_il": ["Josh Hart"]},
                             {"team": "Elsewhere", "seat": 6, "added": ["X"], "dropped": [], "to_il": [], "from_il": []}]},
                  open(os.path.join(self.news, "league_moves_2026-11-09.json"), "w"))
        json.dump({"moves": [{"team": "SNOWTIME WHITE WALKERS", "seat": 3, "added": ["Old"], "dropped": [], "to_il": [], "from_il": []}]},
                  open(os.path.join(self.news, "league_moves_2026-11-08.json"), "w"))   # on the rosters' own day: already in

    def test_moves_after_the_rosters_date_for_the_two_seats(self):
        lines = WP.moves_since("2026-11-08", "2026-11-09", (10, 3), self.news)
        self.assertEqual(lines, ["2026-11-09 SNOWTIME WHITE WALKERS: added Jake LaRavia; dropped Luguentz Dort; "
                                 "to IL Lauri Markkanen, Luka Doncic; off IL Josh Hart"])

    def test_an_afternoon_record_the_next_morning_already_covers_is_not_counted_twice(self):
        # red team 2026-11-09: the 11-08 afternoon record and the 11-09 morning record both carried seat 3's moves (a
        # morning record diffs against the previous morning, so it already holds the afternoon's moves)
        json.dump({"moves": [{"team": "Lauri's Prime Rib", "seat": 3, "added": ["Jake LaRavia"], "dropped": [], "to_il": ["Luka Doncic"], "from_il": []}]},
                  open(os.path.join(self.news, "league_moves_2026-11-08_pm.json"), "w"))
        lines = WP.moves_since("2026-11-08", "2026-11-09", (10, 3), self.news)
        self.assertEqual(len(lines), 1); self.assertTrue(lines[0].startswith("2026-11-09 SNOWTIME"))
        # with no later morning record, the afternoon record is the only word on those moves and is kept
        os.remove(os.path.join(self.news, "league_moves_2026-11-09.json"))
        self.assertEqual(len(WP.moves_since("2026-11-08", "2026-11-09", (10, 3), self.news)), 1)

    def test_the_note_is_added_once_and_the_numbers_are_untouched(self):
        md = os.path.join(self.d, "week_04.md")
        body = "# Week 4 preview\n\nP(win the week): **41.0%**\n\n_Rosters as of 2026-11-08; lines season pool._\n"
        open(md, "w").write(body)
        WP.stale_note(md, "2026-11-08", "2026-11-09", (10, 3), self.news)
        WP.stale_note(md, "2026-11-08", "2026-11-09", (10, 3), self.news)
        out = open(md).read()
        self.assertTrue(out.startswith(body))
        self.assertEqual(out.count("Moves since these rosters"), 1)
        self.assertIn("this forecast does not include them; the week card does", out)

if __name__ == "__main__":
    unittest.main(verbosity=2)

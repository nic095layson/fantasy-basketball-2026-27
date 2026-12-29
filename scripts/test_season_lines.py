#!/usr/bin/env python3
"""Red-first tests for scripts/season_lines.py (in-season tool, Council 2026-10-19 decision 8: a season line
blended from the pinned preseason line and the season's actuals, per-category prior strengths in games).

    python3 scripts/test_season_lines.py
"""
import csv
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import season_lines as S  # noqa: E402

KIT_ROW = dict(name="Test Guard", team="BOS", pos="PG", gp="70", mpg="30.0", fgp="0.450", fga="12.0", ftp="0.800",
               fta="4.0", tpm="2.0", pts="18.0", reb="4.0", ast="5.0", stl="1.0", blk="0.5", tov="2.0")
DECK_ROW = dict(player="Test Guard", team="BOS", pos="PG", fg_pct="0.450", fga="12.0", ft_pct="0.800", fta="4.0",
                tpm="2.0", pts="18.0", reb="4.0", ast="5.0", stl="1.0", blk="0.5", tov="2.0", note="")


def box(name, n, **per_game):
    """n identical regular-season box lines for a player, per-game values given."""
    base = dict(min=30, pts=18, fgm=5, fga=12, tpm=2, tpa=5, ftm=3, fta=4, reb=4, ast=5, tov=2, stl=1, blk=0)
    base.update(per_game)
    return [dict(base, name=name, pool_name=name, team="BOS", dnp=False, game=str(i)) for i in range(n)]


def record(date, players, season_type=2):
    return dict(date=date, players=players, games=[dict(espn_id=str(i), season_type=season_type) for i in range(len({p["game"] for p in players}))])


class Priors(unittest.TestCase):
    def test_prior_games_derive_from_the_measured_stability(self):
        # k = n (1 - rho) / rho at n = 65 games, rho the three-transition mean of after-report-2026-10-09-market.md
        self.assertAlmostEqual(S.prior_games(0.872, 65), 9.5, places=1)   # 3PM
        self.assertAlmostEqual(S.prior_games(0.634, 65), 37.5, places=1)  # FT%
        for c, k in S.PRIOR_GAMES.items():
            self.assertAlmostEqual(k, S.prior_games(S.STABILITY[c], S.SEASON_GAMES), places=1, msg=c)


class Totals(unittest.TestCase):
    def test_regular_season_games_only_and_dnp_excluded(self):
        recs = [record("2026-10-16", box("Test Guard", 2), season_type=1), record("2026-10-21", box("Test Guard", 3))]
        recs[1]["players"].append(dict(box("Test Guard", 1)[0], dnp=True, min=0, game="dnp"))
        t = S.totals(recs)
        self.assertEqual(t["Test Guard"]["games"], 3)

    def test_unpooled_lines_are_kept_under_their_source_name(self):
        rows = box("Nobody Here", 2); rows = [dict(r, pool_name=None) for r in rows]
        t = S.totals([record("2026-10-21", rows)])
        self.assertEqual(t["Nobody Here"]["games"], 2); self.assertTrue(t["Nobody Here"]["unpooled"])


class Blend(unittest.TestCase):
    def test_zero_games_returns_the_preseason_line_exactly(self):
        out = S.blend_kit(dict(KIT_ROW), None)
        self.assertEqual(out, KIT_ROW)

    def test_counting_cat_moves_by_n_over_k_plus_n(self):
        t = S.totals([record("2026-10-21", box("Test Guard", 10, pts=30))])["Test Guard"]
        out = S.blend_kit(dict(KIT_ROW), t)
        k = S.PRIOR_GAMES["PTS"]
        self.assertAlmostEqual(float(out["pts"]), (k * 18.0 + 10 * 30.0) / (k + 10), delta=0.05)  # lines carry one decimal

    def test_percentages_blend_on_attempts(self):
        t = S.totals([record("2026-10-21", box("Test Guard", 10, fgm=3, fga=12))])["Test Guard"]  # .250 on 12 attempts
        out = S.blend_kit(dict(KIT_ROW), t)
        k = S.PRIOR_GAMES["FG%"]
        exp = (k * 12.0 * 0.450 + 10 * 3) / (k * 12.0 + 10 * 12)
        self.assertAlmostEqual(float(out["fgp"]), exp, places=3)

    def test_deck_schema_blends_the_same_way_and_keeps_the_note(self):
        t = S.totals([record("2026-10-21", box("Test Guard", 10, pts=30))])["Test Guard"]
        out = S.blend_deck(dict(DECK_ROW, note="keep me"), t)
        k = S.PRIOR_GAMES["PTS"]
        self.assertAlmostEqual(float(out["pts"]), (k * 18.0 + 10 * 30.0) / (k + 10), delta=0.05)  # lines carry one decimal
        self.assertEqual(out["note"], "keep me")

    def test_three_point_attempts_are_not_a_pool_column_but_tpm_blends(self):
        t = S.totals([record("2026-10-21", box("Test Guard", 10, tpm=4))])["Test Guard"]
        out = S.blend_kit(dict(KIT_ROW), t)
        self.assertGreater(float(out["tpm"]), 2.0)


class Run(unittest.TestCase):
    def test_identity_run_writes_byte_equal_lines_and_zero_movers(self):
        with tempfile.TemporaryDirectory() as d:
            kit = os.path.join(d, "kit.csv"); deck = os.path.join(d, "deck.csv")
            with open(kit, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(KIT_ROW)); w.writeheader(); w.writerow(KIT_ROW)
            with open(deck, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(DECK_ROW)); w.writeheader(); w.writerow(DECK_ROW)
            rec = S.run(date="2026-10-20", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d)
            self.assertEqual(rec["players_with_games"], 0); self.assertEqual(rec["movers"], [])
            self.assertEqual(open(os.path.join(d, "projections_season.csv")).read().replace("\r", ""),
                             open(kit).read().replace("\r", ""))
            self.assertEqual(open(os.path.join(d, "pool_season.csv")).read().replace("\r", ""),
                             open(deck).read().replace("\r", ""))

    def _two_planes(self, d, kit_name, deck_name, box_name, pool_name):
        kit = os.path.join(d, "kit.csv"); deck = os.path.join(d, "deck.csv")
        with open(kit, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(KIT_ROW)); w.writeheader(); w.writerow(dict(KIT_ROW, name=kit_name))
        with open(deck, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(DECK_ROW)); w.writeheader(); w.writerow(dict(DECK_ROW, player=deck_name))
        rows = [dict(r, name=box_name, pool_name=pool_name) for r in box("x", 3, pts=30)]
        S.run(date="2026-10-22", actuals=[record("2026-10-21", rows)], kit_csv=kit, deck_csv=deck, out_dir=d)
        return (next(csv.DictReader(open(os.path.join(d, "projections_season.csv"))))["pts"],
                next(csv.DictReader(open(os.path.join(d, "pool_season.csv"))))["pts"])

    def test_a_line_filed_under_the_kits_spelling_reaches_the_deck_plane_too(self):
        # owner 2026-10-22 (the name-mismatch fix): the box pull files Darius Acuff Jr. under the kit's "Darius Acuff";
        # the deck plane carries Yahoo's spelling and must still receive his games
        with tempfile.TemporaryDirectory() as d:
            kit_pts, deck_pts = self._two_planes(d, "Darius Acuff", "Darius Acuff Jr.", "Darius Acuff Jr.", "Darius Acuff")
            self.assertNotEqual(kit_pts, KIT_ROW["pts"]); self.assertEqual(kit_pts, deck_pts)

    def test_an_aliased_line_reaches_the_deck_planes_spelling(self):
        # "Cameron Johnson" (ESPN, Yahoo, the deck) is "Cam Johnson" in the kit's file and alias table
        with tempfile.TemporaryDirectory() as d:
            kit_pts, deck_pts = self._two_planes(d, "Cam Johnson", "Cameron Johnson", "Cameron Johnson", "Cam Johnson")
            self.assertNotEqual(kit_pts, KIT_ROW["pts"]); self.assertEqual(kit_pts, deck_pts)

    def test_additions_join_the_deck_plane_after_the_snapshot_rows(self):
        # owner 2026-10-21 option (b): the frozen Version 69 snapshot stays untouched; in-season pickups follow it
        with tempfile.TemporaryDirectory() as d:
            kit = os.path.join(d, "kit.csv"); deck = os.path.join(d, "deck.csv"); adds = os.path.join(d, "adds.csv")
            with open(kit, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(KIT_ROW)); w.writeheader(); w.writerow(KIT_ROW)
            for path, name in ((deck, DECK_ROW["player"]), (adds, "Pickup Center")):
                with open(path, "w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=list(DECK_ROW)); w.writeheader(); w.writerow(dict(DECK_ROW, player=name))
            S.run(date="2026-10-20", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, additions_csv=adds)
            names = [r["player"] for r in csv.DictReader(open(os.path.join(d, "pool_season.csv")))]
            self.assertEqual(names, [DECK_ROW["player"], "Pickup Center"])

    def test_an_addition_already_in_the_snapshot_is_refused(self):
        # written after the code (green from the start, stated): a pickup the snapshot already carries would be two lines
        with tempfile.TemporaryDirectory() as d:
            kit = os.path.join(d, "kit.csv"); deck = os.path.join(d, "deck.csv"); adds = os.path.join(d, "adds.csv")
            with open(kit, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(KIT_ROW)); w.writeheader(); w.writerow(KIT_ROW)
            for path in (deck, adds):
                with open(path, "w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=list(DECK_ROW)); w.writeheader(); w.writerow(DECK_ROW)
            with self.assertRaisesRegex(ValueError, DECK_ROW["player"]):
                S.run(date="2026-10-20", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, additions_csv=adds)
            self.assertFalse(os.path.exists(os.path.join(d, "pool_season.csv")))

    def test_the_command_line_run_reads_the_kits_additions_file(self):
        # end to end on the real inputs, written to a scratch folder: Drummond's pickup row reaches pool_season.csv
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run([sys.executable, os.path.join(HERE, "season_lines.py"), "--date", "2026-10-21", "--out", d],
                               capture_output=True, text=True)
            self.assertIn("SEASON LINES: PASS", p.stdout, p.stdout + p.stderr)
            names = [r["player"] for r in csv.DictReader(open(os.path.join(d, "pool_season.csv"), encoding="utf-8"))]
            self.assertIn("Andre Drummond", names)


if __name__ == "__main__":
    unittest.main(verbosity=2)


class MinutesSwitch(unittest.TestCase):
    """Owner 2026-11-16 (card: "Switch now", D-ML-1 met weeks 2-4): the season line's points, rebounds and assists are
    the blend's times the minutes ratio (forecast / implicit minutes, minutes_line.py); every other column is the
    blend's. The unswitched blend is written beside it as *_blend.csv."""

    def _run(self, d, mins=40, n=3, late=0):
        kit = os.path.join(d, "kit.csv"); deck = os.path.join(d, "deck.csv"); pre = os.path.join(d, "pre.csv")
        for path, row in ((kit, KIT_ROW), (deck, DECK_ROW), (pre, KIT_ROW)):
            with open(path, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader(); w.writerow(row)
        rows = [dict(r, game="0", pool_name=None if i < late else r["pool_name"]) for i, r in enumerate(box("Test Guard", n, min=mins, pts=30))]
        recs = [record(f"2026-11-{10 + i:02d}", [rows[i]]) for i in range(n)]
        rec = S.run(date="2026-11-16", actuals=recs, kit_csv=kit, deck_csv=deck, out_dir=d, pre_kit_csv=pre)
        read = lambda name: next(csv.DictReader(open(os.path.join(d, name))))
        return rec, read

    def test_points_rebounds_and_assists_take_the_minutes_ratio_and_nothing_else_moves(self):
        with tempfile.TemporaryDirectory() as d:
            rec, read = self._run(d)
            w = [0.5 ** (age / 5.0) for age in (0, 1, 2)]                    # newest first
            forecast = (3.0 * 30.0 + sum(w) * 40.0) / (3.0 + sum(w))
            k = float(S.PRIOR_GAMES["PTS"]); implicit = (k * 30.0 + 120.0) / (k + 3)
            ratio = forecast / implicit
            blend, live = read("projections_season_blend.csv"), read("projections_season.csv")
            for c in ("pts", "reb", "ast"):
                self.assertAlmostEqual(float(live[c]), round(float(blend[c]) * ratio, 1), places=6)
            for c in ("fgp", "fga", "ftp", "fta", "tpm", "stl", "blk", "tov", "gp", "mpg"):
                self.assertEqual(live[c], blend[c])
            dblend, dlive = read("pool_season_blend.csv"), read("pool_season.csv")
            self.assertEqual((dlive["pts"], dlive["reb"], dlive["ast"]), (live["pts"], live["reb"], live["ast"]))
            self.assertEqual(dlive["fga"], dblend["fga"])
            self.assertEqual(rec["line_switch"]["cats"], ["pts", "reb", "ast"])
            self.assertAlmostEqual(rec["line_switch"]["ratios"]["Test Guard"], round(ratio, 4))

    def test_games_filed_before_he_joined_the_pool_count_toward_the_ratio(self):
        # Bennett Stirtz (owner 2026-12-29): the averages held all 32 of his games, the minutes ratio only the 4 since 12-22
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            (full, read_full), (split, read_split) = self._run(a, n=5), self._run(b, n=5, late=3)
            self.assertEqual(split["line_switch"]["ratios"], full["line_switch"]["ratios"])
            self.assertEqual(read_split("projections_season.csv"), read_full("projections_season.csv"))

    def test_no_games_leaves_the_live_line_equal_to_the_blend(self):
        with tempfile.TemporaryDirectory() as d:
            rec, read = self._run(d, n=0)
            self.assertEqual(open(os.path.join(d, "projections_season.csv")).read(),
                             open(os.path.join(d, "projections_season_blend.csv")).read())


class AutoRows(unittest.TestCase):
    """Owner 2026-11-05 ("Not in the pool ... is this not something the tool can pull during the morning runner?"),
    pick "auto season line": a rostered player the pool lacks with AUTO_MIN_GAMES+ box games gets a plane row whose
    preseason line is the replacement prior, then blends like every other row; fewer games, or a name already on
    the plane, gets nothing; the record names each auto row and drops him from unpooled_with_games."""
    def plane(self, d, n=3):
        kit = os.path.join(d, "kit.csv"); deck = os.path.join(d, "deck.csv")
        with open(kit, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(KIT_ROW)); w.writeheader(); w.writerow(KIT_ROW)
        with open(deck, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(DECK_ROW)); w.writeheader()
            for i in range(n):
                w.writerow(dict(DECK_ROW, player=f"Plane {i}", pts=str(18.0 - 4 * i), reb=str(4.0 + i)))
        return kit, deck

    def state(self, d, name="New Guy", positions=("SG", "SF")):
        p = os.path.join(d, "state.json")
        with open(p, "w") as f:
            json.dump(dict(unpooled=[dict(player=name, fantasy_team="THEM", seat=3, slot="BN", nba_team="LAL", status=None)],
                           teams=[dict(name="THEM", seat=3, players=[], unpooled=[dict(player=name, slot="BN", nba_team="LAL", positions=list(positions))])]), f)
        return p

    def test_replacement_prior_is_the_band_mean_and_a_short_plane_uses_its_tail(self):
        rows = [dict(DECK_ROW, player=f"P{i}", pts=str(20.0 - i)) for i in range(5)]
        pr = S.replacement_prior(rows, lo=146, hi=166)
        self.assertEqual(pr["rows"], 5); self.assertEqual(pr["band"], [146, 166])
        self.assertAlmostEqual(pr["pts"], sum(20.0 - i for i in range(5)) / 5, places=6)
        pr2 = S.replacement_prior(rows, lo=2, hi=3)
        self.assertEqual(pr2["rows"], 2); self.assertAlmostEqual(pr2["pts"], (19.0 + 18.0) / 2, places=6)

    def test_three_games_make_a_row_blended_from_the_prior_two_do_not(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck = self.plane(d); st = self.state(d)
            rows = [dict(r, name="New Guy", pool_name=None) for r in box("x", 3, pts=30)]
            rec = S.run(date="2026-11-05", actuals=[record("2026-11-04", rows)], kit_csv=kit, deck_csv=deck, out_dir=d, state_json=st)
            self.assertEqual([a["player"] for a in rec["auto_rows"]], ["New Guy"]); self.assertEqual(rec["auto_rows"][0]["games"], 3)
            self.assertEqual(rec["auto_rows"][0]["pos"], "SG,SF"); self.assertNotIn("New Guy", rec["unpooled_with_games"])
            out = {r["player"]: r for r in csv.DictReader(open(os.path.join(d, "pool_season.csv")))}
            self.assertIn("New Guy", out); row = out["New Guy"]
            self.assertEqual(row["team"], "LAL"); self.assertEqual(row["pos"], "SG,SF"); self.assertTrue(row["note"].startswith("auto:"))
            prior = S.replacement_prior([dict(DECK_ROW, player=f"Plane {i}", pts=str(18.0 - 4 * i), reb=str(4.0 + i)) for i in range(3)])
            k = S.PRIOR_GAMES["PTS"]
            self.assertAlmostEqual(float(row["pts"]), (k * prior["pts"] + 90) / (k + 3), places=1)
            self.assertEqual(rec["auto_rule"], dict(min_games=S.AUTO_MIN_GAMES, prior_band=[S.AUTO_PRIOR_LO, S.AUTO_PRIOR_HI]))
            rows2 = [dict(r, name="New Guy", pool_name=None) for r in box("x", 2, pts=30)]
            rec2 = S.run(date="2026-11-05", actuals=[record("2026-11-04", rows2)], kit_csv=kit, deck_csv=deck, out_dir=d, state_json=st)
            self.assertEqual(rec2["auto_rows"], []); self.assertIn("New Guy", rec2["unpooled_with_games"])
            self.assertNotIn("New Guy", {r["player"] for r in csv.DictReader(open(os.path.join(d, "pool_season.csv")))})

    def available(self, d, rows, listed=(), date="2026-11-05", state=None, days=("2026-11-04",), run_date=None):
        """run() with the unrostered rule on; listed: (name, team, position) on Yahoo's available list."""
        kit, deck = self.plane(d); pull = os.path.join(d, "pull.json")
        with open(pull, "w") as f:
            json.dump(dict(free_agents=dict(freeAgents=[dict(name=n, team=t, position=p) for n, t, p in listed])), f)
        rec = S.run(date=run_date or date, actuals=[record(x, rows) for x in days], kit_csv=kit, deck_csv=deck, out_dir=d,
                    state_json=state, pull_json=pull, rate_available=True)
        return rec, {r["player"]: r for r in csv.DictReader(open(os.path.join(d, "pool_season.csv")))}

    def test_a_listed_free_agent_the_pool_lacks_is_rated_from_three_games(self):
        # owner 2026-12-22 ("Full fix now"): Bennett Stirtz was on Yahoo's list for weeks with 28 games and no line
        with tempfile.TemporaryDirectory() as d:
            rows = [dict(r, name="Listed Guy", pool_name=None) for r in box("x", 3, pts=30)]
            rec, out = self.available(d, rows, [("Listed Guy", "OKC", "PG"), ("Two Gamer", "BOS", "C"), ("Plane 0", "LAL", "SG")])
            self.assertEqual([a["player"] for a in rec["auto_available"]], ["Listed Guy"])
            self.assertEqual((out["Listed Guy"]["pos"], out["Listed Guy"]["team"]), ("PG", "OKC"))
            self.assertTrue(out["Listed Guy"]["note"].startswith(S.AVAILABLE_NOTE))
            self.assertEqual([(x["player"], x["reason"]) for x in rec["not_rated"]], [("Two Gamer", "0 games, needs 3")])
            self.assertEqual(rec["auto_rows"], []); self.assertNotIn("Listed Guy", rec["unpooled_with_games"])

    def test_a_regular_off_yahoos_list_is_rated_with_his_espn_position(self):
        with tempfile.TemporaryDirectory() as d:
            mk = lambda n, k, m, **x: [dict(r, name=n, pool_name=None, min=m, **x) for r in box("x", k, pts=10)]
            rows = mk("Regular", 5, 20, espn_pos="F") + mk("Four Games", 4, 30, espn_pos="G") + mk("Deep Bench", 6, 14, espn_pos="C") + mk("No Position", 5, 25)
            rec, out = self.available(d, rows)
            self.assertEqual([a["player"] for a in rec["auto_available"]], ["Regular"]); self.assertEqual(out["Regular"]["pos"], "SF,PF")
            self.assertEqual([(x["player"], x["reason"]) for x in rec["not_rated"]], [("No Position", "position unknown until his next box score")])

    def test_a_regular_who_has_not_played_for_two_weeks_is_left_out(self):
        with tempfile.TemporaryDirectory() as d:
            rows = [dict(r, name="Gone", pool_name=None, min=30, espn_pos="G") for r in box("x", 5, pts=10)]
            self.assertEqual(self.available(d, rows, run_date="2026-11-19")[0]["auto_available"], [])
            self.assertEqual(len(self.available(d, rows, run_date="2026-11-18")[0]["auto_available"]), 1)

    def test_a_rostered_player_keeps_the_rostered_rule_and_other_lines_do_not_move(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as e:
            rows = [dict(r, name="New Guy", pool_name=None, min=30, espn_pos="G") for r in box("x", 5, pts=30)]
            st = self.state(d); rec, out = self.available(d, rows, [("New Guy", "LAL", "SG")], state=st)
            self.assertEqual([a["player"] for a in rec["auto_rows"]], ["New Guy"]); self.assertEqual(rec["auto_available"], [])
            kit, deck = self.plane(e); off = S.run(date="2026-11-05", actuals=[record("2026-11-04", rows)], kit_csv=kit, deck_csv=deck, out_dir=e)
            self.assertEqual(off["auto_available"], []); base = {r["player"]: r for r in csv.DictReader(open(os.path.join(e, "pool_season.csv")))}
            self.assertEqual({k: v for k, v in out.items() if k != "New Guy"}, base)

    def rostered_state(self, d, names):
        p = os.path.join(d, "state.json")
        with open(p, "w") as f:
            json.dump(dict(unpooled=[], teams=[dict(name="THEM", seat=3, players=[dict(player=n, slot="BN") for n in names], unpooled=[])]), f)
        return p

    def test_a_rostered_deck_row_with_no_kit_row_gets_a_kit_row_from_its_blended_line(self):
        # owner 2026-11-20 (option 3, "Line from his games"): Landry Shamet was in the deck plane, not in the kit file,
        # and the 5 AM deck halted on "no season-board row"; the kit plane now carries his blended deck line
        with tempfile.TemporaryDirectory() as d:
            kit, deck = self.plane(d)   # kit: Test Guard (gp 70); deck: Plane 0..2
            st = self.rostered_state(d, ["Plane 1", "Test Guard"])
            rows = [dict(r, name="Plane 1", pool_name="Plane 1") for r in box("x", 4, pts=30, min=20)]
            rec = S.run(date="2026-11-20", actuals=[record("2026-11-19", rows)], kit_csv=kit, deck_csv=deck, out_dir=d, state_json=st)
            kit_out = {r["name"]: r for r in csv.DictReader(open(os.path.join(d, "projections_season.csv")))}
            deck_out = {r["player"]: r for r in csv.DictReader(open(os.path.join(d, "pool_season.csv")))}
            self.assertIn("Plane 1", kit_out); k, p = kit_out["Plane 1"], deck_out["Plane 1"]
            for kc, dc in (("fgp", "fg_pct"), ("ftp", "ft_pct"), ("fga", "fga"), ("fta", "fta"), ("tpm", "tpm"), ("pts", "pts"),
                           ("reb", "reb"), ("ast", "ast"), ("stl", "stl"), ("blk", "blk"), ("tov", "tov")):
                self.assertEqual(k[kc], p[dc], kc)
            self.assertEqual(k["gp"], "70"); self.assertEqual(k["mpg"], "20.0")   # the kit file's median gp; his box minutes
            self.assertEqual([x["player"] for x in rec["kit_rows"]], ["Plane 1"]); self.assertEqual(rec["kit_rows"][0]["gp_basis"], "kit median")
            # not rostered, or already a kit row: nothing added
            self.assertNotIn("Plane 0", kit_out); self.assertEqual(sum(1 for n in kit_out if n == "Test Guard"), 1)
            # the blend file carries the same row (the minutes candidate reads it)
            self.assertIn("Plane 1", {r["name"] for r in csv.DictReader(open(os.path.join(d, "projections_season_blend.csv")))})

    def test_the_kit_row_gp_follows_the_registered_quantile(self):
        # owner 2026-11-23 ("Register median-games rule", D-KR-1): the rule is a named constant the registry check sees
        import importlib.util
        spec = importlib.util.spec_from_file_location("CC", os.path.join(os.path.dirname(os.path.abspath(__file__)), "redteam", "check_constants.py"))
        CC = importlib.util.module_from_spec(spec); spec.loader.exec_module(CC)
        reg = {(r["module"], r["name"]): r for r in CC.load_registry()["constants"]} if isinstance(CC.load_registry(), dict) else {(r["module"], r["name"]): r for r in CC.load_registry()}
        self.assertEqual(reg[("season_lines", "KIT_ROW_GP_QUANTILE")]["value"], S.KIT_ROW_GP_QUANTILE)
        self.assertEqual(reg[("season_lines", "KIT_ROW_GP_QUANTILE")]["status"], "uncalibrated")
        kit_rows = [dict(name=f"K{i}", gp=str(g)) for i, g in enumerate([40, 60, 70, 80])]
        deck = [dict(player="New One", team="NYK", pos="SG", fg_pct="0.45", ft_pct="0.8",
                     **{c: "1.0" for c in ("fga", "fta", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")})]
        st = dict(teams=[dict(players=[dict(player="New One")])])
        old = S.KIT_ROW_GP_QUANTILE
        try:
            for q, want in ((0.5, 65.0), (0.0, 40.0), (1.0, 80.0), (0.25, 55.0)):
                S.KIT_ROW_GP_QUANTILE = q
                rows, rec = S.kit_rows_for_rostered(kit_rows, deck, ["name", "team", "pos", "gp", "mpg"], None, lambda n: {}, st)
                self.assertEqual(float(rows[0]["gp"]), want, q)
        finally:
            S.KIT_ROW_GP_QUANTILE = old

    def test_a_rostered_deck_row_with_no_games_still_gets_a_kit_row(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck = self.plane(d); st = self.rostered_state(d, ["Plane 2"])
            rec = S.run(date="2026-11-20", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, state_json=st)
            k = {r["name"]: r for r in csv.DictReader(open(os.path.join(d, "projections_season.csv")))}["Plane 2"]
            self.assertEqual(k["pts"], "10.0"); self.assertEqual(k["mpg"], "0.0"); self.assertEqual(rec["kit_rows"][0]["games"], 0)

    def test_a_name_already_on_the_plane_and_no_state_file_make_no_row(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck = self.plane(d); st = self.state(d, name="Plane 0")
            rows = [dict(r, name="Plane 0", pool_name="Plane 0") for r in box("x", 5)]
            rec = S.run(date="2026-11-05", actuals=[record("2026-11-04", rows)], kit_csv=kit, deck_csv=deck, out_dir=d, state_json=st)
            self.assertEqual(rec["auto_rows"], [])
            self.assertEqual(sum(1 for r in csv.DictReader(open(os.path.join(d, "pool_season.csv"))) if r["player"] == "Plane 0"), 1)
            rec = S.run(date="2026-11-05", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, state_json=os.path.join(d, "missing.json"))
            self.assertEqual(rec["auto_rows"], []); self.assertIsNone(rec["inputs"]["state"])

#!/usr/bin/env python3
"""Red-first tests for the kit's in-season tag overrides in scripts/season_lines.py (owner 2026-10-22, D-RR-1:
"Remove it", then the route "Kit season override"). The frozen Version 69 snapshot (deck players_v69.csv) is never
edited; data/tag_overrides.csv replaces one player's leading note tag in the season pool the brief, week matchup and
availability calibration read, and refuses an override whose expected tag no longer matches the snapshot.

    python3 scripts/test_tag_overrides.py
"""
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import season_lines as S  # noqa: E402
import co_gm  # noqa: E402  (imports the deck's hoops and arena from the sibling checkout)
import team_updates as TU  # noqa: E402
sys.path.insert(0, os.path.join(S.KIT, "report"))
import rank_engine as RE  # noqa: E402

KIT_ROW = dict(name="Test Wing", team="SAC", pos="SF", gp="70", mpg="26.0", fgp="0.440", fga="10.0", ftp="0.850",
               fta="3.0", tpm="1.9", pts="13.8", reb="3.9", ast="1.7", stl="0.7", blk="0.2", tov="1.5")
DECK_ROW = dict(player="Test Wing", team="SAC", pos="SF", fg_pct="0.440", fga="10.0", ft_pct="0.850", fta="3.0",
                tpm="1.9", pts="13.8", reb="3.9", ast="1.7", stl="0.7", blk="0.2", tov="1.5",
                note="inj-eye-risk (retinal surgery Feb); 10/9: started the 10/8 game")
OTHER_ROW = dict(DECK_ROW, player="Other Guard", pos="PG", note="inj-knee-risk (first season back)")
OVERRIDE = dict(player="Test Wing", tag_from="inj-eye-risk", tag_to="tag-cleared", decided="2026-10-22 owner D-RR-1",
                receipt="after-report-2026-10-22-risk-rows.md §4")


def write(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)


def inputs(d, deck_rows=(DECK_ROW, OTHER_ROW), overrides=(OVERRIDE,), override_fields=None):
    kit, deck, ov = (os.path.join(d, n) for n in ("kit.csv", "deck.csv", "overrides.csv"))
    write(kit, [KIT_ROW], list(KIT_ROW))
    write(deck, list(deck_rows), list(DECK_ROW))
    write(ov, list(overrides), override_fields or list(OVERRIDE))
    return kit, deck, ov


def pool(d):
    return list(csv.DictReader(open(os.path.join(d, "pool_season.csv"), encoding="utf-8")))


class Override(unittest.TestCase):
    def test_the_leading_tag_is_replaced_and_the_prose_kept(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d)
            S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)
            note = pool(d)[0]["note"]
            self.assertEqual(S.note_tag(note), "tag-cleared")
            self.assertTrue(note.endswith(" (retinal surgery Feb); 10/9: started the 10/8 game"), note)

    def test_only_the_named_players_note_changes(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d)
            S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)
            out = pool(d)
            self.assertEqual(out[1], OTHER_ROW)
            self.assertEqual({k: v for k, v in out[0].items() if k != "note"}, {k: v for k, v in DECK_ROW.items() if k != "note"})

    def test_the_consumers_read_the_override_as_healthy(self):
        # the deck's own leading-tag rules: the board's availability and the season simulator's weekly availability
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d)
            S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)
            row = pool(d)[0]
            self.assertEqual(co_gm.hoops.availability(row), 1.0)
            self.assertEqual(co_gm.arena.weekly_availability(row), 0.89)   # healthy tier, D-AV-2 2027-01-04 (0.75 on 2026-12-28, 0.80 from 2026-11-16)
            self.assertEqual(co_gm.hoops.availability(DECK_ROW), 0.78)

    def test_a_stale_override_is_refused_and_nothing_is_written(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d, overrides=(dict(OVERRIDE, tag_from="inj-knee-risk"),))
            with self.assertRaisesRegex(ValueError, "Test Wing.*inj-eye-risk.*inj-knee-risk"):
                S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)
            self.assertFalse(os.path.exists(os.path.join(d, "pool_season.csv")))

    def test_a_player_outside_the_deck_plane_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d, overrides=(dict(OVERRIDE, player="Nobody Here"),))
            with self.assertRaisesRegex(ValueError, "Nobody Here"):
                S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)

    def test_a_file_with_other_columns_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d, overrides=({"player": "Test Wing", "tag": "tag-cleared"},),
                                   override_fields=["player", "tag"])
            with self.assertRaisesRegex(ValueError, "columns"):
                S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)

    def test_a_replacement_must_be_one_tag_token(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d, overrides=(dict(OVERRIDE, tag_to="healthy now"),))
            with self.assertRaisesRegex(ValueError, "one tag"):
                S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)

    def test_an_override_without_a_decision_is_refused(self):
        # found by the delivery check (2026-10-22): an empty "decided" cell raised IndexError, not the FAIL line
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d, overrides=(dict(OVERRIDE, decided=" "),))
            with self.assertRaisesRegex(ValueError, "decided"):
                S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)

    def test_no_overrides_file_leaves_the_pool_byte_equal(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck, _ = inputs(d)
            S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d,
                  overrides_csv=os.path.join(d, "absent.csv"))
            self.assertEqual(open(os.path.join(d, "pool_season.csv"), encoding="utf-8").read().replace("\r", ""),
                             open(deck, encoding="utf-8").read().replace("\r", ""))

    def test_the_record_names_each_override_applied(self):
        with tempfile.TemporaryDirectory() as d:
            kit, deck, ov = inputs(d)
            rec = S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)
            self.assertEqual(rec["tag_overrides"], [dict(player="Test Wing", tag_from="inj-eye-risk", tag_to="tag-cleared")])

    def test_the_command_line_run_reads_the_kits_overrides_file(self):
        # end to end on the real inputs, written to a scratch folder: Hunter's eye tag is cleared in the season pool only
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run([sys.executable, os.path.join(HERE, "season_lines.py"), "--date", "2026-10-22", "--out", d],
                               capture_output=True, text=True)
            self.assertIn("SEASON LINES: PASS", p.stdout, p.stdout + p.stderr)
            hunter = next(r for r in pool(d) if r["player"] == "De'Andre Hunter")
            self.assertEqual(S.note_tag(hunter["note"]), "tag-cleared")
            with open(S.DECK_CSV, encoding="utf-8") as f:
                snap = next(r for r in csv.DictReader(f) if r["player"] == "De'Andre Hunter")
            self.assertEqual(S.note_tag(snap["note"]), "inj-eye-risk")

    def test_a_player_back_from_a_long_injury_plays_again_in_the_season_odds(self):
        # D-NK-1 (owner 2026-12-29, "Yes add both"): Nurkic's October tag says recovery, which the season simulator reads as
        # never playing. The October note (D-1008-1) set the condition for a risk tier: two outlets show him back. They list
        # 12 games from 2026-11-27 (data/source/nurkic-2026-12-29/). On the real inputs, he and Hunter are the only two moved
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run([sys.executable, os.path.join(HERE, "season_lines.py"), "--date", "2026-10-22", "--out", d],
                               capture_output=True, text=True)
            self.assertIn("SEASON LINES: PASS", p.stdout, p.stdout + p.stderr)
            now = {r["player"]: r for r in pool(d)}
            with open(S.DECK_CSV, encoding="utf-8") as f:
                snap = {r["player"]: r for r in csv.DictReader(f)}
            him = "Jusuf Nurkic"
            self.assertEqual(co_gm.arena.weekly_availability(snap[him]), 0.0)                       # the frozen snapshot is not edited
            self.assertEqual((S.note_tag(now[him]["note"]), co_gm.arena.weekly_tier(now[him])), ("inj-foot-risk", "risk"))
            self.assertEqual(co_gm.arena.weekly_availability(now[him]), co_gm.arena.WEEKLY_TIERS["risk"])
            self.assertIn("re-evaluated in four weeks", now[him]["note"])                           # October's prose stays


class NotesOf20261229(unittest.TestCase):
    """D-FC-1 (owner 2026-12-29, "1": fix plus warning): October notes that no longer hold. Known answers on the real inputs."""
    BACK = {"Donte DiVincenzo": "risk", "Max Strus": "risk", "Cam Thomas": "healthy"}      # playing, noted as never playing
    UNSIGNED = ["Bruce Brown", "Jeremy Sochan", "John Konchar", "Ochai Agbaji", "Tony Bradley"]   # on no NBA roster, counted on

    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()
        p = subprocess.run([sys.executable, os.path.join(HERE, "season_lines.py"), "--date", "2026-10-22", "--out", cls.d],
                           capture_output=True, text=True)
        assert "SEASON LINES: PASS" in p.stdout, p.stdout + p.stderr
        cls.now = {r["player"]: r for r in pool(cls.d)}
        with open(S.DECK_CSV, encoding="utf-8") as f:
            cls.snap = {r["player"]: r for r in csv.DictReader(f)}
        rd = lambda path: {r["name"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}
        cls.kit, cls.pre = rd(os.path.join(cls.d, "projections_season.csv")), rd(S.KIT_CSV)

    def test_who_plays_and_who_is_unsigned_reads_right(self):
        tier = co_gm.arena.weekly_tier
        for n, want in self.BACK.items():
            self.assertEqual((co_gm.hoops.availability(self.snap[n]), tier(self.now[n])), (0.0, want), n)
        for n in self.UNSIGNED:
            self.assertEqual((tier(self.snap[n]), tier(self.now[n]), self.now[n]["team"]), ("healthy", "out", "FA"), n)
        moved = sorted(n for n in self.snap if S.note_tag(self.snap[n]["note"]) != S.note_tag(self.now[n]["note"]))
        self.assertEqual(moved, sorted(["De'Andre Hunter", "Jusuf Nurkic", *self.BACK, *self.UNSIGNED]))

    def test_the_board_prices_a_player_an_override_brings_back(self):
        # the Board has its own marker for "never plays": 25 games or fewer (rank_engine.EXCLUSION_GP). Kit #362's first
        # version moved Nurkic in the title odds only. He takes the middle games count of the group he joins
        kept, held = (sorted(r["name"] for r in x) for x in RE.exclude_held(RE.load(os.path.join(self.d, "projections_season.csv"))))
        self.assertEqual({n: self.kit[n]["gp"] for n in ("Jusuf Nurkic", *self.BACK)},
                         {"Jusuf Nurkic": "60", "Donte DiVincenzo": "60", "Max Strus": "60", "Cam Thomas": "68"})
        for n in ("Jusuf Nurkic", *self.BACK):
            self.assertIn(n, kept)
        for n in ("Bruce Brown", "Jeremy Sochan", "John Konchar", "Tony Bradley", "Jimmy Butler", "Dereck Lively"):
            self.assertIn(n, held)
        others = [n for n in self.pre if self.pre[n]["gp"] != self.kit[n]["gp"]]
        self.assertEqual(sorted(others), sorted(["Jusuf Nurkic", *self.BACK]))

    def test_every_new_row_rests_on_two_outlets(self):
        src = os.path.join(S.KIT, "data", "source", "notes-clubs-2026-12-29")
        rd = lambda n: open(os.path.join(src, n), "rb").read()
        ev, man = json.loads(rd("evidence.json")), json.loads(rd("manifest.json"))
        self.assertEqual(man["file"]["evidence.json"]["sha256"], hashlib.sha256(rd("evidence.json")).hexdigest())
        rows = [r for r in csv.DictReader(open(S.OVERRIDES, encoding="utf-8")) if "notes-clubs-2026-12-29" in r["receipt"]]
        self.assertEqual(sorted(r["player"] for r in rows), sorted([*self.BACK, *self.UNSIGNED]))
        on = {n: c for c, names in ev["espn_rosters"].items() for n in names}
        self.assertEqual((len(ev["espn_rosters"]), len(on)), (30, 529))
        for n in self.BACK:                     # both game logs list the same games, points and all, and he is off the injury feed
            e, b = ev["game_logs"][n]["espn"], ev["game_logs"][n]["bref"]
            self.assertEqual([(len(e), [g[3] for g in e])], [(len(b), [g[3] for g in b])], n)
            self.assertIsNone(ev["espn_injury_feed"]["listed"][n]); self.assertGreater(len(b), 1)
        for n in self.UNSIGNED:                 # ESPN lists him as a free agent on no roster; Basketball-Reference's last item is a waiver
            self.assertEqual(ev["espn_athlete_status"][n], dict(status="Free Agent", active=False)); self.assertNotIn(n, on)
            self.assertIn(f"waived {n}.", ev["bref_transactions"][n][0][1])
        for r in TU.overrides():                # a club: ESPN's roster and the club of his latest box score, or neither
            n, to = r["player"], r["to"]
            self.assertEqual(on.get(n, "FA"), to, n)
            if to != "FA":
                self.assertEqual(ev["box_scores"]["players"][n]["club"], to, n)


class GamesCount(unittest.TestCase):
    """The Board's games count follows an override out of the never-plays group, and nothing else."""
    def run_lines(self, d, tag_from, tag_to, gp="15"):
        kf = list(KIT_ROW)
        kit, deck, ov = (os.path.join(d, n) for n in ("kit.csv", "deck.csv", "overrides.csv"))
        peers = [("Risk One", "58", "inj-knee-risk"), ("Risk Two", "62", "inj-hip-risk (x)"), ("Risk Three", "70", "inj-toe-risk"),
                 ("Fit One", "71", ""), ("Out One", "20", "knee-recovery")]
        write(kit, [dict(KIT_ROW, gp=gp)] + [dict(KIT_ROW, name=n, gp=g) for n, g, _ in peers], kf)
        write(deck, [dict(DECK_ROW, note=f"{tag_from} (x)")] + [dict(DECK_ROW, player=n, note=t) for n, _, t in peers], list(DECK_ROW))
        write(ov, [dict(OVERRIDE, tag_from=tag_from, tag_to=tag_to)], list(OVERRIDE))
        rec = S.run(date="2026-10-22", actuals=[], kit_csv=kit, deck_csv=deck, out_dir=d, overrides_csv=ov)
        rows = {r["name"]: r["gp"] for r in csv.DictReader(open(os.path.join(d, "projections_season.csv"), encoding="utf-8"))}
        self.assertEqual({n: rows[n] for n, _, _ in peers}, {n: g for n, g, _ in peers})
        return rows["Test Wing"], rec["board_games"]

    def test_back_from_never_playing_takes_the_middle_count_of_his_new_group(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_lines(d, "foot-recovery", "inj-foot-risk"), ("62", [dict(player="Test Wing", gp_from="15", gp_to="62", peers=3)]))
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_lines(d, "out-unsigned", "tag-cleared")[0], "71")

    def test_a_move_inside_the_playing_groups_keeps_his_own_count(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_lines(d, "inj-eye-risk", "tag-cleared", gp="66"), ("66", []))

    def test_no_peer_in_his_new_group_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError, "Test Wing.*games"):
                self.run_lines(d, "foot-recovery", "inj-foot-mild")


if __name__ == "__main__":
    unittest.main(verbosity=2)

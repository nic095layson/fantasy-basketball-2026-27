#!/usr/bin/env python3
"""Red-first tests for scripts/redteam/avail_consistency.py (attack A-12; owner 2026-12-14: "Queta has a game today
- though -. Why are you saying OUT?" and "Fix the Queta fallback and conduct red team tests to ensure Tool
Integrity"). The checker is validated on known answers before its verdict on real decks is read (rule 9 of
adversarial-verify: a detector is checked on a known case first): a deck built by the fixed engine reads clean, and
each kind of contradiction, planted in that deck's embedded data, is caught.

    python3 -m unittest test_redteam_avail      (from scripts/; renders in a headless browser)
"""
import copy
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "redteam"))
import season_deck as SD  # noqa: E402
import test_season_deck as TSD  # noqa: E402
import avail_consistency as AC  # noqa: E402

DATA_RE = re.compile(r'(<script[^>]*id="deck-data"[^>]*>)(.*?)(</script>)', re.S)
DATE = "2026-10-21"


class A12(unittest.TestCase):
    """A records-branch-shaped tree: report/season/deck_<date>_pm.html beside data/status/status_<date>_pm.json."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = TSD.fixtures(self.d)
        self._refresh = SD.afternoon_lineup_refresh
        SD.afternoon_lineup_refresh = lambda date, briefs_dir=None: (None, "not run in this test")
        self.root = os.path.join(self.d, "root")
        os.makedirs(os.path.join(self.root, "report", "season")); os.makedirs(os.path.join(self.root, "data", "status"))
        self.deck = os.path.join(self.root, "report", "season", f"deck_{DATE}_pm.html")
        self.sfile = os.path.join(self.root, "data", "status", f"status_{DATE}_pm.json")

    def tearDown(self):
        SD.afternoon_lineup_refresh = self._refresh
        shutil.rmtree(self.d, ignore_errors=True)

    def build(self, today=None, status_rows=None, replacements=None):
        """The stale-morning case of 12-14: both players O 0.0 in the 5 AM brief, absent from the 3 PM status file."""
        b = json.load(open(self.fx["brief"]))
        b["today"] = today if today is not None else [["Alpha Man", "DEN", "@ LAL", "O", 0.0, 3],
                                                      ["Bench Guy", "DAL", "vs BOS", "O", 0.0, 3]]
        json.dump(b, open(self.fx["brief"], "w"))
        st = json.load(open(self.fx["status"])); st["rows"] = status_rows or []
        json.dump(st, open(self.fx["status"], "w"))
        wm = TSD.week_matchup_record(); wm["phase"] = "pm"
        wm["lineup_today"] = dict(date=DATE, games_today=True, moves=[], slots={"Alpha Man": "PG", "Bench Guy": "BN"},
                                  replacements=replacements if replacements is not None else
                                  {"Alpha Man": dict(slot="PG", candidates=[dict(player="Bench Guy", d_exp=-0.036, cats={})])})
        p_wm = os.path.join(self.d, "wm_pm.json"); json.dump(wm, open(p_wm, "w"))
        html, data, _ = SD.build(dict(self.fx, week_matchup=p_wm), date=DATE, phase="pm")
        open(self.deck, "w", encoding="utf-8").write(html)
        shutil.copy(self.fx["status"], self.sfile)
        return data

    def plant(self, fn):
        """Change the deck's embedded data the way a defect would, and write the page back."""
        html = open(self.deck, encoding="utf-8").read()
        m = DATA_RE.search(html); D = json.loads(m.group(2)); fn(D)
        payload = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        open(self.deck, "w", encoding="utf-8").write(html[:m.start(2)] + payload + html[m.end(2):])

    def run_check(self):
        return AC.check_deck(self.deck, self.root)

    @staticmethod
    def row(name, code, av, slot="PG"):
        return dict(player=name, fantasy_team="MY TEAM", seat=10, slot=slot, yahoo_status=code, tier="out",
                    availability=av, receipts=[dict(source="Yahoo", captured=DATE, text=f"{code} beside {name}")])

    def test_a_deck_that_reads_its_own_status_file_has_no_contradiction(self):
        self.build()
        r = self.run_check()
        self.assertEqual(r["contradictions"], 0, r)
        self.assertEqual(r["checked"]["table_rows"], 2)
        self.assertIs(r["E"], True)

    def test_the_mornings_value_shown_for_a_player_the_status_file_does_not_list_is_caught(self):
        self.build(replacements={})
        self.plant(lambda D: D["avail_now"].update({"Bench Guy": dict(code="O", availability=0.0)}))
        r = self.run_check()
        self.assertEqual([x["player"] for x in r["T"]], ["Bench Guy"])
        self.assertEqual([(x["player"], x["kind"]) for x in r["B"]], [("Bench Guy", "false_out")])

    def test_an_out_today_card_for_a_player_who_can_play_is_caught(self):
        self.build()
        self.plant(lambda D: D.__setitem__("out_today", [dict(player="Alpha Man", slot="PG", availability=0.0)]))
        r = self.run_check()
        self.assertEqual([(x["player"], x["kind"]) for x in r["O"]], [("Alpha Man", "false_out")])

    def test_a_starter_the_status_file_calls_out_with_no_out_today_card_is_caught(self):
        self.build(status_rows=[self.row("Alpha Man", "O", 0.0)])
        self.plant(lambda D: D.__setitem__("out_today", []))
        r = self.run_check()
        self.assertEqual([(x["player"], x["kind"]) for x in r["O"]], [("Alpha Man", "missing_out")])

    def test_a_swap_that_starts_a_player_the_status_file_calls_out_is_caught(self):
        self.build()
        out_row = self.row("Bench Guy", "O", 0.0, slot="BN")
        self.plant(lambda D: D["status"]["rows"].append(out_row))
        st = json.load(open(self.sfile)); st["rows"].append(out_row); json.dump(st, open(self.sfile, "w"))
        r = self.run_check()
        self.assertIs(r["E"], True)
        self.assertIn("Bench Guy", [x["player"] for x in r["S"]])

    def test_a_card_that_shows_no_swap_when_the_status_file_allows_one_is_caught(self):
        self.build()
        self.plant(lambda D: D.__setitem__("swap_keep", None))
        r = self.run_check()
        self.assertEqual(len(r["M"]), 1)
        self.assertEqual(r["M"][0]["best_allowed"], ["Bench Guy", "Alpha Man", -0.036])
        self.assertIsNone(r["M"][0]["best_shown"])
        self.assertEqual(r["B"], [])                      # "fits no open slot" is the true reason here

    def test_fits_no_open_slot_for_a_player_the_status_file_calls_out_is_caught(self):
        out_row = self.row("Bench Guy", "O", 0.0, slot="BN")
        self.build(status_rows=[out_row], replacements={})
        self.plant(lambda D: D["avail_now"].update({"Bench Guy": dict(code=None, availability=1.0)}))
        r = self.run_check()
        self.assertEqual([(x["player"], x["kind"]) for x in r["B"]], [("Bench Guy", "missing_out")])

    def test_an_embedded_status_that_differs_from_the_file_on_disk_is_caught(self):
        self.build()
        st = json.load(open(self.sfile)); st["rows"].append(self.row("Someone Else", "O", 0.0))
        json.dump(st, open(self.sfile, "w"))
        r = self.run_check()
        self.assertIs(r["E"], False)
        self.assertEqual(r["contradictions"], 1)

    def test_the_status_file_is_read_as_the_page_was_published_not_as_later_overwritten(self):
        # before 2026-10-29 (audit F3) the afternoon check rewrote status_<date>.json after the morning page was
        # published; the 10-23 to 10-28 morning pages embed the morning file, which the page's own commit holds
        import subprocess
        self.build()
        g = lambda *a: subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=self.root,
                                      check=True, capture_output=True)
        g("init", "-q"); g("add", "-A"); g("commit", "-q", "-m", "page and its status")
        st = json.load(open(self.sfile)); st["rows"].append(self.row("Someone Else", "O", 0.0))
        json.dump(st, open(self.sfile, "w")); g("commit", "-q", "-am", "a later run rewrites the status file")
        r = self.run_check()
        self.assertIs(r["E"], True)
        self.assertTrue(r["E_source"].startswith("file at the page's commit"))
        self.assertEqual(r["contradictions"], 0)

    def test_a_page_that_predates_the_start_sit_card_is_not_judged_on_swaps(self):
        self.build()
        self.plant(lambda D: (D.pop("swap_grid"), D.pop("swap_keep")))
        r = self.run_check()
        self.assertEqual(r["M"], [])
        self.assertIsNone(r["checked"]["swaps"])
        self.assertEqual(r["contradictions"], 0)

    def test_a_page_that_predates_the_out_today_card_is_not_judged_on_it(self):
        self.build(status_rows=[self.row("Alpha Man", "O", 0.0)])
        self.plant(lambda D: D.pop("out_today"))
        r = self.run_check()
        self.assertEqual(r["O"], [])
        self.assertIsNone(r["checked"]["out_today"])

    def test_a_player_gone_since_the_morning_is_skipped_and_counted_not_checked(self):
        self.build(today=[["Alpha Man", "DEN", "@ LAL", None, 1.0, 3], ["Bench Guy", "DAL", "vs BOS", None, 1.0, 3],
                          ["Gone Guy", "LAL", "vs DEN", "O", 0.0, 3]])
        r = self.run_check()
        self.assertEqual(r["checked"]["skipped_gone"], 1)
        self.assertEqual(r["checked"]["table_rows"], 2)
        self.assertEqual(r["T"], [])

    def test_reading_no_table_row_on_any_deck_is_a_checker_failure_not_a_pass(self):
        # D-HO-1 (2026-12-15): the 3 PM table lists the 3 PM roster, so an empty table needs every one of the owner's
        # players in an IL slot as well as an empty brief
        lg = json.load(open(self.fx["league_state"]))
        for p in lg["teams"][0]["players"]: p["slot"] = "IL"
        json.dump(lg, open(self.fx["league_state"], "w"))
        self.build(today=[])
        with self.assertRaises(SystemExit) as cm:
            AC.main(["--root", self.root, "--decks", "report/season/deck_*_pm.html",
                     "--out", os.path.join(self.d, "rec.json")])
        self.assertIn("checker", str(cm.exception))


if __name__ == "__main__":
    unittest.main()

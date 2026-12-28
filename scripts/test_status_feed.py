#!/usr/bin/env python3
"""Red-first tests for scripts/status_feed.py (Session 1 item 4; plan §4 A3).

The gate the plan asks for: a Q/O-flagged row at availability 1.00 with no receipt fails
the build (Durant and Bridges sat Q on draft night with nothing reading it).

    python3 scripts/test_status_feed.py
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import status_feed as SF  # noqa: E402

RECEIPT = {"source": "yahoo rosters page", "file": "x.pdf", "captured": "2026-10-15", "text": "Q"}


class Tiers(unittest.TestCase):
    def test_letters_map_to_the_stated_tiers(self):
        self.assertEqual(SF.tier(None), ("healthy", 1.00))
        self.assertEqual(SF.tier("Q"), ("questionable", 0.50))
        self.assertEqual(SF.tier("O"), ("out", 0.00))

    def test_unknown_letter_is_refused_not_guessed(self):
        with self.assertRaises(ValueError):
            SF.tier("GTD?")


class Gate(unittest.TestCase):
    def row(self, status, avail, receipts):
        return {"player": "Kevin Durant", "yahoo_status": status, "availability": avail, "receipts": receipts}

    def test_flagged_row_at_full_availability_without_receipt_fails(self):
        problems = SF.check([self.row("Q", 1.00, [])])
        self.assertTrue(problems and "Kevin Durant" in problems[0], problems)

    def test_flagged_row_at_full_availability_with_receipt_passes(self):
        # an owner override back to 1.00 is allowed when it carries its dated receipt
        self.assertEqual(SF.check([self.row("Q", 1.00, [RECEIPT])]), [])

    def test_flagged_row_discounted_needs_a_receipt_too(self):
        self.assertTrue(SF.check([self.row("O", 0.00, [])]))

    def test_receipt_must_carry_a_date(self):
        self.assertTrue(SF.check([self.row("Q", 0.50, [{"source": "yahoo", "text": "Q"}])]))

    def test_build_records_the_owners_flagged_players_first(self):
        state = {"as_of": "2026-10-15", "sources": {"pdf": {"file": "p.pdf", "sha256": "ab" * 32}},
                 "teams": [{"seat": 10, "name": "Me", "players": [
                     {"player": "Tyrese Haliburton", "status": None, "slot": "PG"},
                     {"player": "Kevin Durant", "status": "Q", "slot": "SG"}]},
                     {"seat": 1, "name": "Other", "players": [{"player": "Nikola Jokic", "status": "Q", "slot": "C"}]}]}
        rows = SF.build(state, espn=None, espn_attempt={"ok": False, "detail": "denied"})
        self.assertEqual(rows[0]["player"], "Kevin Durant")
        self.assertEqual(rows[0]["availability"], 0.50)
        self.assertEqual(rows[0]["receipts"][0]["captured"], "2026-10-15")
        self.assertEqual(SF.check(rows), [])


class Floor(unittest.TestCase):
    """D-HO-2 (owner 2026-12-15, "Fail under 10 rows"): a file with fewer than 10 rows fails the gate. A pull that lost
    the status field reads every player healthy; the 104 files on season/daily (10-15 to 12-14) hold 16 to 53 rows."""
    def rows(self, n):
        return [{"player": f"P{i}", "yahoo_status": "Q", "availability": 0.5, "receipts": [RECEIPT]} for i in range(n)]

    def test_nine_rows_fail(self):
        problems = SF.gate(self.rows(9))
        self.assertTrue(problems and "9 row" in problems[0], problems)

    def test_no_rows_fail(self):
        self.assertTrue(SF.gate([]))

    def test_ten_dated_rows_pass(self):
        self.assertEqual(SF.gate(self.rows(10)), [])

    def test_the_floor_keeps_the_receipt_check(self):
        rows = self.rows(10); rows[0]["receipts"] = []
        self.assertEqual(len(SF.gate(rows)), 1)

    def test_the_floor_is_ten(self):
        self.assertEqual(SF.MIN_ROWS, 10)


class Probable(unittest.TestCase):
    """2026-10-19: Yahoo's P (probable) letter appeared on the owner's rosters paste (Stephen Curry); tiered 0.75 as
    a stated default (D-IS-6), between Q (0.50) and healthy (1.00). An unknown letter still refuses."""
    def test_p_is_tiered_and_unknown_still_refuses(self):
        self.assertEqual(SF.tier("P"), ("probable", 0.75))
        with self.assertRaises(ValueError):
            SF.tier("ZZ")


class NotActive(unittest.TestCase):
    """2026-10-20: Yahoo's NA (not active) letter appeared on the owner's rosters paste (Kevin Porter Jr.); tiered
    0.00 like O, a stated default (D-IS-7). It is a flagged letter, so the dated-receipt check covers it."""
    def test_na_is_tiered_out_and_needs_a_dated_receipt(self):
        self.assertEqual(SF.tier("NA"), ("not active", 0.00))
        self.assertEqual(len(SF.check([{"player": "X", "yahoo_status": "NA", "availability": 0.0, "receipts": []}])), 1)


class Doubtful(unittest.TestCase):
    """2026-10-21: Yahoo's D letter appeared on the Flaim available-player list (Isaiah Stewart); the owner: "Stewart's
    'D' means 'Doubtful'". Tiered 0.25 as a stated default (D-IS-10), halfway between Q (0.50) and O (0.00), as P (0.75)
    sits above Q. It is a flagged letter, so the dated-receipt check covers it. An unknown letter still refuses."""
    def test_d_is_tiered_doubtful_and_needs_a_dated_receipt(self):
        self.assertEqual(SF.tier("D"), ("doubtful", 0.25))
        self.assertEqual(len(SF.check([{"player": "X", "yahoo_status": "D", "availability": 1.0, "receipts": []}])), 1)
        with self.assertRaises(ValueError):
            SF.tier("ZZ")



class OfsTier(unittest.TestCase):
    """Owner 2026-12-21 (card "OFS = out, 0.0 (Recommended)"): Yahoo's OFS tag (out for season; Goga Bitadze on the
    MAXEY roster) halted LEAGUE LIVE three runs running on the unknown-letter guard. Tiered out at 0.00 like O and NA,
    D-IS-11. It is a flagged letter, so the dated-receipt check covers it. An unknown letter still refuses."""
    def test_ofs_is_tiered_out_and_needs_a_dated_receipt(self):
        self.assertEqual(SF.tier("OFS"), ("out for season", 0.00))
        self.assertEqual(len(SF.check([{"player": "X", "yahoo_status": "OFS", "availability": 1.0, "receipts": []}])), 1)
        with self.assertRaises(ValueError):
            SF.tier("ZZ")

class FlaimReceipts(unittest.TestCase):
    """Owner 2026-10-21 ("Build A, B, C, D"): when the rosters came from Flaim, every flagged player's receipt names
    the Yahoo read through Flaim and the pinned pull, with its sha256 — not an owner upload that never happened."""
    def test_a_flaim_state_receipts_name_flaim_and_the_pull(self):
        state = {"as_of": "2026-10-21", "sources": {"flaim": {"pull_file": "data/source/flaim/pull_2026-10-21.json",
                                                              "pull_sha256": "cd" * 32}},
                 "teams": [{"name": "MAXEY-MUM OVERDRIVE", "seat": 11, "players": [
                     {"player": "Kevin Porter Jr.", "slot": "PG", "status": "NA"}]}]}
        rows = SF.build(state)
        r = rows[0]["receipts"][0]
        self.assertIn("Flaim", r["source"])
        self.assertEqual((r["file"], r["sha256"], r["captured"]), ("data/source/flaim/pull_2026-10-21.json", "cd" * 32, "2026-10-21"))
        self.assertEqual(rows[0]["availability"], 0.0)
        self.assertEqual(SF.check(rows), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)


class LedgerRow(unittest.TestCase):
    """Owner 2026-10-23 (D5): a standalone `status_feed.py --check` appends one ledger row."""
    def test_check_appends_a_row_when_run_alone_and_none_under_the_morning(self):
        import json, subprocess, tempfile
        d = tempfile.mkdtemp(); st = os.path.join(d, "status_2026-10-23.json"); led = os.path.join(d, "ledger.jsonl")
        with open(st, "w") as f:
            # D-HO-2 (2026-12-15): an empty file now fails the floor; the ledger row is tested on a passing file
            json.dump({"date": "2026-10-23", "rows": [{"player": f"P{i}", "yahoo_status": "Q", "availability": 0.5,
                                                         "receipts": [RECEIPT]} for i in range(10)]}, f)
        env = {k: v for k, v in os.environ.items() if k != "KIT_LEDGER_PARENT"}
        p = subprocess.run([sys.executable, SF.__file__, "--check", st, "--ledger", led], capture_output=True, text=True, env=env)
        self.assertIn("STATUS GATE: PASS", p.stdout)
        rows = [json.loads(l) for l in open(led)]
        self.assertEqual([(r["name"], r["verdict"]) for r in rows], [("status_feed --check", "PASS")])
        env["KIT_LEDGER_PARENT"] = "morning"
        subprocess.run([sys.executable, SF.__file__, "--check", st, "--ledger", led], capture_output=True, text=True, env=env)
        self.assertEqual(len(open(led).read().splitlines()), 1)


class AfternoonNames(unittest.TestCase):
    """Owner 2026-10-29 (audit F3): the 3 PM run writes its own status files, so the morning's stay as the morning
    deck record hashed them."""
    def test_morning_and_afternoon_write_different_files(self):
        am = SF.outputs("/d", "2026-10-29", "am")
        pm = SF.outputs("/d", "2026-10-29", "pm")
        self.assertEqual(am, (os.path.join("/d", "status_2026-10-29.json"), os.path.join("/d", "espn_injuries_2026-10-29.json")))
        self.assertEqual(pm, (os.path.join("/d", "status_2026-10-29_pm.json"), os.path.join("/d", "espn_injuries_2026-10-29_pm.json")))

    def test_the_afternoon_pins_todays_tip_times_in_the_pools_team_codes(self):
        # owner 2026-12-28 ("1", started games on the 3 PM page): on 9 of the 51 afternoons since November 1 the page
        # offered a same-day pickup whose own game had already tipped; nothing the 3 PM run read held a tip time
        import tempfile
        d = tempfile.mkdtemp()
        comp = lambda a, h: [{"competitors": [{"homeAway": "home", "team": {"abbreviation": h}}, {"homeAway": "away", "team": {"abbreviation": a}}]}]
        sb = {"events": [{"id": "1", "date": "2026-12-27T20:00Z", "status": {"type": {"state": "in", "name": "STATUS_IN_PROGRESS"}}, "competitions": comp("NO", "GS")},
                         {"id": "2", "date": "2026-12-28T00:30Z", "status": {"type": {"state": "pre", "name": "STATUS_SCHEDULED"}}, "competitions": comp("UTAH", "WSH")}]}
        line = SF.pin_tips(d, "2026-12-27", fetch=lambda url: sb)
        self.assertIn("2 games", line)
        rec = json.load(open(os.path.join(d, "tips_2026-12-27_pm.json")))
        self.assertEqual(rec["games"], [dict(away="NOP", home="GSW", tip_utc="2026-12-27T20:00Z", state="in", status="STATUS_IN_PROGRESS"),
                                        dict(away="UTA", home="WAS", tip_utc="2026-12-28T00:30Z", state="pre", status="STATUS_SCHEDULED")])
        self.assertIn("dates=20261227", rec["url"]); self.assertRegex(rec["fetched"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")

    def test_a_scoreboard_that_cannot_be_read_writes_no_file_and_says_so(self):
        import tempfile
        def down(url):
            raise OSError("proxy refused")
        d = tempfile.mkdtemp()
        line = SF.pin_tips(d, "2026-12-27", fetch=down)
        self.assertIn("NOT READ", line); self.assertIn("proxy refused", line)
        self.assertEqual(os.listdir(d), [])

    def test_the_help_lists_the_phase(self):
        import subprocess
        p = subprocess.run([sys.executable, SF.__file__, "--help"], capture_output=True, text=True)
        self.assertIn("--phase", p.stdout)

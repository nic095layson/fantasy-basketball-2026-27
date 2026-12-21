#!/usr/bin/env python3
"""Red-first tests for scripts/gates.py (plan 2026-10-15 §4 D3; RULES.md rule 7).

The runner must refuse what a terminal glance accepts: a gate that exits 0 with no
PASS line (the 10/15 empty-log near-miss), a gate that prints PASS and exits 1, and a
gates.json whose recorded inputs no longer match the files on disk.

    python3 scripts/test_gates_runner.py
"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gates as G  # noqa: E402

PY = sys.executable


def gate(name, code, pass_re="GATE: PASS"):
    return {"name": name, "cmd": [PY, "-c", code], "cwd": ".", "pass_re": pass_re}


OK = gate("ok", "print('GATE: PASS — fine')")
EMPTY = gate("empty", "pass")                                  # exit 0, no output
LIAR = gate("liar", "print('GATE: PASS'); raise SystemExit(1)")  # PASS text, exit 1
FAIL = gate("fail", "print('GATE: FAIL'); raise SystemExit(1)")


class RunGate(unittest.TestCase):
    def test_pass_needs_exit0_and_pass_line(self):
        r = G.run_gate(OK)
        self.assertEqual((r["exit"], r["verdict"]), (0, "PASS"))
        self.assertIn("GATE: PASS", r["pass_line"])

    def test_exit0_with_empty_log_is_fail(self):
        r = G.run_gate(EMPTY)
        self.assertEqual(r["exit"], 0)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertEqual(r["pass_line"], "")

    def test_pass_text_with_nonzero_exit_is_fail(self):
        self.assertEqual(G.run_gate(LIAR)["verdict"], "FAIL")

    def test_overall_verdict_fails_if_any_gate_fails(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(G.run_all([OK, OK], inputs=[], root=d)["verdict"], "PASS")
            self.assertEqual(G.run_all([OK, FAIL], inputs=[], root=d)["verdict"], "FAIL")
            self.assertEqual(G.run_all([], inputs=[], root=d)["verdict"], "FAIL")


class Verify(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.inp = os.path.join(self.d, "report.md")
        with open(self.inp, "w") as f:
            f.write("report v1\n")
        self.out = os.path.join(self.d, "gates.json")

    def write(self, specs):
        rec = G.run_all(specs, inputs=[self.inp], root=self.d)
        with open(self.out, "w") as f:
            json.dump(rec, f)
        return rec

    def test_fresh_pass_record_verifies(self):
        self.write([OK])
        ok, problems = G.verify(self.out, root=self.d)
        self.assertTrue(ok, problems)

    def test_changed_input_is_refused(self):
        self.write([OK])
        with open(self.inp, "a") as f:
            f.write("edited after the gates ran\n")
        ok, problems = G.verify(self.out, root=self.d)
        self.assertFalse(ok)
        self.assertTrue(any("report.md" in p for p in problems), problems)

    def test_missing_record_is_refused(self):
        ok, _ = G.verify(self.out, root=self.d)
        self.assertFalse(ok)

    def test_failing_record_is_refused(self):
        self.write([OK, EMPTY])
        ok, problems = G.verify(self.out, root=self.d)
        self.assertFalse(ok)
        self.assertTrue(any("empty" in p for p in problems), problems)

    def test_verify_refuses_a_record_that_does_not_cover_the_named_report(self):
        # 2026-10-15 (item 5): a failed chain left item 2's gates.json in place and --verify passed it
        self.write([OK])
        other = os.path.join(self.d, "other-report.md")
        open(other, "w").write("a different report\n")
        ok, problems = G.verify(self.out, root=self.d, report=other)
        self.assertFalse(ok)
        self.assertTrue(any("does not cover" in p for p in problems), problems)
        ok, problems = G.verify(self.out, root=self.d, report=self.inp)
        self.assertTrue(ok, problems)

    def test_quote_carries_pass_lines_and_exit_codes(self):
        rec = self.write([OK])
        q = G.quote(rec)
        self.assertIn("GATE: PASS — fine", q)
        self.assertIn("exit 0", q)
        self.assertIn("verdict: PASS", q)


class RedTeam(unittest.TestCase):
    """--redteam SWEEP adds the three standing red-team gates (post-mortem 2026-10-19 D-PM-1)."""
    def test_redteam_gates_are_the_three_checks(self):
        specs = G.redteam_gates("/x/report.md", "/x/sweep.json", "/deck")
        self.assertEqual([s["name"] for s in specs],
                         ["redteam constants", "redteam bands", "redteam attacks"])
        self.assertEqual([s["pass_re"] for s in specs],
                         [r"^CONSTANTS CHECK: PASS", r"^BANDS CHECK: PASS", r"^ATTACKS CHECK: PASS"])
        self.assertTrue(all(s["cwd"] == G.KIT for s in specs))
        bands = specs[1]["cmd"]
        self.assertIn("/x/report.md", bands)
        self.assertIn("/x/sweep.json", bands)

    def test_bands_gate_goes_red_on_a_report_missing_a_fragile_band(self):
        with tempfile.TemporaryDirectory() as d:
            sweep = os.path.join(d, "sweep.json")
            with open(sweep, "w") as f:
                json.dump({"constants": {"arena.TEAM_WEEK_SHOCK": {"tier": "FRAGILE", "variants": [
                    {"label": "no shock", "shift_mean": 3.4}, {"label": "doubled", "shift_mean": -2.3}]}},
                    "fragile": ["arena.TEAM_WEEK_SHOCK"], "engine_commit": "t"}, f)
            bad = os.path.join(d, "bad.md")
            with open(bad, "w") as f:
                f.write("title share 21.4 percent\n")
            good = os.path.join(d, "good.md")
            with open(good, "w") as f:
                f.write("TEAM_WEEK_SHOCK is FRAGILE: +3.4 / -2.3\n")
            self.assertEqual(G.run_gate(G.redteam_gates(bad, sweep, "/deck")[1])["verdict"], "FAIL")
            self.assertEqual(G.run_gate(G.redteam_gates(good, sweep, "/deck")[1])["verdict"], "PASS")



class BandsOnlyWhereATitleShareIsQuoted(unittest.TestCase):
    """Council verdict 2026-11-12: 89 reports carried the FRAGILE sentence, among them reports that quote no title
    share. The bands check's own rule is "a report that quotes a title share must quote every FRAGILE band"; a report
    that quotes none passes and says so."""
    def setUp(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "redteam"))
        import check_bands
        self.B = check_bands
        self.d = tempfile.mkdtemp()
        self.sweep = os.path.join(self.d, "sweep.json")
        json.dump({"fragile": ["arena.weekly_availability"], "constants": {"arena.weekly_availability": {"variants": [
            {"label": "a", "shift_mean": -4.8}, {"label": "b", "shift_mean": 2.9}]}}}, open(self.sweep, "w"))

    def rep(self, text):
        p = os.path.join(self.d, "r.md"); open(p, "w", encoding="utf-8").write(text); return p

    def test_a_report_with_no_title_share_passes_without_the_band(self):
        ok, problems = self.B.check(self.rep("The header was centred. Shooting 35.8% from three.\n"), self.sweep)
        self.assertTrue(ok, problems); self.assertFalse(self.B.quotes_title_share("Shooting 35.8% from three."))

    def test_a_report_quoting_a_title_share_still_owes_the_band(self):
        for text in ("Title odds are 20.2% this morning.\n", "| Headline title odds | 20.2% |\n", "A 25.1% championship share.\n"):
            ok, problems = self.B.check(self.rep(text), self.sweep)
            self.assertFalse(ok, text); self.assertIn("FRAGILE", " ".join(problems))

    def test_a_report_quoting_one_with_the_band_passes(self):
        ok, problems = self.B.check(self.rep("Title odds 20.2%. weekly_availability is FRAGILE: -4.8 (a) / +2.9 (b).\n"), self.sweep)
        self.assertTrue(ok, problems)


class ReportGatesFollowThePoolLine(unittest.TestCase):
    def test_the_deck_receipt_gates_run_unless_the_report_is_exempt(self):
        names = lambda specs: [s["name"] for s in specs]
        full = names(G.report_gates("/x/r.md", "/deck", exempt=False))
        self.assertEqual(len(full), 3); self.assertIn("deck judgment_open_items --check-report", full)
        self.assertEqual(names(G.report_gates("/x/r.md", "/deck", exempt=True)), ["kit check_report"])


class PerBranchRecord(unittest.TestCase):
    """Owner pick 2026-12-18, "Per-branch file" (red-team B1: 20 merge-main-and-rerun-gates commits in six days,
    because every pull request rewrote the one root gates.json). A run writes gates/<branch>/gates.json; two
    branches' records merge without conflict; a detached checkout of a head reads only that head's record."""

    def setUp(self):
        import shutil, subprocess
        self.sp = subprocess
        self.d = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.d, "scripts"))
        here = os.path.dirname(os.path.abspath(__file__))
        for f in ("gates.py", "run_ledger.py"):
            shutil.copy(os.path.join(here, f), os.path.join(self.d, "scripts", f))
        self.git("init", "-q", "-b", "main")
        open(os.path.join(self.d, "input.txt"), "w").write("x\n")
        self.git("add", "-A"); self.git("commit", "-q", "-m", "base")

    def git(self, *args):
        return self.sp.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "commit.gpgsign=false", *args],
                           cwd=self.d, capture_output=True, text=True)

    def gates(self, *args):
        return self.sp.run([PY, os.path.join(self.d, "scripts", "gates.py"), "--no-claims", "--ledger", "", *args],
                           cwd=self.d, capture_output=True, text=True)

    def run_on(self, branch, *extra):
        self.git("checkout", "-q", "-b", branch, "main")
        r = self.gates("--gate", branch.replace("/", "-") + "::kit::^OK::" + PY + " -c \"print('OK')\"", "--input", "input.txt", *extra)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.git("add", "-A"); self.git("commit", "-q", "-m", "gates " + branch)
        return r

    def test_a_run_writes_its_branch_file_not_the_root_one(self):
        self.run_on("claude/one")
        self.assertTrue(os.path.exists(os.path.join(self.d, "gates", "claude", "one", "gates.json")))
        self.assertFalse(os.path.exists(os.path.join(self.d, "gates.json")))

    def test_the_old_habit_of_out_gates_json_lands_in_the_branch_file_too(self):
        self.run_on("claude/habit", "--out", "gates.json")
        self.assertTrue(os.path.exists(os.path.join(self.d, "gates", "claude", "habit", "gates.json")))
        self.assertFalse(os.path.exists(os.path.join(self.d, "gates.json")))

    def test_two_branches_merge_into_main_without_a_conflict(self):
        self.run_on("claude/one"); self.run_on("claude/two")
        self.git("checkout", "-q", "main")
        for b in ("claude/one", "claude/two"):
            m = self.git("merge", "--no-edit", b)
            self.assertEqual(m.returncode, 0, m.stdout + m.stderr)
        self.assertEqual(self.git("diff", "--name-only", "--diff-filter=U").stdout.strip(), "")

    def test_verify_on_the_branch_reads_its_own_record(self):
        self.run_on("claude/one")
        v = self.gates("--verify")
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertIn("gates/claude/one/gates.json is PASS", v.stdout)

    def test_a_detached_head_reads_its_own_record_and_never_another_branchs(self):
        self.run_on("claude/one"); one = self.git("rev-parse", "HEAD").stdout.strip()
        self.run_on("claude/two")
        self.git("checkout", "-q", "main")
        self.git("merge", "--no-edit", "--no-ff", "claude/one"); self.git("merge", "--no-edit", "--no-ff", "claude/two")
        self.git("checkout", "-q", "--detach", one)            # a scheduled task's checkout of #one's head
        v = self.gates("--verify")
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertIn("gates/claude/one/gates.json", v.stdout)
        self.git("checkout", "-q", "--detach", "main")         # main's HEAD is a merge commit: no record is its own
        v2 = self.gates("--verify")
        self.assertEqual(v2.returncode, 1, v2.stdout)

    def test_an_explicit_other_path_is_used_as_given(self):
        out = os.path.join(tempfile.mkdtemp(), "elsewhere.json")
        self.git("checkout", "-q", "-b", "claude/x", "main")
        r = self.gates("--gate", "OK::kit::^OK::" + PY + " -c \"print('OK')\"", "--out", out)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(out))
        self.assertFalse(os.path.exists(os.path.join(self.d, "gates")))


if __name__ == "__main__":
    unittest.main(verbosity=2)

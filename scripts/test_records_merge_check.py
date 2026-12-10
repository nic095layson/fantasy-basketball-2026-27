#!/usr/bin/env python3
"""Red-first tests for scripts/records_merge_check.py (owner pick 2026-12-10, "Add gates.py check"; the 12-07
incident in report/corrections-log.md: a merged PR conflicted with season/daily in report/corrections-log.md, the
afternoon check of 12-07 stopped at its merge step and the 12-08 morning ran late).

The check must PASS only when the head merges into the records branch with no conflict, FAIL naming the files when
it does not, and FAIL (never skip) when the records branch cannot be read.

    python3 scripts/test_records_merge_check.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gates as G  # noqa: E402
import records_merge_check as R  # noqa: E402

PY = sys.executable
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "records_merge_check.py")


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def repo(tmp):
    """A repo with main and a records branch that each appended a row to the same table (the 12-07 shape)."""
    r = os.path.join(tmp, "kit")
    os.makedirs(r)
    git(r, "init", "-q", "-b", "main")
    git(r, "config", "user.email", "t@example.invalid")
    git(r, "config", "user.name", "t")
    with open(os.path.join(r, "log.md"), "w") as f:
        f.write("| date | row |\n| 12-01 | base |\n")
    with open(os.path.join(r, "code.py"), "w") as f:
        f.write("x = 1\n")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "base")
    git(r, "checkout", "-qb", "records")
    with open(os.path.join(r, "log.md"), "a") as f:
        f.write("| 12-05 | records row |\n")
    git(r, "commit", "-qam", "records row")
    git(r, "checkout", "-q", "main")
    return r


def head_branch(r, name, files):
    git(r, "checkout", "-qb", name, "main")
    for path, text in files.items():
        with open(os.path.join(r, path), "a") as f:
            f.write(text)
    git(r, "commit", "-qam", name)
    return git(r, "rev-parse", "HEAD")


class Check(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = repo(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_head_touching_other_files_passes(self):
        head_branch(self.r, "clean", {"code.py": "y = 2\n"})
        ok, line = R.check(self.r, ref="records", fetch=False)
        self.assertTrue(ok, line)
        self.assertTrue(line.startswith("RECORDS MERGE: PASS"), line)

    def test_a_head_appending_to_the_records_table_fails_and_names_the_file(self):
        head_branch(self.r, "conflict", {"log.md": "| 12-06 | session row |\n"})
        ok, line = R.check(self.r, ref="records", fetch=False)
        self.assertFalse(ok, line)
        self.assertTrue(line.startswith("RECORDS MERGE: FAIL"), line)
        self.assertIn("log.md", line)

    def test_a_missing_records_branch_fails_rather_than_skips(self):
        ok, line = R.check(self.r, ref="no-such-branch", fetch=False)
        self.assertFalse(ok, line)
        self.assertTrue(line.startswith("RECORDS MERGE: FAIL"), line)

    def test_the_cli_exits_1_on_a_conflict_and_0_when_clean(self):
        head_branch(self.r, "conflict", {"log.md": "| 12-06 | session row |\n"})
        bad = subprocess.run([PY, SCRIPT, "--ref", "records", "--no-fetch"], cwd=self.r, capture_output=True,
                             text=True)
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        git(self.r, "checkout", "-q", "main")
        good = subprocess.run([PY, SCRIPT, "--ref", "records", "--no-fetch"], cwd=self.r, capture_output=True,
                              text=True)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        self.assertIn("RECORDS MERGE: PASS", good.stdout)


class WiredIntoGates(unittest.TestCase):
    def test_every_report_run_carries_the_records_merge_gate(self):
        specs = G.default_gates()
        names = [s["name"] for s in specs]
        self.assertIn("kit records_merge_check", names)
        spec = specs[names.index("kit records_merge_check")]
        self.assertEqual(spec["pass_re"], r"^RECORDS MERGE: PASS")
        self.assertEqual(spec["cwd"], G.KIT)


if __name__ == "__main__":
    unittest.main()

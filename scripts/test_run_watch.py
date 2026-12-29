#!/usr/bin/env python3
"""Red-first tests for scripts/run_watch.py (owner 2026-11-10, pick "Decision card + watchdog", P4): one line saying
whether the day's morning or afternoon run left its records, for a scheduled check that alerts the owner only on a
miss. The scheduler's own "succeeded" only means the wake was delivered.

    python3 scripts/test_run_watch.py
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_watch as RW  # noqa: E402

D = "2026-11-10"


def reader(files):
    return lambda path: files.get(path)


def morning(verdict="PASS", bad=()):
    steps = [dict(name=n, verdict="PASS") for n in ("preflight", "daily brief", "season deck")]
    steps += [dict(name=n, verdict=v) for n, v in bad]
    return json.dumps(dict(verdict=verdict, steps=steps))


class Morning(unittest.TestCase):
    AM = {f"report/briefs/morning_{D}.json": morning(), f"report/briefs/morning_report_{D}.md": "x",
          f"report/season/deck_{D}.html": "x"}

    def test_a_clean_morning_passes(self):
        v, line = RW.check(D, "am", reader(self.AM))
        self.assertEqual(v, "PASS")
        self.assertEqual(line, f"RUN WATCH: PASS — am {D}: morning PASS, 3 steps, no step failed")

    def test_no_record_alerts_and_names_the_file(self):
        v, line = RW.check(D, "am", reader({}))
        self.assertEqual(v, "ALERT"); self.assertIn(f"no morning record (report/briefs/morning_{D}.json)", line)
        self.assertTrue(line.startswith(f"RUN WATCH: ALERT — am {D}: "))

    def test_a_failed_morning_alerts_with_the_steps(self):
        f = dict(self.AM); f[f"report/briefs/morning_{D}.json"] = morning("FAIL", [("daily brief 2", "FAIL")])
        v, line = RW.check(D, "am", reader(f))
        self.assertEqual(v, "ALERT"); self.assertIn("morning verdict FAIL", line); self.assertIn("daily brief 2", line)

    def test_a_non_fatal_step_failure_alerts_by_name(self):
        f = dict(self.AM); f[f"report/briefs/morning_{D}.json"] = morning("PASS", [("league table", "FAIL (non-fatal)")])
        v, line = RW.check(D, "am", reader(f))
        self.assertEqual(v, "ALERT"); self.assertIn("morning PASS but 1 step failed: league table", line)

    def test_a_missing_deck_or_report_alerts(self):
        for gone, word in ((f"report/season/deck_{D}.html", "no deck"), (f"report/briefs/morning_report_{D}.md", "no morning report")):
            f = dict(self.AM); del f[gone]
            v, line = RW.check(D, "am", reader(f))
            self.assertEqual(v, "ALERT"); self.assertIn(word, line)

    def test_an_unreadable_record_alerts(self):
        f = dict(self.AM); f[f"report/briefs/morning_{D}.json"] = "{not json"
        v, line = RW.check(D, "am", reader(f))
        self.assertEqual(v, "ALERT"); self.assertIn("unreadable", line)


class Afternoon(unittest.TestCase):
    PM = {f"report/briefs/afternoon_report_{D}.md": "x", f"report/season/deck_{D}_pm.html": "x", f"data/status/status_{D}_pm.json": "{}"}

    def test_a_clean_afternoon_passes(self):
        v, line = RW.check(D, "pm", reader(self.PM))
        self.assertEqual((v, line), ("PASS", f"RUN WATCH: PASS — pm {D}: afternoon report, status and deck are in"))

    def test_each_missing_piece_is_named(self):
        v, line = RW.check(D, "pm", reader({f"data/status/status_{D}_pm.json": "{}"}))
        self.assertEqual(v, "ALERT")
        self.assertIn("no afternoon report", line); self.assertIn("no afternoon deck", line); self.assertNotIn("no afternoon status", line)


class Cli(unittest.TestCase):
    def test_a_root_directory_is_read_and_the_exit_code_follows_the_verdict(self):
        import subprocess, tempfile
        d = tempfile.mkdtemp()
        r = subprocess.run([sys.executable, os.path.join(HERE, "run_watch.py"), "--date", D, "--phase", "am", "--root", d],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1); self.assertIn("RUN WATCH: ALERT", r.stdout)
        for p, body in Morning.AM.items():
            os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True)
            open(os.path.join(d, p), "w").write(body)
        r = subprocess.run([sys.executable, os.path.join(HERE, "run_watch.py"), "--date", D, "--phase", "am", "--root", d],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0); self.assertIn("RUN WATCH: PASS", r.stdout)


class MissingDays(unittest.TestCase):
    """Owner 2026-11-11 (audit pick D): a morning that passed can still leave a hole: yesterday's box scores or its
    manager-log day. Checked only when the schedule on record shows games that day."""
    SCHED = "date,yahoo_week,visitor,home,note\n2026-11-09,4,BOS,DET,\n2026-11-07,3,OKC,SAS,\n"
    AM = dict(Morning.AM, **{"report/schedule/games-2026-27.csv": SCHED})

    def test_yesterdays_box_scores_are_required_when_games_were_played(self):
        v, line = RW.check(D, "am", reader(self.AM))
        self.assertEqual(v, "ALERT")
        self.assertIn("no box scores for 2026-11-09", line)
        f = dict(self.AM, **{"data/actuals/2026-11-09.json": "{}"})
        self.assertEqual(RW.check(D, "am", reader(f))[0], "PASS")

    def test_a_day_saved_one_game_short_alerts_with_the_game_and_the_command(self):
        # owner 2026-12-28 ("1", saved games counted against the schedule): the box pull names the game in its own record
        two = self.SCHED + "2026-11-09,4,LAL,DEN,\n"
        rec = dict(games=[dict(season_type=2)], schedule_check=dict(scheduled=2, saved=1, off=[], unlisted=[],
                   missing=[dict(game="LAL at DEN", why="not on ESPN's scoreboard")]))
        f = dict(self.AM, **{"report/schedule/games-2026-27.csv": two, "data/actuals/2026-11-09.json": json.dumps(rec)})
        v, line = RW.check(D, "am", reader(f))
        self.assertEqual(v, "ALERT")
        self.assertIn("box scores for 2026-11-09 hold 1 of 2 scheduled games (missing LAL at DEN)", line)
        self.assertIn("python3 scripts/box_pull.py --date 2026-11-09", line)
        rec["schedule_check"].update(missing=[], off=[dict(game="LAL at DEN", why="STATUS_POSTPONED")])
        f["data/actuals/2026-11-09.json"] = json.dumps(rec)
        self.assertEqual(RW.check(D, "am", reader(f))[0], "PASS")           # a postponed game is no hole

    def test_a_record_without_the_check_is_counted_here(self):
        # a day saved by the code before 2027-01-04 carries no schedule_check: its regular-season games are counted
        two = self.SCHED + "2026-11-09,4,LAL,DEN,\n"
        f = dict(self.AM, **{"report/schedule/games-2026-27.csv": two,
                             "data/actuals/2026-11-09.json": json.dumps(dict(games=[dict(season_type=2), dict(season_type="cup_final")]))})
        v, line = RW.check(D, "am", reader(f))
        self.assertEqual(v, "ALERT"); self.assertIn("hold 1 of 2 scheduled games", line)
        f["data/actuals/2026-11-09.json"] = json.dumps(dict(games=[dict(season_type=2)] * 2))
        self.assertEqual(RW.check(D, "am", reader(f))[0], "PASS")

    def test_an_unreadable_box_file_alerts(self):
        v, line = RW.check(D, "am", reader(dict(self.AM, **{"data/actuals/2026-11-09.json": "{not json"})))
        self.assertEqual(v, "ALERT"); self.assertIn("box scores for 2026-11-09 are unreadable", line)

    def test_the_frozen_manager_log_day_is_not_required(self):
        # owner pick 2026-12-10 ("Quiet step, then watch"): the manager log is frozen (owner 2026-12-08), so a missing
        # manager-log day is no longer a hole; requiring it made every morning a false ALERT
        f = dict(self.AM, **{"data/actuals/2026-11-09.json": "{}"})
        v, line = RW.check(D, "am", reader(f))
        self.assertEqual(v, "PASS", line); self.assertNotIn("manager-log", line)

    def test_a_day_without_games_needs_neither(self):
        v, line = RW.check("2026-11-09", "am", reader({k.replace(D, "2026-11-09"): x for k, x in self.AM.items()}))
        self.assertEqual(v, "PASS", line)        # 2026-11-08 has no game on this schedule

    def test_no_schedule_on_record_checks_nothing_more(self):
        self.assertEqual(RW.check(D, "am", reader(Morning.AM))[0], "PASS")

    def test_a_failed_morning_names_the_resume_command(self):
        f = dict(Morning.AM); f[f"report/briefs/morning_{D}.json"] = morning("FAIL", [("box scores", "FAIL"), ("daily brief", "SKIPPED")])
        v, line = RW.check(D, "am", reader(f))
        self.assertIn("morning.py --date " + D + " --resume", line)
        self.assertNotIn("--resume", RW.check(D, "am", reader(Morning.AM))[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)

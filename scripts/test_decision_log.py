#!/usr/bin/env python3
"""Red-first tests for scripts/decision_log.py and scripts/decision_grade.py (owner 2026-10-31, the decision log,
slice 1): append-only ledgers, the mechanical join of the owner's moves to the kit's recommendations, and a grader
that reads the board's z_adj for the verdict and reports box-score games beside it, never inside it.

    python3 scripts/test_decision_log.py
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decision_log as DL  # noqa: E402
import decision_grade as DG  # noqa: E402

ALIASES = {"Cam Johnson": ["Cameron Johnson"]}


def brief(date, top=None, more=()):
    wt = ([dict(add=top[0], add_team="DEN", drop=top[1], d_ecw=0.02, d_title=top[2], title=16.7, title_by_seed={"2026": 16.8, "2027": 16.6},
                add_status={"code": "O"})] if top else []) + [dict(add=a, drop=d, d_title=t) for a, d, t in more]
    return dict(date=date, seasons=10000, lines="season lines", league_state_as_of=date, title={"2026": 15.6}, waiver_top=wt)


def moves_record(path, date, moves, phase="am"):
    json.dump(dict(date=date, phase=phase, moves=moves), open(path, "w"))


def board(path, date, rows):
    json.dump(dict(date=date, board=[dict(name=n, z_adj=z, gp=70) for n, z in rows]), open(path, "w"))


def actuals(path, date, rows, season_type=2):
    json.dump(dict(date=date, games=[dict(espn_id="g", season_type=season_type)],
                   players=[dict(pool_name=n, team=t, game="g", min=m, dnp=m == 0, pts=p, reb=0, ast=0, stl=0, blk=0,
                                 tov=0, tpm=0, fgm=0, fga=0, ftm=0, fta=0) for n, t, m, p in rows]), open(path, "w"))


class Ledgers(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.recs = os.path.join(self.d, "recommendations.jsonl")

    def test_brief_row_is_the_top_pair_and_a_second_day_is_refused(self):
        row = DL.brief_row(brief("2026-10-30", ("Cameron Johnson", "Collin Gillespie", 1.16), [("Tobias Harris", "Neemias Queta", 0.16)]), [], made_at="t")
        self.assertEqual((row["id"], row["kind"], row["add"], row["drop"], row["basis"]["d_title"]), ("R-2026-10-30-01", "add_drop", "Cameron Johnson", "Collin Gillespie", 1.16))
        self.assertEqual(row["alternatives"], [{"add": "Tobias Harris", "drop": "Neemias Queta", "d_title": 0.16}])
        DL.append(self.recs, [row])
        with self.assertRaises(DL.LogError):
            DL.brief_row(brief("2026-10-30", ("X", "Y", 0.3)), DL.read(self.recs))
        with self.assertRaises(DL.LogError):
            DL.append(self.recs, [row])  # same id
        self.assertEqual(len(DL.read(self.recs)), 1)

    def test_a_brief_with_no_positive_pair_logs_a_hold(self):
        row = DL.brief_row(brief("2026-10-31"), [], made_at="t")
        self.assertEqual((row["kind"], row["add"], row["drop"]), ("hold", None, None))
        row2 = DL.brief_row(brief("2026-11-01", ("A", "B", -0.2)), [], made_at="t")
        self.assertEqual(row2["kind"], "hold")
        self.assertIn("A for B", row2["note"])

    def test_session_row_ids_count_within_the_day_and_a_correction_supersedes(self):
        r1 = DL.session_row([], "2026-10-30", "Cameron Johnson", "Collin Gillespie", 1.15, [{"drop": "Neemias Queta", "d_title": 0.35}], made_at="t")
        r2 = DL.session_row([r1], "2026-10-30", "Cameron Johnson", "Neemias Queta", 0.35, made_at="t", supersedes="S-2026-10-30-01")
        self.assertEqual((r1["id"], r2["id"], r1["source"], r1["kind"]), ("S-2026-10-30-01", "S-2026-10-30-02", "session", "add_drop"))
        sess = os.path.join(self.d, "session.jsonl")
        DL.append(sess, [r1, r2])
        self.assertEqual([r["id"] for r in DL.recommendations(self.recs, sess)], ["S-2026-10-30-02"])

    def test_join_classifies_the_move(self):
        recs = [DL.session_row([], "2026-10-30", "Cameron Johnson", "Collin Gillespie", 1.15, made_at="t")]
        mk = lambda added, dropped, date="2026-10-31": dict(date=date, added=added, dropped=dropped)
        self.assertEqual(DL.join(mk(["Cameron Johnson"], ["Collin Gillespie"]), recs), ("S-2026-10-30-01", "exact"))
        self.assertEqual(DL.join(mk(["Cameron Johnson"], ["Julian Champagnie"]), recs), ("S-2026-10-30-01", "add_match_drop_differs"))
        self.assertEqual(DL.join(mk(["Jalen Smith"], ["Collin Gillespie"]), recs), ("S-2026-10-30-01", "drop_match_add_differs"))
        self.assertEqual(DL.join(mk(["Jalen Smith"], ["Neemias Queta"]), recs), (None, "unrelated"))
        self.assertEqual(DL.join(mk(["Cameron Johnson"], ["Collin Gillespie"], "2026-12-15"), recs), (None, "none"))
        self.assertEqual(DL.join(mk(["Cameron Johnson"], ["Collin Gillespie"], "2026-10-29"), recs), (None, "none"))  # before the advice

    def test_moves_rows_take_seat_10_only_and_skip_what_is_logged(self):
        news = os.path.join(self.d, "news"); os.makedirs(news)
        moves_record(os.path.join(news, "league_moves_2026-10-31.json"), "2026-10-31",
                     [dict(team="Me", seat=10, added=["Cameron Johnson"], dropped=["Julian Champagnie"], to_il=[], from_il=[]),
                      dict(team="Them", seat=1, added=["Aaron Nesmith"], dropped=["Keldon Johnson"], to_il=[], from_il=[])])
        moves_record(os.path.join(news, "league_moves_2026-10-31_pm.json"), "2026-10-31",
                     [dict(team="Me", seat=10, added=[], dropped=[], to_il=["X"], from_il=[])], phase="pm")
        recs = [DL.session_row([], "2026-10-30", "Cameron Johnson", "Collin Gillespie", 1.15, made_at="t")]
        rows = DL.moves_rows(news, [], recs, seen_at="t")
        self.assertEqual([(r["id"], r["phase"], r["match_kind"], r["matches"]) for r in rows],
                         [("M-2026-10-31-01", "am", "add_match_drop_differs", "S-2026-10-30-01"), ("M-2026-10-31-02", "pm", "unrelated", None)])
        self.assertEqual(DL.moves_rows(news, rows, recs, seen_at="t"), [])  # nothing new on a second scan

    def test_a_move_seen_by_the_afternoon_and_the_next_morning_is_one_row(self):
        news = os.path.join(self.d, "news"); os.makedirs(news)
        mv = dict(team="Me", seat=10, added=["Bobby Portis"], dropped=[], to_il=[], from_il=[])
        moves_record(os.path.join(news, "league_moves_2026-10-28_pm.json"), "2026-10-28", [mv], phase="pm")
        moves_record(os.path.join(news, "league_moves_2026-10-29.json"), "2026-10-29", [mv])
        moves_record(os.path.join(news, "league_moves_2026-11-05.json"), "2026-11-05", [mv])  # a week later: a new move
        rows = DL.moves_rows(news, [], [], seen_at="t")
        self.assertEqual([(r["id"], r["phase"]) for r in rows], [("M-2026-10-28-01", "pm"), ("M-2026-11-05-01", "am")])
        self.assertEqual(DL.moves_rows(news, rows, [], seen_at="t"), [])


class Grader(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.boards = os.path.join(self.d, "season"); self.acts = os.path.join(self.d, "actuals")
        os.makedirs(self.boards); os.makedirs(self.acts)
        self.rec = DL.session_row([], "2026-10-30", "Cameron Johnson", "Collin Gillespie", 1.15, made_at="t")
        self.move = dict(id="M-2026-10-31-01", date="2026-10-31", added=["Cameron Johnson"], dropped=["Julian Champagnie"],
                         matches="S-2026-10-30-01", match_kind="add_match_drop_differs")
        board(os.path.join(self.boards, "board_2026-10-30.json"), "2026-10-30", [("Cam Johnson", 1.0), ("Collin Gillespie", -1.4), ("Julian Champagnie", -1.0)])
        board(os.path.join(self.boards, "board_2026-11-28.json"), "2026-11-28", [("Cam Johnson", 2.1), ("Collin Gillespie", -0.9), ("Julian Champagnie", 1.9)])
        import datetime as dt
        for i in range(29):
            d = (dt.date(2026, 10, 31) + dt.timedelta(days=i)).isoformat()
            actuals(os.path.join(self.acts, f"{d}.json"), d, [("Cam Johnson", "DEN", 30, 20), ("Collin Gillespie", "PHX", 20, 8), ("Julian Champagnie", "SAS", 25, 9)])

    def test_window_opens_on_the_move_and_the_verdict_reads_the_end_board(self):
        g = DG.grade(self.rec, [self.move], "2026-11-30", self.boards, self.acts, aliases=ALIASES)
        self.assertEqual(g["window"], ["2026-10-31", "2026-11-28"])
        self.assertEqual(g["inputs"]["board_end"]["date"], "2026-11-28")
        self.assertAlmostEqual(g["kit_gap_end"], 3.0)      # 2.1 - (-0.9)
        self.assertAlmostEqual(g["kit_gap_start"], 2.4)    # 1.0 - (-1.4)
        self.assertEqual(g["verdict"], "KIT RIGHT")
        self.assertAlmostEqual(g["owner_gap_end"], 0.2)    # 2.1 - 1.9
        self.assertAlmostEqual(g["owner_minus_kit"], -2.8)
        self.assertEqual(g["owner_verdict"], "KIT BETTER")
        self.assertEqual(g["values"]["kit_add"]["board_name"], "Cam Johnson")  # the alias resolved
        self.assertTrue(all("sha256" in v for v in g["inputs"].values()))

    def test_games_are_reported_beside_the_verdict_and_never_change_it(self):
        g = DG.grade(self.rec, [self.move], "2026-11-30", self.boards, self.acts, aliases=ALIASES)
        self.assertEqual(g["games"]["kit_add"]["games"], 29)
        self.assertEqual(g["games"]["kit_add"]["totals"]["pts"], 580.0)
        # the drop scores 60 points a night for the whole window: the box totals move, the verdict does not
        for p in os.listdir(self.acts):
            d = p[:10]
            actuals(os.path.join(self.acts, p), d, [("Cam Johnson", "DEN", 30, 2), ("Collin Gillespie", "PHX", 36, 60), ("Julian Champagnie", "SAS", 25, 9)])
        g2 = DG.grade(self.rec, [self.move], "2026-11-30", self.boards, self.acts, aliases=ALIASES)
        self.assertEqual(g2["games"]["kit_drop"]["totals"]["pts"], 1740.0)
        self.assertEqual((g2["verdict"], g2["kit_gap_end"]), (g["verdict"], g["kit_gap_end"]))

    def test_a_player_absent_from_the_first_box_file_is_still_counted(self):
        # the first day of the window lists only one team's game; the add plays from day two
        first = sorted(os.listdir(self.acts))[0]
        actuals(os.path.join(self.acts, first), first[:10], [("Julian Champagnie", "SAS", 25, 9)])
        g = DG.grade(self.rec, [self.move], "2026-11-30", self.boards, self.acts, aliases=ALIASES)
        self.assertEqual((g["games"]["kit_add"]["games"], g["games"]["kit_drop"]["games"]), (28, 28))

    def test_the_cup_final_is_no_game_in_the_window(self):
        # box_pull files it as "cup_final": it counts in no season stat, for the player or for his club (owner 2026-12-29)
        day = "2026-11-10"
        actuals(os.path.join(self.acts, f"{day}.json"), day, [("Cam Johnson", "DEN", 40, 90)], season_type="cup_final")
        g = DG.grade(self.rec, [self.move], "2026-11-30", self.boards, self.acts, aliases=ALIASES)["games"]["kit_add"]
        self.assertEqual((g["games"], g["team_games"], g["totals"]["pts"]), (28, 28, 560.0))

    def test_open_window_and_too_few_games_stay_pending(self):
        g = DG.grade(self.rec, [self.move], "2026-11-10", self.boards, self.acts, aliases=ALIASES)
        self.assertEqual(g["verdict"], "PENDING"); self.assertIn("window open until 2026-11-28", g["note"])
        self.assertEqual(g["inputs"]["board_end"]["date"], "2026-10-30")  # the newest board as of the grading date
        for p in os.listdir(self.acts)[5:]:
            os.remove(os.path.join(self.acts, p))
        g = DG.grade(self.rec, [self.move], "2026-11-30", self.boards, self.acts, aliases=ALIASES)
        self.assertEqual(g["verdict"], "PENDING"); self.assertIn("fewer than 10 games", g["note"])
        self.assertNotIn("owner_verdict", g)

    def test_missing_board_name_and_hold_rows(self):
        rec = DL.session_row([], "2026-10-30", "Nobody Here", "Collin Gillespie", 0.4, made_at="t")
        g = DG.grade(rec, [], "2026-11-30", self.boards, self.acts, aliases=ALIASES)
        self.assertEqual(g["verdict"], "PENDING"); self.assertIn("Nobody Here", g["note"])
        self.assertEqual(g["window"], ["2026-10-30", "2026-11-27"])  # no move: the recommendation date opens it
        hold = DL.brief_row(brief("2026-10-31"), [], made_at="t")
        self.assertEqual(DG.grade(hold, [], "2026-11-30", self.boards, self.acts, aliases=ALIASES)["verdict"], "HOLD")

    def test_verdict_lines(self):
        self.assertEqual([DG.verdict_word(x) for x in (0.51, 0.5, -0.5, -0.51)], ["KIT RIGHT", "TOO CLOSE", "TOO CLOSE", "KIT WRONG"])
        self.assertEqual([DG.owner_word(x) for x in (0.6, 0.0, -0.6)], ["OWNER BETTER", "TOO CLOSE", "KIT BETTER"])

    def test_main_appends_final_rows_once_and_regenerates_the_card(self):
        dd = os.path.join(self.d, "decisions"); os.makedirs(dd); out = os.path.join(self.d, "out")
        DL.append(os.path.join(dd, "session.jsonl"), [self.rec]); DL.append(os.path.join(dd, "moves.jsonl"), [self.move])
        import unittest.mock as um
        with um.patch.object(DG.box_pull, "load_aliases", lambda *a, **k: ALIASES):
            self.assertEqual(DG.main(["--as-of", "2026-11-30", "--dir", dd, "--boards", self.boards, "--actuals", self.acts, "--out", out, "--dry-run"]), 0)
            self.assertFalse(os.path.exists(os.path.join(out, "grades.jsonl")))
            DG.main(["--as-of", "2026-11-30", "--dir", dd, "--boards", self.boards, "--actuals", self.acts, "--out", out])
            DG.main(["--as-of", "2026-12-01", "--dir", dd, "--boards", self.boards, "--actuals", self.acts, "--out", out])
        self.assertEqual(len(DL.read(os.path.join(out, "grades.jsonl"))), 1)  # the same window is not graded twice
        card = open(os.path.join(out, "scorecard.md")).read()
        self.assertIn("| kit vs its own drop | 1 | 1 | 0 | 0 | 0 | 1 | 0 |", card)
        self.assertIn("KIT RIGHT / KIT BETTER", card)



# the two recommendation rows of the 11-08 known answer, copied from data/decisions on season/daily (85556cc)
R_1107 = {"id": "R-2026-11-07-01", "date": "2026-11-07", "source": "brief", "horizon_days": 28, "kind": "add_drop",
          "add": "Tobias Harris", "drop": "Ziaire Williams", "basis": {"d_title": 2.98},
          "alternatives": [{"add": "Julian Champagnie", "drop": "Ziaire Williams", "d_title": 2.49},
                           {"add": "Cameron Johnson", "drop": "Ziaire Williams", "d_title": 2.37}]}
S_1030 = {"id": "S-2026-10-30-01", "date": "2026-10-30", "source": "session", "horizon_days": 28, "kind": "add_drop",
          "add": "Cameron Johnson", "drop": "Collin Gillespie", "basis": {"d_title": 1.15},
          "alternatives": [{"add": "Cameron Johnson", "drop": "Neemias Queta", "d_title": 0.35},
                           {"add": "Cameron Johnson", "drop": "TyTy Washington", "d_title": -0.01},
                           {"add": "Cameron Johnson", "drop": "Bobby Portis", "d_title": -0.25},
                           {"add": "Cameron Johnson", "drop": "Mikal Bridges", "d_title": -0.36},
                           {"add": "Cameron Johnson", "drop": "Julian Champagnie", "d_title": -0.45}]}


class OffBoardPlayer(unittest.TestCase):
    """Owner 2026-11-16 (card: "Grade from box scores"): a player the board does not carry (an auto-row pickup such
    as Mario Hezonja) is scored from his box-score games in the window on the window-end board's own z scale."""

    SCALE = dict(pool_fgp=0.5, pool_ftp=0.8, mean_sd={c: [0.0, 1.0] for c in ("tpm", "pts", "reb", "ast", "stl", "blk", "fg_imp", "ft_imp", "tov")})

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.boards = os.path.join(self.d, "season"); self.acts = os.path.join(self.d, "actuals")
        os.makedirs(self.boards); os.makedirs(self.acts)
        self.rec = DL.session_row([], "2026-11-16", "Off Board", "Collin Gillespie", 0.5, made_at="t")
        b = dict(date="2026-12-14", board=[dict(name="Collin Gillespie", z_adj=-1.0, gp=70)], scale=self.SCALE)
        json.dump(b, open(os.path.join(self.boards, "board_2026-12-14.json"), "w"))
        import datetime as dt
        for i in range(29):
            d = (dt.date(2026, 11, 16) + dt.timedelta(days=i)).isoformat()
            rows = [dict(name="Off Board", pool_name=None, team="CLE", game="g", min=30, dnp=False, pts=10, reb=2, ast=0, stl=0, blk=0, tov=1,
                         tpm=0, fgm=3, fga=6, ftm=0, fta=0),
                    dict(name="Collin Gillespie", pool_name="Collin Gillespie", team="PHX", game="g", min=20, dnp=False, pts=8, reb=0, ast=0,
                         stl=0, blk=0, tov=0, tpm=0, fgm=0, fga=0, ftm=0, fta=0)]
            json.dump(dict(date=d, games=[dict(espn_id="g", season_type=2)], players=rows), open(os.path.join(self.acts, f"{d}.json"), "w"))

    def test_the_off_board_add_is_scored_from_his_box_line_on_the_boards_scale(self):
        g = DG.grade(self.rec, [], "2026-12-15", self.boards, self.acts, aliases={})
        # per game: pts 10, reb 2, tov 1, fg 3/6 at the pool's .500 (impact 0); z = 10 + 2 - 1 = 11; all 29 team games
        # played, so gp 82 and availability 1.0
        self.assertEqual(g["games"]["kit_add"]["games"], 29)        # matched by his box-score name (no pool name)
        self.assertAlmostEqual(g["values"]["kit_add"]["z_adj_end"], 11.0)
        self.assertEqual(g["values"]["kit_add"]["source"], "box scores on the board's scale")
        self.assertAlmostEqual(g["kit_gap_end"], 12.0)
        self.assertEqual(g["verdict"], "KIT RIGHT")

    def test_half_the_team_games_takes_the_boards_availability_factor(self):
        import datetime as dt
        for i in range(0, 29, 2):
            d = (dt.date(2026, 11, 16) + dt.timedelta(days=i)).isoformat()
            f = os.path.join(self.acts, f"{d}.json"); a = json.load(open(f))
            a["players"][0].update(min=0, dnp=True); json.dump(a, open(f, "w"))
        g = DG.grade(self.rec, [], "2026-12-15", self.boards, self.acts, aliases={})
        played, team = 14, 29
        a = (82 * played / team) / 82.0; a = a + (1 - a) * 0.20
        self.assertAlmostEqual(g["values"]["kit_add"]["z_adj_end"], 11.0 * a, places=6)

    def test_a_board_without_a_scale_leaves_him_pending_and_says_why(self):
        json.dump(dict(date="2026-12-14", board=[dict(name="Collin Gillespie", z_adj=-1.0, gp=70)]),
                  open(os.path.join(self.boards, "board_2026-12-14.json"), "w"))
        g = DG.grade(self.rec, [], "2026-12-15", self.boards, self.acts, aliases={})
        self.assertEqual(g["verdict"], "PENDING")
        self.assertIn("not on the 2026-12-14 board and the board carries no z scale: Off Board", g["note"])


class AlternativePairs(unittest.TestCase):
    """Owner 2026-11-09 (runner pick C1): the join reads each recommendation's alternative pairs as well as its top
    pair and records which one matched; the newest row in horizon is preferred, then exact over partial."""
    mk = staticmethod(lambda added, dropped, date: dict(date=date, added=added, dropped=dropped))

    def test_known_answer_m_2026_11_08_01_is_r_2026_11_07_01_alt2_exact(self):
        mv = self.mk(["Cameron Johnson"], ["Ziaire Williams"], "2026-11-08")
        self.assertEqual(DL.join_pair(mv, [S_1030, R_1107]), ("R-2026-11-07-01", "exact", "alt2"))
        self.assertEqual(DL.join(mv, [S_1030, R_1107]), ("R-2026-11-07-01", "exact"))   # the two-field form is kept

    def test_an_alternative_exact_beats_the_same_rows_partial_top(self):
        mv = self.mk(["Cameron Johnson"], ["Julian Champagnie"], "2026-10-31")
        self.assertEqual(DL.join_pair(mv, [S_1030]), ("S-2026-10-30-01", "exact", "alt5"))

    def test_the_newest_row_wins_before_exact_over_partial(self):
        older = dict(S_1030, id="S-2026-11-01-01", date="2026-11-01", add="Tobias Harris", drop="Ziaire Williams", alternatives=[])
        newer = dict(S_1030, id="S-2026-11-03-01", date="2026-11-03", add="Tobias Harris", drop="Bobby Portis", alternatives=[])
        mv = self.mk(["Tobias Harris"], ["Ziaire Williams"], "2026-11-04")
        self.assertEqual(DL.join_pair(mv, [older, newer]), ("S-2026-11-03-01", "add_match_drop_differs", "top"))

    def test_top_only_rows_match_as_before_and_say_top(self):
        rec = DL.session_row([], "2026-10-30", "Cameron Johnson", "Collin Gillespie", 1.15, made_at="t")
        self.assertEqual(DL.join_pair(self.mk(["Cameron Johnson"], ["Collin Gillespie"], "2026-10-31"), [rec]), ("S-2026-10-30-01", "exact", "top"))
        self.assertEqual(DL.join_pair(self.mk(["Jalen Smith"], ["Collin Gillespie"], "2026-10-31"), [rec]), ("S-2026-10-30-01", "drop_match_add_differs", "top"))
        self.assertEqual(DL.join_pair(self.mk(["Jalen Smith"], ["Neemias Queta"], "2026-10-31"), [rec]), (None, "unrelated", None))

    def test_moves_rows_record_the_matched_pair(self):
        d = tempfile.mkdtemp(); news = os.path.join(d, "news"); os.makedirs(news)
        moves_record(os.path.join(news, "league_moves_2026-11-08.json"), "2026-11-08",
                     [dict(team="Me", seat=10, added=["Cameron Johnson"], dropped=["Ziaire Williams"], to_il=[], from_il=[])])
        row = DL.moves_rows(news, [], [S_1030, R_1107], seen_at="t")[0]
        self.assertEqual((row["matches"], row["match_kind"], row["matched_pair"]), ("R-2026-11-07-01", "exact", "alt2"))

    def test_the_grader_grades_the_matched_pair(self):
        mv = dict(id="M-2026-11-08-01", date="2026-11-08", added=["Cameron Johnson"], dropped=["Ziaire Williams"],
                  matches="R-2026-11-07-01", match_kind="exact", matched_pair="alt2")
        d = tempfile.mkdtemp()
        row = DG.grade(R_1107, [mv], "2026-11-09", boards=os.path.join(d, "none"), actuals=os.path.join(d, "none"), aliases={})
        self.assertEqual((row["kit_add"], row["kit_drop"], row["d_title_at_rec"], row["matched_pair"]),
                         ("Cameron Johnson", "Ziaire Williams", 2.37, "alt2"))
        self.assertEqual(row["move"]["id"], "M-2026-11-08-01")
        top = DG.grade(R_1107, [], "2026-11-09", boards=os.path.join(d, "none"), actuals=os.path.join(d, "none"), aliases={})
        self.assertEqual((top["kit_add"], top["matched_pair"]), ("Tobias Harris", "top"))



class Rejoin(unittest.TestCase):
    """Owner 2026-11-09 (pick "Re-join file"): moves logged before the alternative-pair rule are re-joined in an
    append-only data/decisions/moves_rejoin.jsonl (moves.jsonl is never rewritten); the grader reads a move's newest
    re-join over its logged match."""
    OLD = dict(id="M-2026-11-08-01", date="2026-11-08", added=["Cameron Johnson"], dropped=["Ziaire Williams"],
               matches="S-2026-10-30-01", match_kind="add_match_drop_differs")
    SAME = dict(id="M-2026-11-05-01", date="2026-11-05", added=["Ziaire Williams"], dropped=["Karlo Matkovic"],
                matches=None, match_kind="unrelated", matched_pair=None)

    def test_a_changed_match_gets_one_row_and_a_second_pass_adds_none(self):
        rows = DL.rejoin_rows([self.OLD, self.SAME], [], [S_1030, R_1107], made_at="t", date="2026-11-10")
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual((r["move"], r["from"]["matches"], r["from"]["match_kind"], r["from"]["matched_pair"]),
                         ("M-2026-11-08-01", "S-2026-10-30-01", "add_match_drop_differs", "top"))
        self.assertEqual((r["to"]["matches"], r["to"]["match_kind"], r["to"]["matched_pair"]), ("R-2026-11-07-01", "exact", "alt2"))
        self.assertEqual(r["rule"], "2026-11-09 C1: alternative pairs, newest row then exact over partial")
        self.assertEqual(DL.rejoin_rows([self.OLD, self.SAME], rows, [S_1030, R_1107], made_at="t", date="2026-11-10"), [])

    def test_effective_moves_take_the_newest_rejoin_and_leave_the_rest(self):
        rows = DL.rejoin_rows([self.OLD], [], [S_1030, R_1107], made_at="t", date="2026-11-10")
        eff = DL.effective_moves([self.OLD, self.SAME], rows)
        self.assertEqual((eff[0]["matches"], eff[0]["match_kind"], eff[0]["matched_pair"], eff[0]["rejoined"]),
                         ("R-2026-11-07-01", "exact", "alt2", "2026-11-10"))
        self.assertEqual(eff[1], self.SAME)
        self.assertEqual(self.OLD["matches"], "S-2026-10-30-01")    # the logged row itself is never changed

    def test_cli_rejoin_appends_once_and_the_grader_reads_it(self):
        d = tempfile.mkdtemp()
        for f, rows in (("recommendations.jsonl", [R_1107]), ("session.jsonl", [S_1030]), ("moves.jsonl", [self.OLD])):
            DL.append(os.path.join(d, f), rows)
        self.assertEqual(DL.main(["--rejoin", "--dir", d]), 0)
        self.assertEqual(DL.main(["--rejoin", "--dir", d]), 0)
        self.assertEqual(len(DL.read(os.path.join(d, "moves_rejoin.jsonl"))), 1)
        self.assertEqual(DL.read(os.path.join(d, "moves.jsonl")), [self.OLD])
        out = os.path.join(d, "out")
        self.assertEqual(DG.main(["--as-of", "2026-11-09", "--dir", d, "--boards", os.path.join(d, "none"),
                                  "--actuals", os.path.join(d, "none"), "--out", out, "--dry-run"]), 0)
        g = DG.grade(R_1107, DL.effective_moves(DL.read(os.path.join(d, "moves.jsonl")), DL.read(os.path.join(d, "moves_rejoin.jsonl"))),
                     "2026-11-09", boards=os.path.join(d, "none"), actuals=os.path.join(d, "none"), aliases={})
        self.assertEqual((g["move"]["id"], g["matched_pair"], g["kit_add"]), ("M-2026-11-08-01", "alt2", "Cameron Johnson"))


class PackageRows(unittest.TestCase):
    """F6 (owner 2026-11-10): a two-move package is one row, joined by either of its moves and graded as one."""
    MOVES = [dict(add="Alex Caruso", drop="Collin Gillespie"), dict(add="John Collins", drop="Kris Dunn")]

    def test_a_package_is_one_row_that_keeps_every_leg(self):
        r = DL.session_row([], "2026-11-09", None, None, 1.38, moves=self.MOVES, made_at="t")
        self.assertEqual(r["kind"], "package")
        self.assertEqual(r["moves"], self.MOVES)
        self.assertEqual((r["add"], r["drop"]), ("Alex Caruso", "Collin Gillespie"))
        self.assertEqual(r["basis"]["d_title"], 1.38)

    def test_a_single_move_is_not_a_package(self):
        r = DL.session_row([], "2026-11-09", "Alex Caruso", "Collin Gillespie", 0.5, made_at="t")
        self.assertEqual(r["kind"], "add_drop")
        self.assertNotIn("moves", r)
        with self.assertRaises(DL.LogError):
            DL.session_row([], "2026-11-09", None, None, 0.5, moves=self.MOVES[:1], made_at="t")

    def test_each_owner_move_joins_the_package_by_its_own_leg(self):
        r = DL.session_row([], "2026-11-09", None, None, 1.38, moves=self.MOVES, made_at="t",
                           alternatives=[dict(add="John Collins", drop="Cameron Johnson", d_title=1.57)])
        m1 = dict(date="2026-11-10", added=["Alex Caruso"], dropped=["Collin Gillespie"])
        m2 = dict(date="2026-11-11", added=["John Collins"], dropped=["Kris Dunn"])
        m3 = dict(date="2026-11-11", added=["John Collins"], dropped=["Cameron Johnson"])
        self.assertEqual(DL.join_pair(m1, [r]), (r["id"], "exact", "top"))
        self.assertEqual(DL.join_pair(m2, [r]), (r["id"], "exact", "pkg2"))
        self.assertEqual(DL.join_pair(m3, [r]), (r["id"], "exact", "alt1"))

    def test_the_cli_writes_a_package_row(self):
        d = tempfile.mkdtemp()
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = DL.main(["--session", "--date", "2026-11-09", "--d-title", "1.38", "--package", json.dumps(self.MOVES), "--dir", d])
        self.assertEqual(rc, 0, buf.getvalue())
        rows = DL.read(os.path.join(d, "session.jsonl"))
        self.assertEqual((len(rows), rows[0]["kind"], len(rows[0]["moves"])), (1, "package", 2))
        self.assertIn("package", buf.getvalue())


class PackageGrade(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.boards = os.path.join(self.d, "season"); self.acts = os.path.join(self.d, "actuals")
        os.makedirs(self.boards); os.makedirs(self.acts)
        self.rec = DL.session_row([], "2026-10-30", None, None, 1.38, made_at="t",
                                  moves=[dict(add="A One", drop="B One"), dict(add="C Two", drop="D Two")])
        self.m1 = dict(id="M-1", date="2026-10-31", added=["A One"], dropped=["B One"], matches=self.rec["id"],
                       match_kind="exact", matched_pair="top")
        self.m2 = dict(id="M-2", date="2026-11-01", added=["C Two"], dropped=["E Other"], matches=self.rec["id"],
                       match_kind="add_match_drop_differs", matched_pair="pkg2")
        z0 = [("A One", 1.0), ("B One", 0.0), ("C Two", 0.5), ("D Two", 0.4), ("E Other", 0.0)]
        z1 = [("A One", 1.5), ("B One", 0.2), ("C Two", 0.1), ("D Two", 0.6), ("E Other", -0.5)]
        board(os.path.join(self.boards, "board_2026-10-30.json"), "2026-10-30", z0)
        for day in ("2026-11-28", "2026-11-29"):
            board(os.path.join(self.boards, f"board_{day}.json"), day, z1)
        import datetime as dt
        for i in range(31):
            day = (dt.date(2026, 10, 31) + dt.timedelta(days=i)).isoformat()
            actuals(os.path.join(self.acts, f"{day}.json"), day, [(n, "T" + n[0], 25, 10) for n, _ in z0])

    def test_the_package_is_graded_as_the_sum_of_its_legs(self):
        g = DG.grade(self.rec, [self.m1, self.m2], "2026-12-05", self.boards, self.acts, aliases={})
        self.assertEqual(g["kind"], "package")
        self.assertEqual((g["kit_add"], g["kit_drop"]), ("A One + C Two", "B One + D Two"))
        self.assertEqual(len(g["legs"]), 2)
        self.assertAlmostEqual(g["legs"][0]["kit_gap_end"], 1.3)
        self.assertAlmostEqual(g["legs"][1]["kit_gap_end"], -0.5)
        self.assertAlmostEqual(g["kit_gap_end"], 0.8)
        self.assertEqual(g["verdict"], DG.verdict_word(0.8))
        self.assertEqual(g["d_title_at_rec"], 1.38)
        self.assertEqual(g["window"], ["2026-10-31", "2026-11-29"])
        # the owner's own drop on leg 2 (E Other, -0.5) against the kit's (D Two, 0.6): +1.1 for the owner
        self.assertAlmostEqual(g["owner_minus_kit"], 1.1)
        self.assertEqual(g["owner_verdict"], DG.owner_word(1.1))
        self.assertEqual(g["move"]["added"], ["A One", "C Two"])

    def test_one_open_leg_keeps_the_whole_package_pending(self):
        g = DG.grade(self.rec, [self.m1, self.m2], "2026-11-28", self.boards, self.acts, aliases={})
        self.assertEqual(g["verdict"], "PENDING")      # leg 1 closed on 11-28; leg 2's window runs to 11-29
        self.assertIn("C Two for D Two", g["note"])
        self.assertNotIn("owner_verdict", g)
        self.assertFalse(DG.final(g))

    def test_a_package_row_prints_on_the_scorecard(self):
        g = DG.grade(self.rec, [self.m1, self.m2], "2026-12-05", self.boards, self.acts, aliases={})
        card = DG.scorecard([g], [g], "2026-12-05")
        self.assertIn("+A One + C Two −B One + D Two", card)
        self.assertIn("+A One, C Two −B One, E Other", card)

    def test_a_single_pair_row_is_graded_as_before(self):
        rec = DL.session_row([], "2026-10-30", "A One", "B One", 1.0, made_at="t")
        g = DG.grade(rec, [dict(self.m1, matches=rec["id"])], "2026-12-05", self.boards, self.acts, aliases={})
        self.assertNotIn("legs", g)
        self.assertAlmostEqual(g["kit_gap_end"], 1.3)


class BriefRerun(unittest.TestCase):
    """Owner 2026-11-11 (card: "Read as 'already recorded'"): a brief already on the ledger is not logged twice and no
    longer halts the step, so the moves and re-joins of a re-run morning are still recorded."""
    def setUp(self):
        import tempfile
        self.d = tempfile.mkdtemp(); self.briefs = tempfile.mkdtemp(); self.news = tempfile.mkdtemp()
        json.dump(dict(date="2026-11-10", waiver_top=[], seasons=10000, lines="season pool", league_state_as_of="2026-11-10",
                       title={"2026": 16.0, "2027": 16.2}), open(os.path.join(self.briefs, "brief_2026-11-10.json"), "w"))

    def run_main(self):
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = DL.main(["--brief", "2026-11-10", "--moves", "--rejoin", "--dir", self.d, "--briefs", self.briefs, "--news-dir", self.news])
        return code, buf.getvalue().strip()

    def test_a_second_run_passes_says_so_and_writes_no_second_row(self):
        code, first = self.run_main()
        self.assertEqual(code, 0); self.assertIn("R-2026-11-10-01", first)
        recs = os.path.join(self.d, os.path.basename(DL.RECS)); before = open(recs).read()
        code, second = self.run_main()
        self.assertEqual(code, 0)
        self.assertTrue(second.startswith("DECISION LOG: PASS brief 2026-11-10 already recorded"), second)
        self.assertIn("moves: nothing new", second)          # the rest of the step still ran
        self.assertEqual(open(recs).read(), before)

    def test_brief_row_itself_still_refuses_a_logged_day(self):
        rows = [dict(source="brief", date="2026-11-10", id="R-2026-11-10-01")]
        with self.assertRaises(DL.AlreadyLogged) as e:
            DL.brief_row(dict(date="2026-11-10", waiver_top=[]), rows)
        self.assertIsInstance(e.exception, DL.LogError)



class DistinctCalls(unittest.TestCase):
    """Owner pick 2026-12-07 ("Count distinct calls"): the brief repeated one call (add Bobby Portis) on six mornings and
    the scorecard counted each morning as a graded call. The tally also shows one row per distinct call (the same add
    and drop), graded by its latest final row, beside the per-day count, which stays as it was."""

    @staticmethod
    def row(rec, date, add, drop, verdict):
        return dict(rec=rec, source="brief", kind="add_drop", kit_add=add, kit_drop=drop, window=[date, date],
                    verdict=verdict, games={})

    def test_a_repeated_call_counts_once_on_the_distinct_line(self):
        rows = [self.row("R-1", "2026-10-20", "A One", "B One", "KIT WRONG"),
                self.row("R-2", "2026-10-21", "A One", "B One", "KIT WRONG"),
                self.row("R-3", "2026-10-22", "A One", "B One", "KIT WRONG"),
                self.row("R-4", "2026-10-23", "C Two", "B One", "KIT RIGHT"),
                self.row("R-5", "2026-10-24", "A One", "D Two", "TOO CLOSE")]
        card = DG.scorecard(rows, rows, "2026-12-07")
        self.assertIn("| kit vs its own drop | 5 | 1 | 3 | 1 |", card)                    # the per-day line, unchanged
        self.assertIn("| kit, one row per distinct call (same add and drop) | 3 | 1 | 1 | 1 |", card)

    def test_the_latest_final_row_decides_a_call_graded_two_ways(self):
        rows = [self.row("R-1", "2026-10-20", "A One", "B One", "KIT WRONG"),
                self.row("R-2", "2026-10-27", "A One", "B One", "TOO CLOSE")]
        card = DG.scorecard(rows, rows, "2026-12-07")
        self.assertIn("| kit, one row per distinct call (same add and drop) | 1 | 0 | 0 | 1 |", card)

if __name__ == "__main__":
    unittest.main()

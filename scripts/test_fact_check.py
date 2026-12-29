#!/usr/bin/env python3
"""Red-first tests for scripts/fact_check.py (owner 2026-12-29, "1": fix plus warning; D-FC-1): each morning names the notes
and clubs in the player pool that the box scores contradict. Every expected name is worked by hand from the fixture; the
known cases are the ones that got through in weeks 2-10 (Nurkic, Strus, Cam Thomas, Trey Murphy III, Kris Dunn).

    python3 scripts/test_fact_check.py
"""
import contextlib
import csv
import datetime
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fact_check as FC  # noqa: E402
import morning as M  # noqa: E402

DAY = "2026-12-29"


def back(n, day=DAY):
    return (datetime.date.fromisoformat(day) - datetime.timedelta(days=n)).isoformat()


def pool(*rows):
    return [dict(player=n, team=t, note=note) for n, t, note in rows]


def board(*rows):
    return [dict(name=n, team=t, gp="60") for n, t in rows]


def record(date, *rows, kind=2):
    """One day's box scores: (name, club, minutes) or (name, club, minutes, pool name); everyone in one game of `kind`."""
    return dict(date=date, games=[dict(espn_id="g", season_type=kind)],
                players=[dict(name=r[0], pool_name=r[3] if len(r) > 3 else r[0], team=r[1], game="g", min=r[2], dnp=r[2] == 0) for r in rows])


def club_days(club, days):
    """A teammate's game for `club` on each of `days` (days before DAY): the club played, the player under test did not."""
    return [record(back(n), ("Teammate " + club, club, 20)) for n in days]


class Notes(unittest.TestCase):
    """A player noted as never playing who plays."""
    def names(self, pool_, records, **k):
        return [(x["player"], x["games"], x["last"], x["minutes"]) for x in FC.build(DAY, pool_, [], records, **k)["notes"]]

    def test_a_player_noted_as_out_who_played_this_week_is_named(self):
        p = pool(("Jusuf Nurkic", "UTA", "foot-recovery (a plantar plate tear)"), ("Out Guy", "UTA", "out-season"), ("Fit Guy", "UTA", ""))
        rec = [record(back(2), ("Jusuf Nurkic", "UTA", 21), ("Fit Guy", "UTA", 30)), record(back(5), ("Jusuf Nurkic", "UTA", 18))]
        self.assertEqual(self.names(p, rec), [("Jusuf Nurkic", 2, back(2), 21)])

    def test_the_window_is_seven_days_and_the_day_itself_is_not_in_it(self):
        p = pool(("A", "UTA", "knee-recovery"))
        self.assertEqual(FC.PLAYED_DAYS, 7)
        self.assertEqual(self.names(p, [record(back(7), ("A", "UTA", 12))]), [("A", 1, back(7), 12)])
        self.assertEqual(self.names(p, [record(back(8), ("A", "UTA", 12))]), [])
        self.assertEqual(self.names(p, [record(DAY, ("A", "UTA", 12))]), [])

    def test_a_dnp_an_exhibition_and_the_cup_final_are_not_games(self):
        p = pool(("A", "UTA", "out-season"))
        for rec in (record(back(1), ("A", "UTA", 0)), record(back(1), ("A", "UTA", 20), kind=1), record(back(1), ("A", "UTA", 20), kind="cup_final")):
            self.assertEqual(self.names(p, [rec]), [])

    def test_a_note_set_after_his_last_game_stands_until_he_plays_again(self):
        # Tony Bradley: unsigned since 2026-11-30, noted so on 2026-12-29. Games before the note do not contradict it
        p = pool(("A", "FA", "out-unsigned [kit tag override 2026-12-27; data/tag_overrides.csv] (camp deal)"))
        played = [record(back(3), ("A", "UTA", 13))]
        self.assertEqual(self.names(p, played, tag_days={"a": back(2)}), [])
        self.assertEqual(self.names(p, played + [record(back(1), ("A", "LAL", 9))], tag_days={"a": back(2)}), [("A", 1, back(1), 9)])

    def test_another_spelling_and_games_filed_before_he_was_in_the_pool_count(self):
        p = pool(("Michael Porter Jr.", "NOP", "back-recovery"), ("New Guy", "OKC", "out-season"))
        rec = [record(back(1), ("Michael Porter Jr.", "NOP", 30, "Michael Porter Jr")), record(back(2), ("New Guy", "OKC", 14, None))]
        self.assertEqual([x[0] for x in self.names(p, rec)], ["Michael Porter Jr.", "New Guy"])


class Clubs(unittest.TestCase):
    """A player listed with a club he no longer plays for."""
    def clubs(self, p, b, rec, **k):
        return [(x["player"], x["club"], x["last"], x["listed"]) for x in FC.build(DAY, p, b, rec, **k)["clubs"]]

    def test_the_latest_box_score_on_another_club_is_named_with_both_files(self):
        p, b = pool(("Kris Dunn", "LAC", "starter-watch"), ("Same Guy", "BOS", "")), board(("Kris Dunn", "LAC"), ("Same Guy", "BOS"))
        rec = [record(back(20), ("Kris Dunn", "LAC", 20)), record(back(1), ("Kris Dunn", "DEN", 30), ("Same Guy", "BOS", 30))]
        self.assertEqual(self.clubs(p, b, rec), [("Kris Dunn", "DEN", back(1), {"pool": "LAC", "board": "LAC"})])

    def test_a_club_wrong_in_the_boards_file_alone_is_named(self):
        # Michael Porter Jr.'s trade reached the pool on 12-12 and not the Board's file, which spells him without the period
        p, b = pool(("Michael Porter Jr.", "NOP", "")), board(("Michael Porter Jr", "BKN"))
        rec = [record(back(1), ("Michael Porter Jr.", "NOP", 30, "Michael Porter Jr"))]
        self.assertEqual(self.clubs(p, b, rec), [("Michael Porter Jr", "NOP", back(1), {"board": "BKN"})])

    def test_a_trade_he_has_not_played_since_is_no_fault(self):
        p = pool(("A", "DEN", "")); rec = [record(back(3), ("A", "LAC", 20))]
        self.assertEqual(self.clubs(p, [], rec, standing={"A": ("DEN", back(2))}), [])
        self.assertEqual(self.clubs(p, [], rec, standing={"A": ("DEN", back(3))}), [("A", "LAC", back(3), {"pool": "DEN"})])

    def test_the_schedule_files_own_codes_are_the_same_club(self):
        p = pool(("A", "BKN", ""), ("B", "PHX", ""), ("C", "CHA", ""))
        self.assertEqual(self.clubs(p, [], [record(back(1), ("A", "BRK", 9), ("B", "PHO", 9), ("C", "CHO", 9))]), [])

    def test_an_all_star_game_is_no_game_for_a_new_club(self):
        # ESPN's scoreboards of 2024-02-18, 2025-02-16 and 2026-02-15 type the All-Star games 2, regular season, under teams that
        # are no NBA club (EAST, KEN, STARS); read 2026-12-29
        p = pool(("Kevin Durant", "HOU", ""))
        rec = [record(back(3), ("Kevin Durant", "HOU", 36)), record(back(1), ("Kevin Durant", "STARS", 11))]
        self.assertEqual(FC.build(DAY, p, [], rec)["clubs"], [])
        self.assertEqual(FC.played(rec, DAY)[0]("Kevin Durant"), [(back(3), "HOU", 36)])

    def test_an_automatic_row_already_carries_todays_club(self):
        p = pool(("A", "MIA", "auto: available, no pool row (Yahoo's list); 9-game box line"))
        self.assertEqual(self.clubs(p, board(("A", "MIA")), [record(back(1), ("A", "ATL", 20))]), [])

    def test_a_player_listed_without_a_club_who_plays_is_named(self):
        self.assertEqual(self.clubs(pool(("Cam Thomas", "FA", "tag-cleared")), [], [record(back(2), ("Cam Thomas", "UTA", 24))]),
                         [("Cam Thomas", "UTA", back(2), {"pool": "FA"})])


class Idle(unittest.TestCase):
    """A player the tool counts on who has stopped playing."""
    TEN = list(range(1, 30, 3))      # ten game days inside the 30-day window

    def idle(self, p, rec, listed=()):
        r = FC.build(DAY, p, [], rec, listed=listed)["idle"]
        return r if r is None else [(x["player"], x["club"], x["club_games"], x["last"]) for x in r]

    def test_no_game_in_thirty_days_while_his_club_played_ten(self):
        self.assertEqual((FC.IDLE_DAYS, FC.IDLE_CLUB_GAMES, len(self.TEN)), (30, 10, 10))
        p, rec = pool(("Caris LeVert", "DET", "")), club_days("DET", self.TEN)
        self.assertEqual(self.idle(p, rec), [("Caris LeVert", "DET", 10, None)])
        self.assertEqual(self.idle(p, rec + [record(back(31), ("Caris LeVert", "DET", 9))]), [("Caris LeVert", "DET", 10, back(31))])
        self.assertEqual(self.idle(p, rec + [record(back(30), ("Caris LeVert", "DET", 9))]), [])
        self.assertEqual(self.idle(p, rec[1:]), [])                                    # nine club games: too few to say

    def test_a_listed_injury_explains_it_under_any_spelling(self):
        p, rec = pool(("Michael Porter Jr.", "NOP", "")), club_days("NOP", self.TEN)
        self.assertEqual(self.idle(p, rec, listed=["Michael Porter Jr"]), [])
        self.assertEqual(len(self.idle(p, rec, listed=["Somebody Else"])), 1)

    def test_without_the_injury_feed_nobody_is_called_idle(self):
        self.assertIsNone(self.idle(pool(("A", "DET", "")), club_days("DET", self.TEN), listed=None))

    def test_a_player_with_no_club_needs_no_club_games(self):
        # John Konchar: waived on 2026-09-30 and counted as playing for 13 weeks
        self.assertEqual(self.idle(pool(("John Konchar", "FA", "waived by NYK")), club_days("NYK", [1])), [("John Konchar", "FA", 0, None)])

    def test_a_player_noted_as_out_is_not_counted_on(self):
        self.assertEqual(self.idle(pool(("A", "DET", "knee-recovery")), club_days("DET", self.TEN)), [])


class Words(unittest.TestCase):
    """What the owner reads, in the brief, on the page and in the morning report."""
    def rec(self, **k):
        base = dict(date=DAY, windows=dict(played_days=7, idle_days=30, idle_club_games=10), notes=[], clubs=[], idle=[])
        return dict(base, **k)

    NOTE = dict(player="Max Strus", fantasy_team=None, tag="foot-recovery", games=3, last="2026-12-27", minutes=33, club="LAC")
    CLUB = dict(player="Kris Dunn", fantasy_team="ANONG", club="DEN", last="2026-12-28", listed={"pool": "LAC", "board": "LAC"})
    IDLE = dict(player="Caris LeVert", fantasy_team=None, club="DET", club_games=14, last="2026-11-20")

    def test_each_kind_is_a_row_of_what_the_tool_says_and_what_the_box_scores_show(self):
        self.assertEqual(FC.rows(self.rec(notes=[self.NOTE], clubs=[self.CLUB], idle=[self.IDLE])), [
            ["Max Strus (free agent)", "never plays", "3 games in the last 7 days, the latest on 12-27 (33 minutes)"],
            ["Kris Dunn (ANONG)", "with LAC", "played for DEN on 12-28"],
            ["Caris LeVert (free agent)", "is playing", "no game in 30 days (DET played 14); ESPN lists no injury"]])
        says = lambda **k: FC.rows(self.rec(**k))[0][1:]
        self.assertEqual(says(notes=[dict(self.NOTE, games=1)]), ["never plays", "1 game in the last 7 days, on 12-27 (33 minutes)"])
        self.assertEqual(says(clubs=[dict(self.CLUB, listed={"board": "BKN"})])[0], "with BKN on the Board")
        self.assertEqual(says(clubs=[dict(self.CLUB, listed={"pool": "LAC", "board": "BKN"})])[0], "with LAC (BKN on the Board)")
        self.assertEqual(says(clubs=[dict(self.CLUB, listed={"pool": "FA"})])[0], "with no club")
        self.assertEqual(says(idle=[dict(self.IDLE, club="FA", club_games=0)]), ["is playing", "no club and no game in 30 days; ESPN lists no injury"])
        self.assertEqual(FC.rows(self.rec(clubs=[dict(self.CLUB, fantasy_team="A | B")]))[0][0], "Kris Dunn (A / B)")      # a table cell

    def test_the_brief_carries_a_table_or_says_that_nothing_was_found(self):
        self.assertEqual(FC.brief_lines(self.rec()), ["Notes and clubs agree with the box scores."])
        got = FC.brief_lines(self.rec(notes=[self.NOTE], clubs=[self.CLUB]))
        self.assertEqual(got, ["**Notes or clubs to check (2).** MAIN corrects them on the owner's word; no figure here was changed for them.", "",
                               "| player | the tool says | the box scores show |", "|---|---|---|",
                               "| Max Strus (free agent) | never plays | 3 games in the last 7 days, the latest on 12-27 (33 minutes) |",
                               "| Kris Dunn (ANONG) | with LAC | played for DEN on 12-28 |"])
        for rec in (self.rec(idle=None), self.rec(idle=None, clubs=[self.CLUB])):
            self.assertTrue(FC.brief_lines(rec)[0].endswith(" " + FC.UNREAD))
        self.assertEqual(FC.brief_lines(None), ["**Notes and clubs not checked:** no fact-check record for the day."])

    def test_the_page_gets_a_card_only_when_there_is_something_to_say(self):
        self.assertIsNone(FC.page_note(self.rec()))
        got = FC.page_note(self.rec(clubs=[self.CLUB]))
        self.assertEqual((got["head"], got["rows"], got["foot"]), ("Notes or clubs to check (1)", [["Kris Dunn (ANONG)", "with LAC", "played for DEN on 12-28"]],
                                                                   "No figure on this page was changed for them."))
        self.assertTrue(FC.page_note(self.rec(idle=None, clubs=[self.CLUB]))["foot"].endswith(" " + FC.UNREAD))
        self.assertEqual(FC.page_note(self.rec(idle=None)), dict(head=FC.UNREAD, rows=[], foot=""))
        self.assertEqual(FC.page_note(None), dict(head="Notes and clubs were not checked against the box scores this morning.", rows=[], foot=""))

    def test_the_status_lines_tail_is_short_and_silent_when_all_is_well(self):
        # the morning report quotes the waiver scan's status line, so this is what reaches the owner's phone
        self.assertEqual(FC.status_tail(self.rec()), "")
        self.assertEqual(FC.status_tail(None), " Notes and clubs were not checked today.")
        self.assertEqual(FC.status_tail(self.rec(notes=[self.NOTE], clubs=[self.CLUB], idle=[self.IDLE])),
                         " Notes or clubs to check: Max Strus (noted as never playing, played 12-27), Kris Dunn (listed with LAC, plays for DEN), "
                         "Caris LeVert (counted as playing, no game in 30 days).")
        many = [dict(self.CLUB, player=f"P{i}") for i in range(FC.TAIL + 3)]
        tail = FC.status_tail(self.rec(clubs=many))
        self.assertEqual(tail.count("plays for DEN"), FC.TAIL); self.assertTrue(tail.endswith(", and 3 more in the brief."), tail)


class Command(unittest.TestCase):
    """The morning step end to end on a small folder."""
    def tree(self):
        d = tempfile.mkdtemp(); j = lambda *p: os.path.join(d, *p)
        for f in ("season", "actuals", "status"):
            os.makedirs(j(f))
        def table(path, head, rows):
            with open(path, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows([head, *rows])
        table(j("season", "pool_season.csv"), ["player", "team", "note"], [["Max Strus", "LAC", "foot-recovery (x)"], ["Fit Guy", "LAC", ""]])
        table(j("season", "projections_season.csv"), ["name", "team", "gp"], [["Max Strus", "LAC", "25"], ["Fit Guy", "LAC", "70"]])
        with open(j("actuals", back(1) + ".json"), "w") as f:
            json.dump(record(back(1), ("Max Strus", "LAC", 33), ("Fit Guy", "DEN", 20)), f)
        with open(j("status", f"espn_injuries_{DAY}.json"), "w") as f:
            json.dump(dict(rows=[]), f)
        with open(j("state.json"), "w") as f:
            json.dump(dict(teams=[dict(name="ANONG", players=[dict(player="Fit Guy")])]), f)
        return j

    def run_main(self, j, *extra):
        args = ["--date", DAY, "--season", j("season"), "--actuals", j("actuals"), "--status", j("status"), "--state", j("state.json"),
                "--ledger", j("none.jsonl"), "--clubs", j("none.csv"), "--tags", j("none.csv"), *extra]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = FC.main(args)
        return code, buf.getvalue()

    def test_it_writes_the_days_record_and_names_the_finds_in_its_line(self):
        j = self.tree(); code, out = self.run_main(j)
        self.assertEqual(code, 0, out)
        self.assertTrue(out.startswith("FACT CHECK: PASS — 2026-12-29: 1 note and 1 club to check, 0 idle: Max Strus, Fit Guy"), out)
        rec = FC.load(DAY, j("season"))
        self.assertEqual([x["player"] for x in rec["notes"]], ["Max Strus"])
        self.assertEqual([(x["player"], x["fantasy_team"], x["club"]) for x in rec["clubs"]], [("Fit Guy", "ANONG", "DEN")])
        self.assertEqual(rec["windows"], dict(played_days=7, idle_days=30, idle_club_games=10))

    def test_a_day_without_the_injury_feed_still_checks_notes_and_clubs(self):
        j = self.tree(); os.remove(j("status", f"espn_injuries_{DAY}.json"))
        code, out = self.run_main(j)
        self.assertEqual(code, 0); self.assertIn("idle players not looked for", out)
        self.assertIsNone(FC.load(DAY, j("season"))["idle"])

    def test_a_player_just_off_the_injury_feed_is_coming_back_not_idle(self):
        # Brandon Ingram: listed Out on 11-22, off the feed on 11-23 and back on the court that night. Six of the 17 players the
        # replay named were such returns, so the feed is read back over the same seven days
        for n, idle in ((7, []), (8, ["Fit Guy"])):
            j = self.tree()
            for k in range(1, 30, 3):
                with open(j("actuals", back(k) + ".json"), "w") as f:
                    json.dump(record(back(k), ("Max Strus", "LAC", 33)), f)
            self.assertEqual(self.run_main(j)[0], 0)
            self.assertEqual([x["player"] for x in FC.load(DAY, j("season"))["idle"]], ["Fit Guy"])
            with open(j("status", f"espn_injuries_{back(n)}.json"), "w") as f:
                json.dump(dict(rows=[dict(player="Fit Guy")]), f)
            self.assertEqual(self.run_main(j)[0], 0)
            self.assertEqual([x["player"] for x in FC.load(DAY, j("season"))["idle"]], idle, n)

    def test_a_hand_set_note_is_dated_by_its_row_and_an_undated_row_hides_nothing(self):
        for decided, named in ((f"{back(1)} owner D-X", ["Max Strus"]), (f"{DAY} owner D-X", []), ("owner D-X, no date", ["Max Strus"])):
            j = self.tree()
            with open(j("tags.csv"), "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows([["player", "decided"], ["Max Strus", decided]])
            self.assertEqual(self.run_main(j, "--tags", j("tags.csv"))[0], 0)
            self.assertEqual([x["player"] for x in FC.load(DAY, j("season"))["notes"]], named, decided)

    def test_an_unreadable_input_fails_loudly_and_leaves_no_record(self):
        j = self.tree()
        with open(j("actuals", back(2) + ".json"), "w") as f:
            f.write("{")
        code, out = self.run_main(j)
        self.assertEqual(code, 1); self.assertTrue(out.startswith("FACT CHECK: FAIL"), out)
        self.assertIsNone(FC.load(DAY, j("season")))
        j = self.tree(); os.remove(j("season", "pool_season.csv"))
        self.assertEqual(self.run_main(j)[0], 1)


class MorningStep(unittest.TestCase):
    def test_it_runs_after_the_days_injury_feed_and_before_the_brief_and_never_stops_the_run(self):
        for fetch in (True, False):
            st = M.steps("2026-12-30", fetch=fetch); names = [s["name"] for s in st]
            i = names.index("fact check")
            self.assertEqual(names[i - 1], "status feed"); self.assertLess(i, names.index("daily brief"))
            self.assertFalse(st[i]["fatal"]); self.assertEqual(st[i]["pass_re"], r"^FACT CHECK: PASS")
            self.assertEqual(st[i]["cmd"][-2:], ["--date", "2026-12-30"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

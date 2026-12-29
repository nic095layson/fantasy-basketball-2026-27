#!/usr/bin/env python3
"""season_deck.py red-first tests: the deck page is rendered solely from named records, embeds them verbatim,
halts on a missing record, joins ownership mechanically, and shows the structural band and zero-states."""
import contextlib, io, json, os, re, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import season_deck as SD
import deck_render_check as DRC

CATS = ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TO"]


def fixtures(d):
    j = lambda name, obj: (json.dump(obj, open(os.path.join(d, name), "w")), os.path.join(d, name))[1]
    brief = j("brief.json", dict(date="2026-10-21", week=1, week_window=["2026-10-20", "2026-10-25"],
        league_state_as_of="2026-10-19", status_file="status_2026-10-21.json", lines="v69",
        opponent="KEVIN ELEVEN DOUBLES",
        today=[["Alpha Man", "DEN", "@ LAL", None, 1.0, 3]],
        lineup=[["PG", "Alpha Man"]], bench=[],
        waiver_base_ecw=5.2257, waiver_positive_pairs=8, waiver_pairs_scored=520,
        waiver_top=[dict(add="Free Agent", add_team="GSW", drop="Bench Guy", d_ecw=0.0551,
                         title_seed2026=26.82, d_title_seed2026=1.85)],
        streaming=[], streaming_vs=dict(player="Bench Guy", games_left=3, value_per_game=-2.43),
        title={"2026": 24.97, "2027": 24.56}, playoffs={"2026": 99.26, "2027": 99.4}, seasons=10000))
    board = j("board.json", dict(date="2026-10-21", lines="data/season/projections_season.csv", n_rows=2, held=[],
        board=[dict(rank=1, name="Alpha Man", team="DEN", pos="C", gp=72.0, z_adj=10.19, z_total=11.29,
                    z={c: 1.0 for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]}),
               dict(rank=2, name="Free Agent", team="GSW", pos="PF", gp=70.0, z_adj=2.0, z_total=2.5,
                    z={c: 0.2 for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]}),
               dict(rank=3, name="Bench Guy", team="DAL", pos="PF", gp=70.0, z_adj=-1.0, z_total=-1.0,
                    z={c: -0.1 for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]})]))
    status = j("status.json", dict(date="2026-10-21", league_state_as_of="2026-10-19",
        tiers={"None": ["healthy", 1.0], "Q": ["questionable", 0.5], "O": ["out", 0.0], "P": ["probable", 0.75]},
        espn=dict(ok=False), rows=[dict(player="Alpha Man", fantasy_team="MY TEAM", seat=10, slot="PG",
                                        yahoo_status="P", tier="probable", availability=0.75,
                                        receipts=[dict(source="Yahoo", captured="2026-10-19", text="P beside Alpha Man")])]))
    league = j("league.json", dict(as_of="2026-10-19", teams=[
        dict(name="MY TEAM", seat=10, manager="David", players=[dict(player="Alpha Man", slot="PG", status="P", positions=["PG"]),
                                                                dict(player="Bench Guy", slot="BN", status=None, positions=["PF"])],
             empty_slots=[], unpooled_il=[], added_since_draft=[], dropped_since_draft=[]),
        dict(name="THEM", seat=11, manager="Cayas", players=[], empty_slots=[], unpooled_il=[],
             added_since_draft=[], dropped_since_draft=[])]))
    lines = j("season_lines.json", dict(date="2026-10-21", records=1, players_with_games=0,
        prior_games={c: 10.0 for c in CATS}, season_games=65, threshold=0.25, movers=[], unpooled_with_games=[]))
    sweep = j("sweep.json", dict(engine_commit="259c630", constants={"arena.TEAM_WEEK_SHOCK": dict(tier="FRAGILE",
        variants=[dict(label="0", shift_mean=3.4, shift_mean_1dp="+3.4"), dict(label="0.12", shift_mean=-2.3, shift_mean_1dp="-2.3")])}))
    calib = j("calibration.json", dict(weeks={"1": dict(week=1, opponent_seat=11, opponent_manager="Cayas",
        opponent_team="KEVIN ELEVEN DOUBLES", rosters_as_of="2026-10-15", lines="v69", n_per_seed=10000,
        seeds=[2026, 2027], by_seed={"2026": dict(p_win=0.6046, exp_cats=4.9324, cat_p={c: 0.5 for c in ["FG%", "FT%", "3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO"]}),
                                     "2027": dict(p_win=0.61, exp_cats=4.95, cat_p={c: 0.5 for c in ["FG%", "FT%", "3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO"]})},
        result="pending")}))
    # a normal morning: the fact check ran (2026-12-29, D-FC-1) and named nobody, so the tab carries no card of it
    facts = j("fact_check.json", dict(date="2026-10-21", windows=dict(played_days=7, idle_days=30, idle_club_games=10), notes=[], clubs=[], idle=[]))
    return dict(brief=brief, board=board, status=status, league_state=league, season_lines=lines, fact_check=facts,
                sweep=sweep, calibration=calib)


class Deck(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def build(self):
        return SD.build(self.fx, date="2026-10-21")

    def test_embedded_data_equals_the_records(self):
        html, data, rec = self.build()
        m = re.search(r'<script id="deck-data" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m)
        emb = json.loads(m.group(1))
        self.assertEqual(emb["brief"]["title"]["2026"], 24.97)
        self.assertEqual(emb["brief"]["waiver_top"][0]["d_ecw"], 0.0551)
        self.assertEqual(emb["board"]["board"][0]["z"]["REB"], 1.0)
        self.assertEqual(emb["matchup"]["by_seed"]["2026"]["p_win"], 0.6046)

    def test_missing_record_halts(self):
        os.remove(self.fx["board"])
        with self.assertRaises(SD.DeckError): self.build()

    def test_ownership_join_is_mechanical(self):
        html, data, rec = self.build()
        rows = {r["name"]: r for r in data["board"]["board"]}
        self.assertEqual(rows["Alpha Man"]["owner"], "MY TEAM"); self.assertEqual(rows["Alpha Man"]["seat"], 10)
        self.assertIsNone(rows["Free Agent"]["owner"]); self.assertTrue(rows["Free Agent"]["fa"])

    def test_zero_states_and_band(self):
        html, data, rec = self.build()
        self.assertIn("No draft check on record yet", html); self.assertNotIn("Season-line movers", html)
        self.assertIn("TEAM_WEEK_SHOCK", html); self.assertIn("+3.4", html); self.assertIn("-2.3", html.replace("−", "-"))

    def test_every_fragile_band_is_on_the_page(self):
        # 2026-10-21 (owner "implement fixes", decision 2): the sweep on deck 80eecdf tiers two constants FRAGILE;
        # the page must carry every one the record names, not a hardcoded TEAM_WEEK_SHOCK (daily_brief's rule).
        two = dict(engine_commit="80eecdf", fragile=["arena.TEAM_WEEK_SHOCK", "arena.weekly_availability"],
                   constants={"arena.TEAM_WEEK_SHOCK": dict(tier="FRAGILE", variants=[
                                  dict(label="no shared games shock (0.0)", shift_mean=2.71),
                                  dict(label="shared games shock doubled (0.12)", shift_mean=-3.62)]),
                              "arena.weekly_availability": dict(tier="FRAGILE", variants=[
                                  dict(label="no in-sim injury discount", shift_mean=-2.68),
                                  dict(label="harsher risk tier (0.65)", shift_mean=0.47)]),
                              "arena.PCT_MIX_INFL": dict(tier="SENSITIVE", variants=[
                                  dict(label="inflation 1.30", shift_mean=-1.06)])})
        json.dump(two, open(self.fx["sweep"], "w"))
        html, data, rec = self.build()
        m = re.search(r'<script id="deck-data" type="application/json">(.*?)</script>', html, re.S)
        emb = json.loads(m.group(1))
        self.assertEqual([b["name"] for b in emb["bands"]], ["arena.TEAM_WEEK_SHOCK", "arena.weekly_availability"])
        self.assertEqual([v["shift"] for v in emb["bands"][1]["variants"]], ["-2.7", "+0.5"])
        self.assertNotIn("PCT_MIX_INFL", json.dumps(emb["bands"]))
        self.assertIn("D.bands", html)

    def test_record_pins_every_input(self):
        html, data, rec = self.build()
        for k, p in self.fx.items():
            self.assertIn(k, rec["inputs"]); self.assertEqual(len(rec["inputs"][k]["sha256"]), 64)

    def test_panes_present(self):
        html, data, rec = self.build()
        for pane in ["pane-today", "pane-trade", "pane-fa", "pane-board", "pane-draft", "pane-week"]:
            self.assertIn(f'id="{pane}"', html)
        for gone in ["pane-status", "pane-waivers", "pane-moves"]:  # removed on the owner's calls 2026-10-19
            self.assertNotIn(f'id="{gone}"', html)
        self.assertIn("deck-data", html); self.assertIn("<title>", html)

    def test_managers_embedded_for_every_team(self):
        html, data, rec = self.build()
        self.assertEqual(data["league"]["managers"], {"MY TEAM": "David", "THEM": "Cayas"})
        self.assertEqual(set(data["league"]["managers"]), set(data["league"]["rosters"]))

    def test_build_strips_present_and_il_names_embedded(self):
        # Owner 2026-10-20: BUILD rank strip (1-12 vs the league) on the trade and FA panes; IL players count 0 (D-IS-8),
        # so the page needs each team's IL names in board spelling.
        L = json.load(open(self.fx["league_state"]))
        L["teams"][0]["players"][1]["slot"] = "IL"  # Bench Guy to IL
        json.dump(L, open(self.fx["league_state"], "w"))
        html, data, rec = self.build()
        r = data["league"]["rosters"]["MY TEAM"]
        self.assertEqual(r["il"], ["Bench Guy"])
        self.assertIn("Bench Guy", r["players"])  # pick lists keep him; only the build totals zero him
        self.assertEqual(data["league"]["rosters"]["THEM"]["il"], [])
        # the ids are made at runtime; the shell carries the two buildStrip calls (DOM checked in Chromium)
        self.assertIn('buildStrip("tr-build"', html); self.assertIn('buildStrip("fa-build"', html)
        # owner 2026-10-20: a Reset button clears each pane's picks (and the FA search)
        self.assertIn('id:"tr-reset"', html); self.assertIn('id:"fa-reset"', html)
        # owner 2026-10-20: positions between name and team in the pick lists; FA pool explicitly z-descending
        self.assertIn('r.pos', html.split("pickList(rows")[1][:400])
        self.assertIn('sort((a,b)=>(isOut(a)-isOut(b)) || (b.z_adj-a.z_adj))', html)   # z descending, Out last (2026-11-06)

    def test_negative_z_scores_wear_the_negative_color(self):
        # owner 2026-10-20: negative z-scores in red font, so they read apart from positives. Every z render site
        # goes through zv(); a value that rounds to -0.00 is zero and stays uncolored (DOM checked in Chromium).
        html, data, rec = self.build()
        self.assertIn(".zneg{color:var(--negtx)}", html)
        self.assertEqual(html.count("--negtx:"), 3)  # light, dark media, dark toggle
        self.assertIn("function zv(", html)
        for raw in ["f2(r.z_adj)", "f2(a.z_adj)", "f2(b.z_adj)", "f2(r.z[c])", "f2(a.z[c])", "f2(b.z[c])",
                    "sgn(m.d[c])", "sgn(m.net)", "+sgn(v)"]:
            self.assertNotIn(raw, html, raw + " renders a z-score without zv()")

    def test_board_search_box_survives_rerender_and_board_has_reset(self):
        # owner 2026-10-20: typing in the Board search lost focus on every character, because render() rebuilt the
        # input; it is now built once, outside render(), and only the table holder is replaced. Plus a Reset button.
        html, data, rec = self.build()
        board = html.split('$("#pane-board")')[1].split("// ---- Draft Check")[0]
        before_render = board.split("function render(){")[0]
        self.assertIn('id:"bd-q"', before_render)
        self.assertIn('id:"bd-fa"', before_render)
        self.assertNotIn("box.replaceChildren", board)
        self.assertIn('id:"bd-reset"', board)
        self.assertNotIn("tbl.replaceChildren(\n      h(", board)  # a bare null child prints "null" (Chromium-checked)

    def test_my_positional_breakdown_counts_eligibility_and_families_by_hand(self):
        # owner 2026-10-26: the Free Agents tab shows my roster's positional breakdown as the Draft Deck does —
        # the top row counts every position a player is eligible for, the bottom row counts each player once per
        # family (G = PG or SG, F = SF or PF; the deck's rule, test_draft.py "G (4) F (2) C (2)"). IL players count.
        players = [dict(player="A", slot="PG", positions=["PG", "SG"]), dict(player="B", slot="SG", positions=["SG", "SF", "PF"]),
                   dict(player="C", slot="C", positions=["C"]), dict(player="D", slot="IL", positions=["PF", "C"]),
                   dict(player="E", slot="BN", positions=["SF"])]
        bd = SD.positional_breakdown(players)
        self.assertEqual(bd["positions"], dict(PG=1, SG=2, SF=2, PF=2, C=2))   # by hand from the five rows
        self.assertEqual(bd["families"], dict(G=2, F=3, C=2))                 # A,B guards; B,D,E forwards; C,D centers
        self.assertEqual((bd["rostered"], bd["il"]), (5, 1))
        with self.assertRaises(SD.DeckError):                                   # a token the kit does not know is never a silent 0
            SD.positional_breakdown([dict(player="X", slot="BN", positions=["G"])])

    def test_the_fa_tab_carries_my_positional_breakdown(self):
        html, data, rec = self.build()
        bd = data["league"]["my_positions"]
        self.assertEqual(bd["positions"], dict(PG=1, SG=0, SF=0, PF=1, C=0))   # fixture: Alpha Man PG, Bench Guy PF
        self.assertEqual(bd["families"], dict(G=1, F=1, C=0))
        self.assertIn('id:"fa-positions"', html)                                    # the page builds the block in script
        self.assertIn("my_positions", html)

    def test_my_held_players_are_named_on_trade_and_fa(self):
        # owner 2026-10-20: "I have Max Strus on my IL but he is not showing up" -> option (b): my side of the Trade
        # and FA panes names my rostered players held off the board (display only; the line already exists for theirs)
        html, data, rec = self.build()
        self.assertIn("function myHeld(", html)
        trade = html.split('$("#pane-trade")')[1].split('$("#pane-fa")')[0]
        fa = html.split('$("#pane-fa")')[1].split("// ---- Board")[0]
        self.assertIn("myHeld()", trade); self.assertIn("myHeld()", fa)

    def test_odds_tiles_show_the_two_run_average_not_seed_labels(self):
        # owner 2026-10-20: "Please relabel them, or just provide the average"
        html, data, rec = self.build()
        shell = re.sub(r'<script id="deck-data".*?</script>', "", html, flags=re.S)
        self.assertNotIn('"seed "', shell)
        self.assertIn("const avg2=", shell)

    def test_no_hand_typed_figures_outside_data(self):
        # the static shell (html with the data block stripped) carries no decimal figures from the records
        html, data, rec = self.build()
        shell = re.sub(r'<script id="deck-data".*?</script>', "", html, flags=re.S)
        for lit in ["24.97", "0.0551", "26.82", "5.2257"]:
            self.assertNotIn(lit, shell)


class OwnershipJoin(unittest.TestCase):
    """Owner audit 2026-10-19: rostered players showed as FA because the league state carries the roster's spelling
    (Jaren Jackson Jr., Cameron Johnson) and the season board the kit's (Jaren Jackson Jr, Cam Johnson)."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        b = json.load(open(self.fx["board"])); L = json.load(open(self.fx["league_state"]))
        z = {c: 0.1 for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]}
        for i, n in enumerate(["Jaren Jackson Jr", "Cam Johnson", "Darius Acuff", "Jusuf Nurkic Twin"]):
            b["board"].append(dict(rank=10 + i, name=n, team="UTA", pos="C", gp=70.0, z_adj=0.5, z_total=0.5, z=z))
        b["held"] = ["Jusuf Nurkic"]
        L["teams"][1]["players"] = [dict(player="Jaren Jackson Jr.", slot="C", status=None),
                                    dict(player="Cameron Johnson", slot="SF", status=None),
                                    dict(player="Darius Acuff Jr.", slot="PG", status=None),
                                    dict(player="Jusuf Nurkić", slot="IL", status="O")]
        json.dump(b, open(self.fx["board"], "w")); json.dump(L, open(self.fx["league_state"], "w"))

    def test_spelling_variants_resolve_to_their_board_rows(self):
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        rows = {r["name"]: r for r in data["board"]["board"]}
        for n in ["Jaren Jackson Jr", "Cam Johnson", "Darius Acuff"]:
            self.assertEqual(rows[n]["owner"], "THEM", n); self.assertFalse(rows[n]["fa"], n)
        self.assertTrue(rows["Free Agent"]["fa"])

    def test_rosters_embedded_in_board_spelling_with_off_board_listed(self):
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        r = data["league"]["rosters"]["THEM"]
        self.assertEqual(sorted(r["players"]), ["Cam Johnson", "Darius Acuff", "Jaren Jackson Jr"])
        self.assertEqual(r["off_board"], ["Jusuf Nurkic"])
        self.assertEqual(rec["join"]["rostered"], 6); self.assertEqual(rec["join"]["unresolved"], 0)

    def test_unresolvable_rostered_name_halts(self):
        L = json.load(open(self.fx["league_state"]))
        L["teams"][1]["players"].append(dict(player="Nobody Atall", slot="BN", status=None))
        json.dump(L, open(self.fx["league_state"], "w"))
        with self.assertRaises(SD.DeckError): SD.build(self.fx, date="2026-10-21")

    def test_two_rostered_names_on_one_row_halts(self):
        L = json.load(open(self.fx["league_state"]))
        L["teams"][0]["players"].append(dict(player="Jaren Jackson Jr", slot="BN", status=None))
        json.dump(L, open(self.fx["league_state"], "w"))
        with self.assertRaises(SD.DeckError): SD.build(self.fx, date="2026-10-21")


class Morning(unittest.TestCase):
    def test_morning_has_the_deck_step(self):
        import morning
        st = morning.steps("2026-10-21", fetch=False)
        names = [s["name"] for s in st]
        self.assertIn("season deck", names)
        self.assertEqual(names[-1], "season deck")
        s = next(s for s in st if s["name"] == "season deck")
        self.assertIn("season_deck.py", " ".join(s["cmd"])); self.assertTrue(s["pass_re"].startswith("^SEASON DECK: PASS"))



class WeekTabCurrentNames(Deck):
    """Owner 2026-10-20 ("Merge 145 to correct to KEVIN", option a): the Week tab shows each
    opponent's CURRENT team name (by seat, from the live board), while the ledger record itself
    stays frozen as written."""

    def test_week_rows_resolve_the_opponent_name_by_seat(self):
        html, data, rec = self.build()
        self.assertIn("seatName", html)
        # the row no longer prints the frozen name directly
        self.assertNotIn('h("td",{},w.opponent_team+" ("', html)


class WeekResult(Deck):
    """Owner 2026-10-29 ("how come the Week 1 result was not updated?"): the ledger keeps a scored week under
    `score` (weekly_preview --score); the Week card read a `result` field nothing writes, so it said "pending"."""

    def test_a_scored_week_shows_its_result_and_an_unscored_one_stays_pending(self):
        self.assertEqual(SD.ledger_result({"score": {"won": ["FG%", "FT%", "TO"], "cats_won": 3}}),
                         "Lost — 3 of 9 cats (FG%, FT%, TO)")
        self.assertEqual(SD.ledger_result({"score": {"won": ["FG%", "FT%", "3PTM", "PTS", "TO"], "cats_won": 5}}),
                         "Won — 5 of 9 cats (FG%, FT%, 3PTM, PTS, TO)")
        self.assertIsNone(SD.ledger_result({"result": "pending"}))

    def test_the_card_reads_the_result_the_build_derives(self):
        html, data, rec = self.build()
        self.assertIn("w.result_text", html)
        self.assertIn("result_text", data["ledger"]["1"])


class PickKeepsScroll(Deck):
    """Owner 2026-10-29: picking a player on the Trade or Free-Agent tab sent the pick list back to its top, because
    the card (and each .plist scroll box in it) is rebuilt on every pick. The rebuild restores each list's scroll."""

    def test_the_trade_and_fa_rebuilds_keep_the_scroll_position(self):
        html, data, rec = self.build()
        self.assertIn("function keepScroll(", html)
        self.assertEqual(html.count("keepScroll(root,()=>root.replaceChildren("), 2)
        self.assertIn('e.scrollTop=tops[i]', html)


class FantasyBotCards(Deck):
    """Owner 2026-10-20 ("1, 2, 5 build"): the Trades-worth-proposing card and the This-week-live
    card render from data/news records when present, and FantasyBot's verdict text never appears."""

    def test_live_card_renders_from_the_optional_record(self):
        import json as J
        self.fx["matchup_live"] = os.path.join(self.d, "ml.json")
        J.dump({"date": "2026-10-21", "week": 1, "my_left_to_play": 30, "opp_left_to_play": 37,
                "games_in_progress": False, "opp_team": "OPP", "my_team": "ME",
                "my_starters": [], "opp_starters": []}, open(self.fx["matchup_live"], "w"))
        html, data, rec = self.build()
        self.assertIn("This week", html)
        self.assertEqual(data["matchup_live"]["opp_left_to_play"], 37)
        # owner veto 2026-10-20: no hypothetical-trade card, ever
        self.assertNotIn("Trades worth proposing", html)
        self.assertNotIn("7% to win", html)

    def test_missing_records_render_nothing_and_do_not_halt(self):
        html, data, rec = self.build()
        self.assertIsNone(data["matchup_live"])

    def test_a_named_but_absent_optional_input_builds_and_is_recorded_absent(self):
        # GAUNTLET 2026-10-21 decision 4: the real morning names data/news/matchup_live_<date>.json via
        # default_paths even when no matchup pull ran; the record hashed every path and the build crashed
        self.fx["matchup_live"] = os.path.join(self.d, "no_matchup_live_today.json")
        html, data, rec = self.build()
        self.assertIsNone(data["matchup_live"])
        self.assertIs(rec["inputs"]["matchup_live"]["present"], False)
        self.assertIsNone(rec["inputs"]["matchup_live"]["sha256"])
        self.assertIs(rec["inputs"]["board"]["present"], True)
        self.assertEqual(len(rec["inputs"]["board"]["sha256"]), 64)

def real_movers_lines(d):
    """The movers record as season_lines.py writes it, not a hand-typed copy: one pooled player, three big
    regular-season games, run through season_lines.run. Each mover's `moved` is {stat: [preseason, season]} strings.
    The 10/21 crash came from a fixture that never had a mover (after-report-2026-10-21-board-test.md §3)."""
    import csv
    import season_lines as SL
    kit, deck = os.path.join(d, "kit.csv"), os.path.join(d, "deck.csv")
    for path, row in ((kit, dict(name="Alpha Man", team="DEN", pos="C", gp="72", mpg="34.0", fgp="0.550", fga="16.0",
                                  ftp="0.800", fta="5.0", tpm="1.0", pts="25.0", reb="12.0", ast="9.0", stl="1.5",
                                  blk="0.8", tov="3.0")),
                      (deck, dict(player="Alpha Man", team="DEN", pos="C", fg_pct="0.550", fga="16.0", ft_pct="0.800",
                                  fta="5.0", tpm="1.0", pts="25.0", reb="12.0", ast="9.0", stl="1.5", blk="0.8",
                                  tov="3.0", note=""))):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader(); w.writerow(row)
    game = dict(min=36, pts=40, fgm=15, fga=22, tpm=3, tpa=6, ftm=7, fta=8, reb=16, ast=12, tov=6, stl=3, blk=2)
    rec = dict(date="2026-10-21", games=[dict(espn_id=str(i), season_type=2) for i in range(3)],
               players=[dict(game, name="Alpha Man", pool_name="Alpha Man", team="DEN", dnp=False, game=str(i))
                        for i in range(3)])
    out = SL.run(date="2026-10-21", actuals=[rec], kit_csv=kit, deck_csv=deck, out_dir=d)
    return os.path.join(d, "season_lines_2026-10-21.json"), out


RENDER_OK, RENDER_WHY = DRC.available()


@unittest.skipUnless(RENDER_OK, RENDER_WHY)
class RealMoversRender(unittest.TestCase):
    """Decision A (owner 2026-10-21) drew real movers on the Movers tab. Owner 2026-11-11 ("Keep minutes, drop
    movers"): the Draft Check tab replaces it and the movers list leaves the page; a morning whose lines record does
    carry movers still draws all seven tabs, with none of them on the page."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        self.fx["season_lines"], self.lines = real_movers_lines(self.d)
        self.assertTrue(self.lines["movers"])  # the producer really wrote movers

    def test_the_page_draws_itself_and_lists_no_movers(self):
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertNotIn("movers", res["panes"]); self.assertIn("draft", res["panes"])
        x, y = self.lines["movers"][0]["moved"]["pts"]
        self.assertNotIn(f"PTS {x} → {y}", res["panes"]["draft"])


@unittest.skipUnless(RENDER_OK, RENDER_WHY)
class PublishOnlyWhatDraws(unittest.TestCase):
    """Decision B (owner 2026-10-21): main() writes deck_<date>.html only after the page drew itself; a page that fails
    is kept as deck_<date>.failed.html and the step FAILs, so the morning run has nothing broken to publish."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d); self.out = os.path.join(self.d, "out")
        self._build = SD.build

    def tearDown(self):
        SD.build = self._build

    def run_main(self):
        argv = sys.argv
        sys.argv = ["season_deck.py", "--date", "2026-10-21", "--out", self.out]
        try:
            SD.main()
        finally:
            sys.argv = argv

    def test_a_page_that_cannot_draw_itself_is_never_written_as_the_deck(self):
        html, data, rec = self._build(self.fx, date="2026-10-21")
        broken = html.replace("// ---- tabs, footer ----", "null.toFixed(); // ---- tabs, footer ----")
        self.assertNotEqual(broken, html)
        SD.build = lambda paths, date: (broken, data, rec)
        with self.assertRaises(SystemExit) as cm:
            self.run_main()
        self.assertEqual(cm.exception.code, 1)
        self.assertFalse(os.path.exists(os.path.join(self.out, "deck_2026-10-21.html")))
        self.assertTrue(os.path.exists(os.path.join(self.out, "deck_2026-10-21.failed.html")))
        self.assertFalse(os.path.exists(os.path.join(self.out, "deck_2026-10-21.check.html")))

    def test_a_page_that_draws_itself_is_written_and_its_render_recorded(self):
        built = self._build(self.fx, date="2026-10-21")
        SD.build = lambda paths, date: built
        self.run_main()
        self.assertTrue(os.path.exists(os.path.join(self.out, "deck_2026-10-21.html")))
        rec = json.load(open(os.path.join(self.out, "deck_record_2026-10-21.json")))
        self.assertEqual(rec["out"], "report/season/deck_2026-10-21.html")  # the morning path, unchanged (2026-11-05)
        self.assertEqual(visible_dom(os.path.join(self.out, "deck_2026-10-21.html"), "Today", "foot")["text"].split("Record: ")[-1],
                         "report/season/deck_record_2026-10-21.json")
        self.assertEqual(rec["render"]["status"], "PASS")
        self.assertEqual(rec["render"]["tabs"], DRC.TABS)
        self.assertEqual(rec["render"]["page_errors"], 0)


WM_CATS = ["FG%", "FT%", "3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO"]


def week_matchup_record(pickups=None):
    """A week_matchup.py-shaped record (owner 2026-10-21): to-date actuals, projected finals, leaders, pickups."""
    cats = [dict(cat=c, me_to_date=(0.5 if "%" in c else 20 + i), opp_to_date=(0.388 if "%" in c else 30 + i),
                 me_final=(0.493 if "%" in c else 500.5 + i), opp_final=(0.455 if "%" in c else 600.5 + i),
                 leader_to_date="opp", leader=("me" if c in ("FG%", "TO") else "opp"), margin=1.0)
            for i, c in enumerate(WM_CATS)]
    return dict(date="2026-10-21", week=1, window=["2026-10-20", "2026-10-25"], me=dict(name="MY TEAM", seat=10),
                opponent=dict(name="THEM", seat=11), to_date_days=["2026-10-20"], missing_days=[],
                remaining_days=["2026-10-21", "2026-10-22"], status_file="status_2026-10-21.json", cats=cats,
                projected=dict(wins=2, losses=7, ties=0),
                games=dict(me=dict(to_date_counted=2, remaining_started=32, remaining_uncapped=33),
                           opp=dict(to_date_counted=5, remaining_started=36, remaining_uncapped=36)),
                pickups=pickups or dict(status="no finished low-value player", drop_candidates=[], top=[], pool_size=0,
                                        drop=None, next_finish=[dict(player="Bench Guy", team="BOS", last_game="2026-10-23", value=-1.49)]),
                method=dict(to_date="reconstructed from box scores"))


RAN = dict(status="ran", pool_size=154, next_finish=[],
           drop=dict(player="Bench Guy", team="BOS", value=-1.49, value_rank=10, of=13),
           drop_candidates=[dict(player="Bench Guy", team="BOS", value=-1.49, value_rank=10, of=13)],
           top=[dict(add="Free Agent", team="GSW", value=0.4, games_left=3, starts=3, net=1.0, flips_to_win=["BLK"],
                     flips_to_loss=[], gap_closed=1.0, missed=None),
                dict(add="Hurt Guy", team="DEN", value=0.1, games_left=2, starts=2, net=0.0, flips_to_win=[],
                     flips_to_loss=[], gap_closed=0.4, missed="2026-10-20")])


TW = dict(status="ran", drops=["Bench Guy"], pool_size=2, no_games=["Idle Man"], drop_alone={"Bench Guy": -0.03},
          rows=[dict(add="Free Agent", team="GSW", drop="Bench Guy", d_exp=0.54, d_exp_drop=-0.03, d_exp_add=0.57,
                     d_cat={"FG%": 0.01, "FT%": 0.0, "3PTM": 0.0, "PTS": -0.02, "REB": 0.12, "AST": 0.0, "ST": 0.0,
                            "BLK": 0.43, "TO": 0.0}, games=3, games_left=3, value=0.4, status=None, missed=None,
                     season_d_ecw=0.0123),
                dict(add="Other FA", team="LAL", drop="Bench Guy", d_exp=0.1, d_exp_drop=-0.03, d_exp_add=0.13,
                     d_cat={"FG%": 0.0, "FT%": 0.0, "3PTM": 0.0, "PTS": 0.1, "REB": 0.0, "AST": 0.0, "ST": 0.0,
                            "BLK": 0.0, "TO": 0.0}, games=2, games_left=2, value=1.1, status=None, missed=None,
                     season_d_ecw=0.031)])


def visible_dom(html_path, tab, pane):
    """A pane's visible text (innerText: a closed <details> body and title attributes are not in it) and every title
    attribute in it, after clicking its tab."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.click(f"nav.tabs button:has-text('{tab}')")
            return dict(errors=errs, text=pg.evaluate(f"() => document.getElementById('{pane}').innerText"),
                        titles=pg.evaluate(f"() => [...document.querySelectorAll('#{pane} [title]')].map(e => e.title)"),
                        details=pg.evaluate(f"() => [...document.querySelectorAll('#{pane} details')].map(d => [d.open, d.textContent])"))
        finally:
            b.close()


def fa_positions_dom(html_path, tick=()):
    """The Free Agents pane's positions block in the browser, after ticking the named players' boxes in order."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            for name in tick:
                pg.evaluate("(n) => { const l=[...document.querySelectorAll('#pane-fa .plist label')].find(x => x.textContent.startsWith(n+' ')); l.querySelector('input').click(); }", name)
            return dict(errors=errs, text=pg.evaluate("() => document.getElementById('fa-positions').textContent"))
        finally:
            b.close()


def fa_dom(html_path, sort=None):
    """The Free Agents pane read in the browser; sort, if given, is chosen in the pane's sort control first."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            if sort:
                pg.select_option("#fa-sort", sort)
            return dict(errors=errs, text=pg.evaluate("() => document.getElementById('pane-fa').textContent"),
                        has_sort=pg.evaluate("() => !!document.getElementById('fa-sort')"),
                        labels=pg.evaluate("() => { const l=[...document.querySelectorAll('#pane-fa .plist')]; return [...l[l.length-1].querySelectorAll('label')].map(x => x.textContent) }"))  # the "I add" list
        finally:
            b.close()


def today_dom(html_path):
    """The Today pane's faded cells and text, read in the browser (the card is drawn by the page's script)."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            return dict(errors=errs, text=pg.evaluate("() => document.getElementById('pane-today').textContent"),
                        proj=pg.evaluate("() => document.querySelectorAll('#pane-today td.proj').length"),
                        first=pg.evaluate("() => { const c=document.querySelector('#pane-today .card'); return c? c.querySelector('h2').textContent : null }"),
                        proj_color=pg.evaluate("() => { const t=document.querySelector('#pane-today td.proj'); return t? getComputedStyle(t).color : null }"),
                        ink_color=pg.evaluate("() => { const t=document.querySelector('#pane-today td.actual'); return t? getComputedStyle(t).color : null }"))
        finally:
            b.close()


def info_tap(html_path, clicks=1, key=None):
    """Owner 2026-12-18 (card "Tap to expand"): the first ⓘ on the Today pane, clicked (or keyed) `clicks` times; its
    full text must then show inline in the visible text, and a second press must hide it again."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            m = pg.locator("#pane-today .more").first
            full = m.get_attribute("title")
            for _ in range(clicks):
                if key: m.focus(); pg.keyboard.press(key)
                else: m.click()
            return dict(errors=errs, full=full, expanded=m.get_attribute("aria-expanded"),
                        text=pg.evaluate("() => document.getElementById('pane-today').innerText"))
        finally:
            b.close()


def _row(slot, player, team, today, td=None, games=0, status=None):
    return dict(slot=slot, player=player, team=team, positions=["PG"], status=status, today=today, games=games,
                to_date=None if td is None else dict(dict(fgm=0, fga=0, ftm=0, fta=0, tpm=0, pts=0, reb=0, ast=0, stl=0,
                                                          blk=0, tov=0), **td))


def board_record(match_opp=False):
    """week_matchup_record() with the owner's 2026-10-23 matchup board: two sides by slot, Yahoo's totals, the score."""
    r = week_matchup_record()
    me_tot = dict(fgm=11, fga=24, ftm=4, fta=4, tpm=3, pts=29, reb=10, ast=9, stl=2, blk=1, tov=3)
    opp_tot = dict(fgm=9, fga=20, ftm=5, fta=6, tpm=2, pts=30, reb=12, ast=4, stl=1, blk=2, tov=2)
    r["board"] = dict(score=dict(me=3, opp=6, tie=0),
        me=dict(name="MY TEAM", seat=10, manager="Me", departed=dict(names=[], to_date={k: 0 for k in me_tot}, games=0),
                totals=me_tot, rows_match_totals=True, rows=[
                    _row("PG", "Alpha Man", "DEN", "vs DAL", dict(fgm=8, fga=15, ftm=4, fta=4, tpm=2, pts=22, reb=2, ast=8, stl=1, blk=0, tov=2), 1),
                    _row("C", "Big Guy", "MIL", None, dict(fgm=3, fga=9, tpm=1, pts=7, reb=8, ast=1, stl=1, blk=1, tov=1), 1),
                    _row("BN", "Bench Guy", "BOS", "@ NYK"),
                    _row("IL", "Hurt Guy", "ORL", "vs MIN", status="O")]),
        opp=dict(name="THEM", seat=11, manager="Cayas", departed=dict(names=[], to_date={k: 0 for k in opp_tot}, games=0),
                 totals=opp_tot, rows_match_totals=match_opp, rows=[
                    _row("PG", "Their Guard", "PHI", None, dict(fgm=9, fga=20, ftm=5, fta=6, tpm=2, pts=25, reb=7, ast=4, stl=1, blk=0, tov=2), 1),
                    _row("SF", "Their Wing", "TOR", "@ WAS", dict(reb=5, blk=2), 1),
                    _row("C", "Their Center", "CHI", "@ MIL")]))
    return r


def board_dom(html_path, width=1280):
    """The matchup board read in the browser at a given viewport width."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(viewport=dict(width=width, height=900)); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            q = lambda js: pg.evaluate(js)
            return dict(errors=errs,
                first=q("() => { const c=document.querySelector('#pane-today .card'); return c? c.id : null }"),
                text=q("() => { const m=document.getElementById('mboard'); return m? m.textContent : null }"),
                score=q("() => [...document.querySelectorAll('#mboard .mb-score b')].map(x=>x.textContent)"),
                lead=q("() => [...document.querySelectorAll('#mboard .mb-cats td.lead')].map(x=>x.dataset.cat+':'+x.dataset.side)"),
                slots=q("() => [...document.querySelectorAll('#mboard .mb-players td.slot')].map(x=>x.textContent)"),
                team_gp=q("() => [...document.querySelectorAll('#mboard .mb-cats td.gp')].map(x=>x.textContent)"),
                cats_head=q("() => [...document.querySelectorAll('#mboard .mb-cats th')].map(x=>x.textContent)"),
                row_gp=q("() => [...document.querySelectorAll('#mboard .mb-players tr')].map(tr=>[...tr.querySelectorAll('td.gp,th.gp')].map(x=>x.textContent))"),
                cells=q("() => [...document.querySelectorAll('#mboard .mb-players tr')].map(tr=>[...tr.children].map(td=>td.textContent))"),
                page_overflow=q("() => document.documentElement.scrollWidth - window.innerWidth"))
        finally:
            b.close()


class MatchupBoard(unittest.TestCase):
    """Owner 2026-10-23: "take this inspiration [Yahoo's matchup page] ... make this the today page, which should
    update with each morning refresh. Same data being pulled, just build differently visually"."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, record):
        self.fx["week_matchup"] = os.path.join(self.d, "wm.json")
        with open(self.fx["week_matchup"], "w") as f:
            json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p

    def test_the_board_leads_today_with_both_teams_their_managers_and_the_score(self):
        p = self.page(board_record())
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = board_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertEqual(dom["first"], "mboard")
        self.assertEqual(dom["score"], ["3", "6"])
        for s in ("MY TEAM", "THEM", "Cayas", "Week 1"):
            self.assertIn(s, dom["text"])

    def test_the_category_row_shows_each_sides_totals_and_marks_the_leader(self):
        dom = board_dom(self.page(board_record()))
        # the record's leader_to_date is "opp" in every category (week_matchup_record), so every lead mark is theirs
        self.assertEqual(len(dom["lead"]), 9)
        self.assertTrue(all(x.endswith(":opp") for x in dom["lead"]))
        self.assertIn(".458", dom["text"])            # 11/24, Yahoo-style three places with no leading zero
        self.assertIn("29", dom["text"])

    def test_players_pair_by_slot_with_their_week_line_and_todays_game(self):
        dom = board_dom(self.page(board_record()))
        self.assertEqual(dom["slots"], ["PG", "SF", "C", "BN", "IL"])
        rows = {r[len(r) // 2]: r for r in dom["cells"] if len(r) > 3}   # keyed by the middle (slot) cell
        pg = " ".join(rows["PG"])
        for s in ("Alpha Man", "vs DAL", ".533", "22", "Their Guard", "No game", ".450", "25"):
            self.assertIn(s, pg)
        sf = " ".join(rows["SF"])
        self.assertIn("Their Wing", sf); self.assertIn("Empty", sf)       # no SF on my side
        il = " ".join(rows["IL"])
        self.assertIn("Hurt Guy", il); self.assertIn("O", il)

    def test_a_player_who_has_not_counted_shows_dashes_and_totals_are_yahoos(self):
        dom = board_dom(self.page(board_record()))
        bn = [r for r in dom["cells"] if len(r) > 3 and r[len(r) // 2] == "BN"][0]
        self.assertIn("Bench Guy", " ".join(bn)); self.assertIn("–", " ".join(bn))
        tot = [r for r in dom["cells"] if r and "TOTAL" in r[0]][0]
        self.assertIn("29", tot); self.assertIn("30", tot)

    def test_a_side_whose_rows_do_not_add_to_yahoo_is_named_and_one_that_does_is_not(self):
        text = board_dom(self.page(board_record(match_opp=False)))["text"]
        self.assertIn("THEM: Yahoo's totals differ from the sum of the player rows", text)
        self.assertNotIn("MY TEAM: Yahoo's totals differ", text)
        text = board_dom(self.page(board_record(match_opp=True)))["text"]
        self.assertNotIn("Yahoo's totals differ", text)

    def test_the_board_never_scrolls_the_page_sideways_on_a_phone(self):
        dom = board_dom(self.page(board_record()), width=400)
        self.assertEqual(dom["errors"], [])
        self.assertLessEqual(dom["page_overflow"], 0)

    def test_a_record_without_a_board_draws_no_board(self):
        self.assertIsNone(board_dom(self.page(week_matchup_record()))["text"])

    # owner 2026-12-11: "add Total Games played per team (My team vs opponent) and how many number of games played
    # by each player thus far in the week matchup". GP = games counted in an active slot, the board's own rule.
    def gp_record(self, opp_games=2):
        r = board_record(match_opp=True)
        r["games"]["me"]["to_date_counted"] = 2; r["games"]["opp"]["to_date_counted"] = opp_games
        return r

    def test_the_category_table_shows_each_teams_games_played(self):
        dom = board_dom(self.page(self.gp_record(opp_games=2)))
        self.assertEqual(dom["errors"], [])
        self.assertIn("GP", dom["cats_head"])
        self.assertEqual(dom["team_gp"], ["2", "2"])

    def test_each_player_row_shows_his_games_played_and_the_total_row_the_teams(self):
        dom = board_dom(self.page(self.gp_record()))
        by_slot = {r[len(r) // 2]: g for r, g in zip(dom["cells"], dom["row_gp"]) if len(r) > 3}
        self.assertEqual(by_slot["PG"], ["1", "1"])      # Alpha Man 1 · Their Guard 1
        self.assertEqual(by_slot["BN"], ["0", "–"])      # Bench Guy 0 · no BN on their side
        self.assertEqual(by_slot["C"], ["1", "0"])       # Big Guy 1 · Their Center 0
        self.assertEqual(dom["row_gp"][0], ["GP", "GP"])  # header, one per side
        self.assertEqual(dom["row_gp"][-1], ["2", "2"])   # TOTAL row
        tot = [r for r in dom["cells"] if r and "TOTAL" in r[0]][0]
        self.assertEqual(len(tot) % 2, 1)                 # both sides carry the column: the slot cell stays centred

    def test_a_team_total_that_differs_from_its_player_rows_is_named(self):
        text = board_dom(self.page(self.gp_record(opp_games=5)))["text"]
        self.assertIn("THEM: 5 games counted this week; the player rows add to 2", text)
        self.assertNotIn("MY TEAM: 2 games counted", text)

    def test_without_the_games_block_the_team_total_is_the_sum_of_its_rows(self):
        r = self.gp_record(); del r["games"]
        dom = board_dom(self.page(r))
        self.assertEqual(dom["errors"], [])
        self.assertEqual(dom["team_gp"], ["2", "2"])

    def test_the_games_columns_never_scroll_the_page_sideways_on_a_phone(self):
        dom = board_dom(self.page(self.gp_record()), width=400)
        self.assertEqual(dom["errors"], [])
        self.assertLessEqual(dom["page_overflow"], 0)


def league_record():
    """league_table.py-shaped record (owner 2026-10-23, Build 1): twelve teams, cumulative totals, ranks, all-play power."""
    import league_table as LT
    teams = [f"Team {i}" for i in range(1, 13)]
    def tot(k):  # Team k: k-shaped so every column orders differently from the power order
        return dict(fgm=40 + k, fga=100 + k, ftm=10 + k, fta=20, tpm=k, pts=100 + 10 * k, reb=50 + (13 - k), ast=20 + k, stl=5 + k % 3, blk=3 + k % 2, tov=20 - k)
    totals = {t: tot(i + 1) for i, t in enumerate(teams)}
    ap = LT.allplay(totals)
    cats = {t: LT.cat_values(x) for t, x in totals.items()}
    rk = LT.ranks(cats)
    cum = {t: dict(seat=i + 1, manager=f"M{i + 1}", mine=(i + 1 == 10), totals=totals[t], weeks=1, cats=cats[t], ranks=rk[t]) for i, t in enumerate(teams)}
    power = sorted([dict(team=t, seat=i + 1, manager=f"M{i + 1}", mine=(i + 1 == 10), allplay=ap[t], actual=dict(w=5, l=4, t=0), actual_pct=5 / 9,
                         luck=5 / 9 - ap[t]["pct"]) for i, t in enumerate(teams)], key=lambda x: -x["allplay"]["pct"])
    for i, x in enumerate(power): x["rank"] = i + 1
    wk = dict(week=1, window=["2026-10-20", "2026-10-25"], status="in_progress", source="yahoo", pull="pull_2026-10-21.json",
              teams={t: dict(seat=i + 1, totals=totals[t], opponent=teams[(i + 1) % 12], score=dict(wins=5, losses=4, ties=0), games_remaining=20)
                     for i, t in enumerate(teams)}, allplay=ap)
    return dict(date="2026-10-21", week=1, window=["2026-10-20", "2026-10-25"], league_state_as_of="2026-10-21", weeks=[wk],
                cumulative=cum, power=power, method=dict(power="all-play"), inputs=dict(pulls={}, state={}))


def league_dom(html_path, clicks=(), width=1280):
    """The League pane read in the browser; clicks = column header labels to click in order."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(viewport=dict(width=width, height=900)); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.evaluate("() => document.querySelector('nav.tabs button[data-tab=league]') && document.querySelector('nav.tabs button[data-tab=league]').click()")
            for c in clicks:
                pg.evaluate("(c) => { const th=[...document.querySelectorAll('#lg-table th')].find(x=>x.textContent.replace(/[ ↑↓]/g,'')===c); th.click(); }", c)
            q = lambda js: pg.evaluate(js)
            return dict(errors=errs,
                text=q("() => { const m=document.getElementById('pane-league'); return m? m.textContent : null }"),
                teams=q("() => [...document.querySelectorAll('#lg-table tr td.team')].map(x=>x.dataset.team)"),
                mine=q("() => [...document.querySelectorAll('#lg-table tr.mine td.team')].map(x=>x.dataset.team)"),
                badges=q("() => [...document.querySelectorAll('#lg-table tr.mine .rk')].map(x=>x.textContent)"),
                power=q("() => [...document.querySelectorAll('#lg-power tr td.team')].map(x=>x.dataset.team)"),
                standings=q("() => [...document.querySelectorAll('#lg-standings tr td.team')].map(x=>x.dataset.team)"),
                cut=q("() => [...document.querySelectorAll('#lg-standings tr.cut td.team')].map(x=>x.dataset.team)"),
                st_mine=q("() => [...document.querySelectorAll('#lg-standings tr.mine td.team')].map(x=>x.dataset.team)"),
                st_text=q("() => { const m=document.getElementById('lg-standings-card'); return m? m.textContent : null }"),
                page_overflow=q("() => document.documentElement.scrollWidth - window.innerWidth"))
        finally:
            b.close()


class SeasonBandDeck(unittest.TestCase):
    """Owner 2026-10-26: the deck's band note quotes the season sweep and says so."""
    def test_default_paths_name_the_season_sweep(self):
        self.assertTrue(SD.default_paths("2026-10-27")["sweep"].endswith(os.path.join("redteam-2026-10-26-season-real", "sweep.json")))
        self.assertTrue(SD.default_paths("2026-10-21")["sweep"].endswith(os.path.join("redteam-2026-10-19", "sweep.json")))

    def test_the_band_note_names_the_configuration(self):
        d = tempfile.mkdtemp(); fx = fixtures(d)
        sw = json.load(open(fx["sweep"])); json.dump(dict(sw, state_sha256="x", pool_sha256="y"), open(fx["sweep"], "w"))
        html, data, rec = SD.build(fx, date="2026-10-21")
        self.assertTrue(data["band_config"].startswith("season sweep of "), data["band_config"])


class LeagueTab(unittest.TestCase):
    """Owner 2026-10-23, Build 1: the League tab — every team's cumulative categories, sortable, with a computed power ranking."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, record):
        if record is not None:
            self.fx["league"] = os.path.join(self.d, "league_table.json")
            with open(self.fx["league"], "w") as f:
                json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p

    def test_default_paths_name_the_days_league_record_and_an_absent_one_builds(self):
        self.assertTrue(SD.default_paths("2026-10-22")["league"].endswith(os.path.join("report", "league", "league_2026-10-22.json")))
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertIsNone(data["league_table"])
        self.assertEqual(rec["panes"], 7)

    def test_the_tab_lists_twelve_teams_in_power_order_with_my_row_marked_and_rank_badges(self):
        p = self.page(league_record())
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = league_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertEqual(len(dom["teams"]), 12)
        self.assertEqual(dom["teams"], [x["team"] for x in league_record()["power"]])   # default order: power rank
        self.assertEqual(dom["mine"], ["Team 10"])
        self.assertEqual(len(dom["badges"]), 9)
        self.assertEqual(dom["badges"][8], "3")      # Team 10's TO rank: tov 20-k, fewest first -> Team 12 1st, 11 2nd, 10 3rd
        for s in ("Power", "all-play", "M10", "week 1", "to date"):
            self.assertIn(s, dom["text"])

    def test_every_category_column_sorts_on_a_click_turnovers_ascending(self):
        p = self.page(league_record())
        self.assertEqual(league_dom(p, clicks=("TO",))["teams"][0], "Team 12")     # fewest turnovers first
        self.assertEqual(league_dom(p, clicks=("PTS",))["teams"][0], "Team 12")    # most points first
        self.assertEqual(league_dom(p, clicks=("PTS", "PTS"))["teams"][0], "Team 1")
        self.assertEqual(league_dom(p, clicks=("REB",))["teams"][0], "Team 1")     # reb = 50 + (13 - k)
        self.assertEqual(league_dom(p, clicks=("FG%",))["teams"][0], "Team 12")    # (40+k)/(100+k) rises with k

    def test_the_power_card_orders_by_all_play_and_the_page_fits_a_phone(self):
        p = self.page(league_record())
        dom = league_dom(p, width=400)
        self.assertEqual(dom["errors"], [])
        self.assertEqual(dom["power"], [x["team"] for x in league_record()["power"]])
        self.assertLessEqual(dom["page_overflow"], 0)

    def standings(self, mismatches=()):
        """Owner 2026-10-26: league_table.py's standings block (Yahoo's rank order is Team 12 first)."""
        teams = [f"Team {i}" for i in range(12, 0, -1)]
        rows = [dict(rank=i + 1, team=t, seat=int(t.split()[1]), manager="M" + t.split()[1], mine=t == "Team 10", w=9 - i // 2, l=i // 2,
                     t=0, pct=(9 - i // 2) / 9, seed=i + 1 if i < 8 else None, waiver=12 - i, faab=500,
                     vs_line=(4.5 - i if i < 8 else -(i - 7.5))) for i, t in enumerate(teams)]
        return dict(pull="pull_2026-10-21.json", pull_date="2026-10-21", playoff_teams=8, rows=rows,
                    check=dict(finished_weeks=[1], teams_checked=12, mismatches=list(mismatches)))

    def test_the_standings_card_lists_yahoos_order_with_the_playoff_line_under_eighth(self):
        rec = league_record(); rec["standings"] = self.standings()
        dom = league_dom(self.page(rec))
        self.assertEqual(dom["errors"], [])
        self.assertEqual(dom["standings"], [f"Team {i}" for i in range(12, 0, -1)])
        self.assertEqual(dom["cut"], ["Team 5"])            # the 8th row carries the line
        self.assertEqual(dom["st_mine"], ["Team 10"])
        for s in ("Standings", "W–L–T", "waiver", "playoff line", "2026-10-21", "matches"):
            self.assertIn(s, dom["st_text"])

    def test_a_disagreement_with_yahoo_is_shown_on_the_card(self):
        rec = league_record(); rec["standings"] = self.standings([dict(team="Team 3", kit=[5, 4, 0], yahoo=[6, 3, 0])])
        dom = league_dom(self.page(rec))
        self.assertIn("Team 3", dom["st_text"]); self.assertIn("differs", dom["st_text"])

    def test_no_standings_says_so_and_the_tab_still_draws(self):
        rec = league_record(); rec["standings"] = None
        dom = league_dom(self.page(rec))
        self.assertEqual(dom["errors"], [])
        self.assertIn("No Yahoo standings pinned", dom["st_text"])
        self.assertEqual(len(dom["teams"]), 12)

    def test_no_record_draws_the_tab_with_a_zero_state(self):
        dom = league_dom(self.page(None))
        self.assertEqual(dom["errors"], [])
        self.assertIn("No league record", dom["text"])


class WeekMatchupData(unittest.TestCase):
    """Owner 2026-10-21: the Today tab carries the week's categories; the record is an optional input."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def build(self):
        return SD.build(self.fx, date="2026-10-21")

    def test_default_paths_name_the_days_week_matchup_record(self):
        self.assertTrue(SD.default_paths("2026-10-22")["week_matchup"].endswith(
            os.path.join("report", "briefs", "week_matchup_2026-10-22.json")))

    def test_the_record_is_embedded_verbatim(self):
        self.fx["week_matchup"] = os.path.join(self.d, "wm.json")
        with open(self.fx["week_matchup"], "w") as f:
            json.dump(week_matchup_record(), f)
        html, data, rec = self.build()
        self.assertEqual(data["week_matchup"]["cats"][3]["me_final"], 503.5)
        self.assertIs(rec["inputs"]["week_matchup"]["present"], True)

    def test_absent_record_builds_with_none(self):
        self.fx["week_matchup"] = os.path.join(self.d, "none.json")
        html, data, rec = self.build()
        self.assertIsNone(data["week_matchup"])


@unittest.skipUnless(RENDER_OK, RENDER_WHY)
class WeekMatchupCard(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, record):
        if record is not None:
            self.fx["week_matchup"] = os.path.join(self.d, "wm.json")
            with open(self.fx["week_matchup"], "w") as f:
                json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p

    def test_the_card_leads_today_with_actuals_and_faded_projections(self):
        p = self.page(week_matchup_record())
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = today_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertIn("Week 1 categories", dom["first"])
        self.assertEqual(dom["proj"], 18)                       # my final and their final, nine categories
        self.assertNotEqual(dom["proj_color"], dom["ink_color"])  # faded: the projection wears its own color
        for s in ("FG%", "BLK", "TO", "0.493", "503.5", "THEM", "2–7–0", "through 2026-10-20"):
            self.assertIn(s, dom["text"])
        self.assertIn("Bench Guy", dom["text"])                 # who finishes next, while nobody has
        self.assertIn("2026-10-23", dom["text"])

    def test_pickups_name_the_drop_the_adds_their_flips_and_a_missed_game(self):
        dom = today_dom(self.page(week_matchup_record(RAN)))
        self.assertEqual(dom["errors"], [])
        for s in ("Bench Guy", "Free Agent", "BLK", "Hurt Guy", "2026-10-20", "154"):
            self.assertIn(s, dom["text"])

    def test_an_active_player_with_no_pool_row_is_named_as_not_counted(self):
        r = week_matchup_record(); r["unpooled_active"] = ["Nobody Pooled"]
        dom = today_dom(self.page(r))
        self.assertIn("Not counted", dom["text"]); self.assertIn("Nobody Pooled", dom["text"])

    def test_no_record_says_so_and_the_page_still_draws(self):
        p = self.page(None)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        self.assertIn("No week-to-date record", today_dom(p)["text"])

    # ---- A and D (owner 2026-10-21): the card says where its to-date column and its pickup pool came from
    def test_yahoos_totals_are_named_as_the_source_and_the_rebuild_agreement_is_stated(self):
        r = week_matchup_record()
        r["to_date_source"] = dict(source="yahoo", reason=None, rebuild_agrees=True, differences=[],
                                   yahoo_games_remaining=dict(me=32, opp=33))
        dom = today_dom(self.page(r))
        self.assertEqual(dom["errors"], [])
        self.assertIn("Yahoo's scoreboard", dom["text"])
        self.assertIn("rebuild agrees on all 11", dom["text"])
        # 2026-10-26 (wording pass, item 10): the figures stay visible in the short line; the sentence is the hover
        # owner 2026-12-18 (card "Label both counts"): each count says what it counts, so the gap explains itself
        self.assertIn("(best lineup) · Yahoo, as set: 32 v 33", dom["text"])
        self.assertNotIn("(Yahoo: 32 v 33)", dom["text"])
        self.assertNotIn("rebuilt from box scores", dom["text"])

    def test_an_info_mark_opens_its_full_text_inline_on_a_tap_and_closes_on_a_second(self):
        r = week_matchup_record()
        r["to_date_source"] = dict(source="yahoo", reason=None, rebuild_agrees=True, differences=[],
                                   yahoo_games_remaining=dict(me=32, opp=33))
        p = self.page(r)
        one = info_tap(p, 1)
        self.assertEqual(one["errors"], [])
        self.assertTrue(one["full"])
        self.assertEqual(one["expanded"], "true")
        self.assertIn(one["full"], one["text"])
        two = info_tap(p, 2)
        self.assertEqual(two["expanded"], "false")
        self.assertNotIn(two["full"], two["text"])

    def test_an_info_mark_opens_from_the_keyboard(self):
        r = week_matchup_record()
        r["to_date_source"] = dict(source="yahoo", reason=None, rebuild_agrees=True, differences=[],
                                   yahoo_games_remaining=dict(me=32, opp=33))
        k = info_tap(self.page(r), 1, key="Enter")
        self.assertEqual(k["errors"], [])
        self.assertIn(k["full"], k["text"])

    def test_a_rebuild_difference_is_named_stat_by_stat(self):
        r = week_matchup_record()
        r["to_date_source"] = dict(source="yahoo", reason=None, rebuild_agrees=False,
                                   differences=[dict(side="me", stat="pts", yahoo=15, rebuild=13)],
                                   yahoo_games_remaining=dict(me=32, opp=33))
        self.assertIn("you PTS Yahoo 15, rebuild 13", today_dom(self.page(r))["text"])

    def test_a_rebuild_fallback_says_why(self):
        r = week_matchup_record()
        r["to_date_source"] = dict(source="rebuild", reason="no Yahoo pull file (pull_2026-10-21.json)",
                                   rebuild_agrees=None, differences=[], yahoo_games_remaining=None)
        text = today_dom(self.page(r))["text"]
        self.assertIn("rebuilt from box scores", text); self.assertIn("no Yahoo pull file", text)

    def test_the_yahoo_pool_names_every_player_it_did_not_score(self):
        k = dict(RAN, pool=dict(source="yahoo", listed=100, ordering="platform_rostered_rate_desc",
                                out=[dict(name="Out Man", team="ORL", status="O")],
                                unknown_status=[dict(name="Letter Man", team="MEM", status="D")],
                                not_projected=[dict(name="New Guy", team="BOS", status=None)],
                                skipped=[dict(name="Held Man", team="BOS", status=None, reason="rostered in the league state")],
                                kit_pool_not_listed=67))
        k["top"] = [dict(k["top"][0], status="Q")] + k["top"][1:]
        text = today_dom(self.page(week_matchup_record(k)))["text"]
        for s in ("Yahoo's available-player list", "100 listed", "Out Man", "Letter Man (D)", "not tiered",
                  "New Guy", "Held Man", "67", "Free Agent (GSW) · Q"):
            self.assertIn(s, text)

    # ---- P1 (owner 2026-10-22, "Full build"): each category's chance, and free agents judged on this week's matchup
    def test_the_card_shows_each_categorys_chance_and_the_expected_categories(self):
        r = week_matchup_record()
        for i, c in enumerate(r["cats"]):
            c["p_win"] = 0.86 if c["cat"] == "BLK" else 0.5
        r["exp_cats"] = 4.86
        dom = today_dom(self.page(r))
        self.assertEqual(dom["errors"], [])
        for s in ("chance", "86%", "4.86"):
            self.assertIn(s, dom["text"])

    def test_the_this_week_scan_names_the_move_its_change_the_drops_share_and_the_season_cost(self):
        k = dict(week_matchup_record()["pickups"], this_week=TW)
        dom = today_dom(self.page(week_matchup_record(k)))
        self.assertEqual(dom["errors"], [])
        for s in ("Free Agent", "for Bench Guy", "+0.54", "BLK +0.43", "REB +0.12", "−0.03", "+0.012", "Idle Man"):
            self.assertIn(s, dom["text"])

    def test_the_this_week_scan_labels_a_thin_line_and_a_minutes_trend(self):
        # owner 2026-12-18 (council, "Labels and horizons"): Harris's 2 games and Gillespie's minutes, shown by the move
        k = dict(week_matchup_record()["pickups"], this_week=dict(TW, form={
            "Free Agent": dict(kind="thin", games=2),
            "Bench Guy": dict(kind="falling", games=20, last5=18.0, season=26.5)}))
        dom = today_dom(self.page(week_matchup_record(k)))
        self.assertEqual(dom["errors"], [])
        for s in ("2 games this season", "minutes down: 18.0 last 5 v 26.5"):
            self.assertIn(s, dom["text"])

    def test_the_this_week_scan_says_when_to_make_each_move(self):
        # owner 2026-11-16 ("Price both timings"): a same-day swap is labelled, and the other timing's starts shown
        rows = [dict(TW["rows"][0], timing="same day", games=4, other_timing=dict(timing="after tonight", d_exp=0.4, games=3)),
                dict(TW["rows"][1], timing="after tonight")]
        k = dict(week_matchup_record()["pickups"], this_week=dict(TW, rows=rows))
        dom = today_dom(self.page(week_matchup_record(k)))
        self.assertEqual(dom["errors"], [])
        for s in ("4 · today", "3 if after tonight", "2 · from tomorrow"):
            self.assertIn(s, dom["text"])

    def test_the_free_agent_notice_names_the_add_the_drop_and_the_gap(self):
        # owner 2026-10-22: "if there is a valuable player available in the free agent pull, make this notice to me on
        # the Today tab"
        r = week_matchup_record()
        r["fa_notice"] = dict(rows=[dict(add="Big Pickup", team="LAL", drop="Bench Guy", gap=2.4)],
                              this_week=dict(add="Week Rental", drop="Bench Guy", d_exp=0.34), gap=1.0, d_exp=0.1)
        dom = today_dom(self.page(r))
        self.assertEqual(dom["errors"], [])
        for s in ("Worth a look", "Big Pickup (LAL)", "for Bench Guy", "+2.40", "Week Rental", "+0.34"):
            self.assertIn(s, dom["text"])

    def test_no_notice_card_when_nothing_passes_either_bar(self):
        r = week_matchup_record()
        r["fa_notice"] = dict(rows=[], this_week=None, gap=1.0, d_exp=0.1)
        dom = today_dom(self.page(r))
        self.assertEqual(dom["errors"], [])
        self.assertNotIn("Worth a look", dom["text"])

    def test_the_wording_pass_shortens_today_and_free_agents_and_keeps_every_definition(self):
        # owner 2026-10-26 (item 10, "Build all 12 lines as proposed"): the visible notes shrink to the proposed lines;
        # every definition they carried is still on the page as a hover title or inside a closed toggle
        r = board_record()
        r["pickups"] = dict(r["pickups"], this_week=TW)
        r["to_date_days"] = []                                               # T1: no box-score day yet this week
        r["to_date_source"] = dict(source="rebuild", reason="Yahoo's week 2 totals could not be read: unreadable makes/attempts value '/'",
                                   rebuild_agrees=None, differences=[], yahoo_games_remaining=None)
        r["fa_notice"] = dict(rows=[dict(add="Big Pickup", team="LAL", drop="Bench Guy", gap=2.4)],
                              this_week=dict(add="Week Rental", drop="Bench Guy", d_exp=0.34), gap=1.0, d_exp=0.1)
        p = self.page(r)
        t = visible_dom(p, "Today", "pane-today")
        self.assertEqual(t["errors"], [])
        tx, hover = t["text"], " ".join(t["titles"])
        self.assertNotIn("through —", tx)                                        # T1 defect
        self.assertNotIn("player rows rebuilt from box scores", tx)              # T1
        self.assertIn("Score = categories led to date · — = no game yet", tx)    # T2
        self.assertIn("schedule file carries dates only", hover)
        self.assertNotIn("Season gap = the free agent", tx)                       # T3
        self.assertIn("Season gap = the free agent", hover)
        self.assertIn("Projected ", tx); self.assertNotIn("(W–L–T)", tx); self.assertNotIn("Expected categories this week", tx)   # T4
        self.assertIn(" · games left ", tx)                                       # the fixture carries no exp_cats
        self.assertIn("Best adds this week", tx)                                   # T5
        self.assertNotIn("whose drop helps most", tx); self.assertIn("whose drop helps most", hover)
        self.assertIn("Dropping with nobody added", tx)                            # T6: names and figures stay
        self.assertNotIn("A positive figure means", tx); self.assertIn("A positive figure means", hover)
        self.assertNotIn("the sum of the nine changes", tx); self.assertIn("the sum of the nine changes", hover)    # T7
        self.assertIn("To date rebuilt from box scores (Yahoo's totals not posted yet)", tx)                    # T8
        self.assertNotIn("at most ten a day", tx); self.assertIn("at most ten a day", hover)
        self.assertIn("Model bands:", tx); self.assertNotIn("Structural band (standing sweep)", tx)            # T9
        self.assertIn("TEAM_WEEK_SHOCK is FRAGILE", hover)
        f = visible_dom(p, "Free Agents", "pane-fa")
        self.assertEqual(f["errors"], [])
        fx, fhover = f["text"], " ".join(f["titles"])
        self.assertIn("IL counts 0 · z screen, not the simulator", fx)            # F2
        self.assertNotIn("owner rule D-IS-8", fx); self.assertIn("owner rule D-IS-8", fhover)
        self.assertNotIn("Per-category z-scores come from", fx)                   # F3: inside a closed toggle
        self.assertTrue(any((not op) and "Per-category z-scores come from" in body for op, body in f["details"]))

    # 2026-11-06: the FA tab's this-week note left with the week sort (owner, "remove this"); its one-line test went with it

    def test_the_positions_recount_as_drops_and_adds_are_ticked(self):
        # owner 2026-10-26 (item 3): the header counts follow the picked move. The board row's pos is Yahoo's
        # eligibility (equal for 14/14 rostered and 87/87 board free agents on 10/26). Fixture: Alpha Man PG and
        # Bench Guy PF are mine; Other FA is an SF. Drop Bench Guy, add Other FA -> PF 1->0, SF 0->1, F stays 1.
        b = json.load(open(self.fx["board"]))
        b["board"].append(dict(rank=4, name="Other FA", team="LAL", pos="SF", gp=70.0, z_adj=5.0, z_total=5.0,
                               z={c: 0.5 for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]}))
        json.dump(b, open(self.fx["board"], "w"))
        p = self.page(week_matchup_record())
        before = fa_positions_dom(p)
        self.assertEqual(before["errors"], [])
        self.assertIn("PF(1)", before["text"].replace(" ", ""))
        after = fa_positions_dom(p, tick=("Bench Guy", "Other FA"))
        self.assertEqual(after["errors"], [])
        t = after["text"].replace(" ", "")
        self.assertIn("PF(1→0)", t); self.assertIn("SF(0→1)", t)
        self.assertIn("PG(1)", t)                    # untouched counts stay plain
        self.assertIn("F(1)", t)                     # a forward out, a forward in: the family count holds

    def test_free_agents_are_season_z_only_with_no_sort_control_or_week_notes(self):
        # owner 2026-11-06 ("remove this and make it zscore season outlook ... so that the player fields are equal"):
        # supersedes the 2026-10-22 week sort — the rows are the I-drop shape, even with a this-week scan on record
        b = json.load(open(self.fx["board"]))
        b["board"].append(dict(rank=4, name="Other FA", team="LAL", pos="SF", gp=70.0, z_adj=5.0, z_total=5.0,
                               z={c: 0.5 for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]}))
        json.dump(b, open(self.fx["board"], "w"))
        k = dict(week_matchup_record()["pickups"], this_week=TW)
        p = self.page(week_matchup_record(k))
        dom = fa_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertIn("Other FA", dom["labels"][0])            # the higher z leads, whatever this week's scan says
        self.assertEqual(dom["labels"][0].strip(), "Other FA · SF · LAL · z 5.00")
        self.assertNotIn("+0.54", "".join(dom["labels"])); self.assertNotIn("min/g", "".join(dom["labels"]))
        for s in ("Sort: this week", "Sort: season z", "This week = ", "Status today:"):
            self.assertNotIn(s, dom["text"])
        self.assertFalse(dom["has_sort"])

    # ---- owner 2026-10-22 ("Live + pre-week"): the frozen forecast is labelled as such; a live tile sits beside it
    def test_the_odds_card_labels_the_frozen_forecast_and_adds_the_live_tile(self):
        c = json.load(open(self.fx["calibration"])); c["weeks"]["1"]["recorded_at"] = "2026-10-15T20:26:51Z"
        json.dump(c, open(self.fx["calibration"], "w"))
        r = week_matchup_record()
        for x in r["cats"]:
            x["p_win"] = 0.5
        r["exp_cats"], r["p_5plus"] = 4.5, 0.5
        dom = today_dom(self.page(r))
        self.assertEqual(dom["errors"], [])
        for s in ("pre-week forecast", "recorded 2026-10-15", "60.7%", "4.50", "now", "5+ of 9: 50.0%", "independent"):
            self.assertIn(s, dom["text"])
        self.assertNotIn("win week 1", dom["text"].lower().replace("pre-week", ""))

    def test_without_a_live_record_the_live_tile_says_so(self):
        dom = today_dom(self.page(None))
        self.assertEqual(dom["errors"], [])
        self.assertIn("no live record this morning", dom["text"])
        self.assertIn("pre-week forecast", dom["text"])

    def test_the_fantasybot_card_no_longer_calls_the_frozen_figure_live(self):
        html, _, _ = SD.build(self.fx, date="2026-10-21")
        self.assertNotIn("P(win week) — our simulator", html)

    def test_a_malformed_record_shows_its_error_on_the_card_and_every_tab_still_draws(self):
        bad = week_matchup_record(); bad["cats"] = None
        p = self.page(bad)
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertIn("could not be drawn", today_dom(p)["text"])



def form_record():
    """form_board.py-shaped record (owner 2026-10-23): minutes, starts, role and per-36 rates per player from the box scores."""
    def row(name, nba, owner, seat, mine, fa, slot, games, mpg, starts, role, pts36, trend=None):
        return dict(name=name, yahoo_name=name, owner=owner, seat=seat, mine=mine, fa=fa, slot=slot, status=None, nba=nba,
                    games=games, mpg=mpg, starts=starts, role=role, minutes=[mpg] * games if games else [],
                    per36=dict(pts=pts36, reb=5.0, ast=3.0, stl=1.0, blk=0.5, tpm=2.0, tov=2.0) if games else {},
                    per_game=dict(pts=round(pts36 * mpg / 36, 2), reb=5.0, ast=3.0, stl=1.0, blk=0.5, tpm=2.0, tov=2.0) if games else {},
                    totals=dict(pts=round(pts36 * mpg / 36 * games), reb=5 * games, ast=3 * games, stl=1 * games, blk=games // 2, tpm=2 * games, tov=2 * games) if games else {},
                    fg=dict(made=5, att=10, pct=0.5 if games else None), ft=dict(made=2, att=2, pct=1.0 if games else None),
                    last3_mpg=None, prior_mpg=None, trend=trend)
    rows = [row("Their Star", "NYK", "THEM", 11, False, False, "C", 1, 40.0, 1, "starter", 27.0),
            row("Alpha Man", "DEN", "MY TEAM", 10, True, False, "PG", 2, 33.0, 2, "starter", 19.6),
            row("Free Agent", "GSW", None, None, False, True, None, 1, 20.0, 0, "bench", 18.0),
            row("Bench Guy", "DAL", "MY TEAM", 10, True, False, "BN", 1, 12.0, 0, "bench", 12.0),
            row("Hurt FA", "MIA", None, None, False, True, None, 0, None, 0, None, None)]
    return dict(date="2026-10-21", window=["2026-10-20", "2026-10-21"], league_state_as_of="2026-10-19", pull="pull_2026-10-21.json",
                rows=rows, fa_unresolved=["Nobody Known"], unpooled_with_games=["Mystery Man"],
                counts=dict(rostered=3, free_agents=2, with_games=4, no_game=1, days=2),
                method=dict(source="box scores", rate_base=36, trend_min_games=4, trend_min=6.0, role="starter flag",
                            not_a_projection="the season line stays the per-game line"),
                inputs=dict(actuals={}, state=None, pull=None, pool=None))


def form_dom(html_path, clicks=(), view=None, width=1280):
    """The minutes card on the Movers pane read in the browser; clicks = header labels to click in order; view = the filter."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(viewport=dict(width=width, height=900)); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.evaluate("() => document.querySelector('nav.tabs button[data-tab=draft]').click()")
            if view:
                pg.evaluate("(v) => { const s=document.getElementById('fm-view'); s.value=v; s.dispatchEvent(new Event('change')); }", view)
            for c in clicks:
                pg.evaluate("(c) => { const th=[...document.querySelectorAll('#fm-table th')].find(x=>x.textContent.replace(/[ ↑↓]/g,'')===c); th.click(); }", c)
            q = lambda js: pg.evaluate(js)
            return dict(errors=errs,
                text=q("() => { const m=document.getElementById('pane-draft'); return m? m.textContent : null }"),
                names=q("() => [...document.querySelectorAll('#fm-table tr td.name')].map(x=>x.dataset.name)"),
                mine=q("() => [...document.querySelectorAll('#fm-table tr.mine td.name')].map(x=>x.dataset.name)"),
                fa_text=q("() => { const m=document.getElementById('pane-fa'); return m? m.textContent : null }"),
                stamp=q("() => { const e=document.getElementById('hstamp'); return e? e.textContent+' | '+e.title : null }"),
                page_overflow=q("() => document.documentElement.scrollWidth - window.innerWidth"))
        finally:
            b.close()


class FormCard(unittest.TestCase):
    """Owner 2026-10-23: the minutes & role board on the Movers tab, my rows marked, sortable, with a view filter; the
    Free Agents list shows each free agent's minutes per game."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, record):
        if record is not None:
            self.fx["form"] = os.path.join(self.d, "form.json")
            with open(self.fx["form"], "w") as f:
                json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p

    def test_default_paths_name_the_days_form_record_and_an_absent_one_builds(self):
        self.assertTrue(SD.default_paths("2026-10-22")["form"].endswith(os.path.join("report", "form", "form_2026-10-22.json")))
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertIsNone(data["form"])
        p = self.page(None)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        self.assertIn("No minutes record", form_dom(p)["text"])

    def test_the_card_lists_players_by_minutes_with_my_rows_marked(self):
        p = self.page(form_record())
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = form_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertEqual(dom["names"], ["Their Star", "Alpha Man", "Free Agent", "Bench Guy", "Hurt FA"])   # mpg desc, no-game last
        self.assertEqual(dom["mine"], ["Alpha Man", "Bench Guy"])
        for s in ("Minutes & role", "33.0", "S 2/2", "B 0/1", "2026-10-20", "per-36", "Nobody Known", "Mystery Man"):
            self.assertIn(s, dom["text"])
        self.assertIn("Updated ", dom["stamp"]); self.assertIn("generated 20", dom["stamp"])   # the build time, top right
        self.assertLessEqual(dom["page_overflow"], 0)

    def test_headers_sort_and_the_view_filters_to_mine_or_free_agents(self):
        p = self.page(form_record())
        self.assertEqual(form_dom(p, clicks=("g",))["names"][0], "Alpha Man")                 # games desc: 2 first
        self.assertEqual(form_dom(p, clicks=("PTS",))["names"][0], "Their Star")              # per-36 pts desc: 27.0
        self.assertEqual(form_dom(p, clicks=("player",))["names"][0], "Alpha Man")           # name asc
        self.assertEqual(form_dom(p, view="mine")["names"], ["Alpha Man", "Bench Guy"])
        self.assertEqual(form_dom(p, view="fa")["names"], ["Free Agent", "Hurt FA"])

    def test_the_free_agent_list_no_longer_shows_minutes_per_game(self):
        # owner 2026-11-06 ("so that the player fields are equal"): the minutes note left the Free Agents rows; the
        # Movers tab keeps minutes per game (the 2026-10-23 feature's own pane)
        p = self.page(form_record())
        self.assertNotIn("min/g", form_dom(p)["fa_text"])
        self.assertIn("20.0", form_dom(p)["text"] if "text" in form_dom(p) else "20.0")



def score_record():
    """score_week.py-shaped record (owner 2026-10-24): week 1's morning P(win) graded against the finals."""
    cats = ["FG%", "FT%", "3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO"]
    day = {c: dict(p=0.7, outcome=1.0, brier=0.09, lead="me", baseline_brier=0.0) for c in cats}
    wk = dict(week=1, window=["2026-10-20", "2026-10-25"], team="MY TEAM", opponent="KEVIN ELEVEN DOUBLES",
              result=dict(won=cats[:5], lost=cats[5:8], tied=cats[8:]), days={"2026-10-22": day, "2026-10-23": day},
              by_day={"2026-10-22": dict(n=9, brier=0.09, baseline_brier=0.0), "2026-10-23": dict(n=9, brier=0.09, baseline_brier=0.0)},
              by_cat={c: dict(n=2, brier=0.09, baseline_brier=0.0, outcome=1.0) for c in cats},
              reliability=[dict(bin="0.6-0.8", n=18, mean_p=0.7, hit_rate=1.0)] + [dict(bin=b, n=0, mean_p=None, hit_rate=None) for b in ("0.0-0.2", "0.2-0.4", "0.4-0.6", "0.8-1.0")],
              n_forecasts=18, brier=0.09, baseline_brier=0.0, skill=-0.09, days_scored=["2026-10-22", "2026-10-23"],
              days_missing=["2026-10-20", "2026-10-21", "2026-10-24", "2026-10-25"], method=dict(outcome="won 1, tied 0.5, lost 0"),
              inputs=dict(week_file="abc", cards={}), scored_at="2026-10-26T12:05:00Z")
    return dict(weeks={"1": wk})


def week_dom(html_path, width=1280):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(viewport=dict(width=width, height=900)); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.evaluate("() => document.querySelector('nav.tabs button[data-tab=week]').click()")
            q = lambda js: pg.evaluate(js)
            return dict(errors=errs, text=q("() => document.getElementById('pane-week').textContent"),
                        rows=q("() => [...document.querySelectorAll('#sc-table tr td.wk')].map(x=>x.textContent)"),
                        page_overflow=q("() => document.documentElement.scrollWidth - window.innerWidth"))
        finally:
            b.close()


class Scorecard(unittest.TestCase):
    """Owner 2026-10-24: the Week tab shows how the morning card's P(win) scored against each finished week."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, record):
        if record is not None:
            self.fx["scores"] = os.path.join(self.d, "calibration_daily.json")
            with open(self.fx["scores"], "w") as f:
                json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p

    def test_default_paths_name_the_record_and_an_absent_one_builds_with_a_pending_line(self):
        self.assertTrue(SD.default_paths("2026-10-22")["scores"].endswith(os.path.join("report", "calibration_daily.json")))
        p = self.page(None)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = week_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertIn("How good were our daily win chances?", dom["text"]); self.assertIn("first finals", dom["text"])

    def test_a_scored_week_shows_brier_baseline_skill_and_missing_mornings(self):
        p = self.page(score_record())
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = week_dom(p)
        self.assertEqual(dom["errors"], []); self.assertEqual(dom["rows"], ["1"])
        for s in ("0.090", "0.000", "−0.090", "2 of 6 mornings", "5-3-1", "0.6-0.8", "18"):
            self.assertIn(s, dom["text"])
        self.assertLessEqual(dom["page_overflow"], 0)



class UnpooledAndNotStarted(unittest.TestCase):
    """Owner 2026-10-26: the Today tab names unpooled players; the League tab survives a week with no stats yet."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def build(self, league_patch=None, league_rec=None):
        if league_patch:
            st = json.load(open(self.fx["league_state"])); st.update(league_patch)
            json.dump(st, open(self.fx["league_state"], "w"))
        if league_rec is not None:
            self.fx["league"] = os.path.join(self.d, "league_table.json"); json.dump(league_rec, open(self.fx["league"], "w"))
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        return p, data

    def test_today_names_each_unpooled_player(self):
        p, data = self.build(dict(unpooled=[dict(player="Trevon Brazile", fantasy_team="THEM", seat=11, slot="BN", nba_team="DEN", status=None)]))
        self.assertEqual(data["league"]["unpooled"][0]["player"], "Trevon Brazile")
        self.assertEqual(DRC.check(p)["status"], "PASS")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b, exe, tried = DRC._launch(pw)
            try:
                pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.route(re.compile(r"^https?://"), lambda r: r.abort())
                pg.goto("file://" + os.path.abspath(p), wait_until="load")
                txt = pg.evaluate("() => document.getElementById('pane-today').textContent")
            finally:
                b.close()
        self.assertEqual(errs, [])
        self.assertIn("Not in the pool, not simulated: Trevon Brazile (THEM, BN)", txt)

    def test_league_tab_draws_a_not_started_week_without_error(self):
        rec = league_record()
        teams = {t: dict(x, totals=None, not_started=True, score=dict(wins=0, losses=0, ties=9)) for t, x in rec["weeks"][0]["teams"].items()}
        rec["weeks"].append(dict(week=2, window=["2026-10-26", "2026-11-01"], status="not_started", source="yahoo", pull="pull_2026-10-26.json", teams=teams))
        p, data = self.build(league_rec=rec)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = league_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertIn("week 2 not started", dom["text"])
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b, exe, tried = DRC._launch(pw)
            try:
                pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.route(re.compile(r"^https?://"), lambda r: r.abort())
                pg.goto("file://" + os.path.abspath(p), wait_until="load")
                pg.evaluate("() => document.querySelector('nav.tabs button[data-tab=league]').click()")
                pg.evaluate("() => { const s=document.querySelector('#pane-league select'); s.value='week'; s.dispatchEvent(new Event('change')); }")
                txt = pg.evaluate("() => document.getElementById('pane-league').textContent")
            finally:
                b.close()
        self.assertEqual(errs, []); self.assertIn("no stats yet", txt)


class FactNote(unittest.TestCase):
    """Owner 2026-12-29 ("1", fix plus warning; D-FC-1): the Today tab names the notes and clubs that the box scores contradict,
    on the morning page and the 3 PM page; silent when nothing was found, never silent when nothing was checked."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, rec=None, phase=None):
        fx = dict(self.fx, fact_check=os.path.join(self.d, "fact_check.json"))
        if rec is not None:
            json.dump(rec, open(fx["fact_check"], "w"))
        elif os.path.exists(fx["fact_check"]):
            os.remove(fx["fact_check"])
        html, data, _ = SD.build(fx, date="2026-10-21", phase=phase)
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b, exe, tried = DRC._launch(pw)
            try:
                pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.route(re.compile(r"^https?://"), lambda r: r.abort())
                pg.goto("file://" + os.path.abspath(p), wait_until="load")
                txt = pg.evaluate("() => { const e=document.querySelector('#pane-today #fact-note'); return e? e.textContent : null; }")
            finally:
                b.close()
        self.assertEqual(errs, [])
        return txt, data

    def rec(self, **k):
        return dict(dict(date="2026-10-21", windows=dict(played_days=7, idle_days=30, idle_club_games=10), notes=[], clubs=[], idle=[]), **k)

    CLUB = dict(player="Kris Dunn", fantasy_team="THEM", club="DEN", last="2026-10-20", listed={"pool": "LAC", "board": "LAC"})

    def test_default_paths_name_the_days_record(self):
        for phase in ("am", "pm"):          # the 3 PM page reads the morning's record: that run fetches no box scores
            self.assertTrue(SD.default_paths("2026-12-30", phase)["fact_check"].endswith(os.path.join("data", "season", "fact_check_2026-12-30.json")))

    def test_both_pages_name_the_finds(self):
        for phase in (None, "pm"):
            txt, data = self.page(self.rec(clubs=[self.CLUB]), phase)
            self.assertEqual(txt, "Notes or clubs to check (1)" + "playerthe tool saysthe box scores show"
                                  + "Kris Dunn (THEM)with LACplayed for DEN on 10-20" + "No figure on this page was changed for them.")

    def test_a_clean_day_adds_nothing_and_a_missing_record_is_said(self):
        self.assertIsNone(self.page(self.rec())[0])
        self.assertEqual(self.page()[0], "Notes and clubs were not checked against the box scores this morning.")
        self.assertEqual(self.page(self.rec(idle=None))[0], "Players who stopped playing were not looked for: ESPN's injury feed was not read today.")


class WordingPassTwo(unittest.TestCase):
    """Owner 2026-10-26 (item 4, "Build all 13 lines"): Board, Movers, Week and League notes shortened; every definition
    and name list they carried stays on the page as a hover; two lines that had become wrong now read true."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        j = lambda name, obj: (json.dump(obj, open(os.path.join(self.d, name), "w")), os.path.join(self.d, name))[1]
        b = json.load(open(self.fx["board"])); b["held"] = ["Jusuf Nurkic", "Jimmy Butler"]; self.fx["board"] = j("board2.json", b)
        sl = json.load(open(self.fx["season_lines"])); sl["players_with_games"] = 287; sl["unpooled_with_games"] = ["Alex Karaban", "Baba Miller"]
        self.fx["season_lines"] = j("lines2.json", sl)
        self.fx["form"] = j("form.json", form_record())
        self.fx["scores"] = j("scores.json", score_record())
        self.fx["matchup_live"] = j("ml.json", {"date": "2026-10-21", "week": 1, "my_left_to_play": 30, "opp_left_to_play": 37,
                                                "games_in_progress": False, "opp_team": "OPP", "my_team": "ME", "my_starters": [], "opp_starters": []})
        lr = league_record()
        lr["weeks"][0].update(status="finished", source="rebuild", score_source="week_1.json")
        lr["standings"] = dict(pull="pull_2026-10-21.json", pull_date="2026-10-21", playoff_teams=8,
                               rows=[dict(rank=i + 1, team=f"Team {i + 1}", seat=i + 1, manager=f"M{i + 1}", mine=i == 9, w=5, l=4, t=0,
                                          pct=0.556, seed=None, waiver=1, faab=500, vs_line=0.0) for i in range(12)],
                               check=dict(finished_weeks=[1], teams_checked=12, mismatches=[]))
        self.fx["league"] = j("league_table.json", lr)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.page = os.path.join(self.d, "deck.html")
        with open(self.page, "w", encoding="utf-8") as f:
            f.write(html)

    def check(self, tab, pane, gone, kept_in_hover, shown):
        v = visible_dom(self.page, tab, pane)
        self.assertEqual(v["errors"], [])
        hov = " ".join(v["titles"])
        for g in gone:
            self.assertNotIn(g, v["text"], f"{tab}: still visible: {g}")
        for k in kept_in_hover:
            self.assertIn(k, hov, f"{tab}: lost from the hovers: {k}")
        for s in shown:
            self.assertIn(s, v["text"], f"{tab}: missing: {s}")
        return v

    def test_board(self):
        self.check("Board", "pane-board", ["Held off the board: Jusuf Nurkic"], ["Jusuf Nurkic, Jimmy Butler"],
                   ["2 held off the board", "287 players"])

    def test_movers(self):
        # owner 2026-11-11: the Draft Check tab stands where Movers stood; the movers card and its notes are gone and
        # the minutes board sits below, collapsed, its "not a projection" note still inside
        v = self.check("Draft Check", "pane-draft", ["Unpooled with games", "carried as a per-category prior", "Season-line movers", "not a projection"],
                       [], ["No draft check on record yet", "MINUTES & ROLE"])
        self.assertEqual([o for o, _ in v["details"]][0], False)
        self.assertTrue(any("not a projection" in t for _, t in v["details"]))

    def test_week(self):
        v = self.check("Week", "pane-week", ["Brier = (p − outcome)²", "a calibrated card has hit rate", "not FantasyBot's"],
                       ["Brier = (p − outcome)²", "a calibrated card has hit rate", "not FantasyBot's"],
                       ["lower is better", "When we said X%", "never rewritten", "Monday's scoreboard intake"])
        self.assertNotIn("paste the scoreboard", v["text"] + " ".join(v["titles"]))

    def test_league(self):
        v = self.check("League", "pane-league", ["Luck = the actual category win rate", "Badge = rank of", "no Yahoo result for those weeks"],
                       ["Luck = the actual category win rate", "Badge = rank of"],
                       ["Power = all-play win rate", "Click a column to sort", "playoff line", "score from the week record"])
        self.assertNotIn("no Yahoo result", v["text"] + " ".join(v["titles"]))

class FaStatus(unittest.TestCase):
    """Owner 2026-10-28 (item 4): the Free Agents tab shows each unrostered row's status for the day, read the way the
    brief's waiver gate reads it (co_gm.fa_status: Yahoo's letter from the pinned available list, ESPN's feed for the
    rest, ESPN's return date for an Out). A day with neither pin says so; it never halts the deck."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def pins(self, yahoo, espn):
        y = os.path.join(self.d, "pull.json"); e = os.path.join(self.d, "espn.json")
        json.dump({"free_agents": {"freeAgents": yahoo}}, open(y, "w"))
        json.dump({"date": "2026-10-21", "rows": espn}, open(e, "w"))
        self.fx.update(yahoo_pull=y, espn_injuries=e)

    def test_default_paths_name_the_days_two_status_pins(self):
        p = SD.default_paths("2026-10-21")
        self.assertTrue(p["yahoo_pull"].endswith(os.path.join("data", "source", "flaim", "pull_2026-10-21.json")))
        self.assertTrue(p["espn_injuries"].endswith(os.path.join("data", "status", "espn_injuries_2026-10-21.json")))

    def test_each_free_agent_carries_the_days_status_and_rostered_rows_do_not(self):
        self.pins([{"name": "Free Agent", "status": "O"}],
                  [{"player": "Free Agent", "status": "Out", "return_date": "2026-10-23"},
                   {"player": "Alpha Man", "status": "Out", "return_date": "2026-12-01"}])
        _, data, rec = SD.build(self.fx, date="2026-10-21")
        s = data["fa_status"]["by"]
        self.assertEqual((s["Free Agent"]["code"], s["Free Agent"]["source"], s["Free Agent"]["return_date"],
                          s["Free Agent"]["short_out"]), ("O", "yahoo", "2026-10-23", True))
        self.assertNotIn("Alpha Man", s)
        self.assertEqual(data["fa_status"]["sources"], {"yahoo": True, "espn": True})
        self.assertTrue(rec["inputs"]["yahoo_pull"]["sha256"])

    def test_no_pins_builds_with_no_status_and_records_them_absent(self):
        _, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertIsNone(data["fa_status"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_tab_draws_the_status_beside_the_row(self):
        self.pins([], [{"player": "Free Agent", "status": "Out", "return_date": "2026-10-23"},
                       {"player": "Bench Guy", "status": "Day-To-Day", "return_date": "2026-10-21"}])
        html, _, _ = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertIn("Out (ESPN), earliest return 2026-10-23", res["panes"]["fa"])   # owner 2026-11-11: a floor, not a forecast
        self.assertNotIn("Day-To-Day (ESPN), back", res["panes"]["fa"])   # a day-to-day return date is today: not shown
        # owner 2026-11-06 ("sink out to the bottom"): the Out free agent (z 2.00) sits below the available one with the lower z
        b = json.load(open(self.fx["board"]))
        b["board"].append(dict(rank=4, name="Lesser FA", team="LAL", pos="SF", gp=70.0, z_adj=-3.0, z_total=-3.0,
                               z={c: -0.3 for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]}))
        json.dump(b, open(self.fx["board"], "w"))
        html, _, _ = SD.build(self.fx, date="2026-10-21"); open(p, "w", encoding="utf-8").write(html)
        labels = fa_dom(p)["labels"]
        self.assertIn("Lesser FA", labels[0]); self.assertIn("Free Agent", labels[-1]); self.assertIn("Out (ESPN)", labels[-1])
        self.assertNotIn("Status today:", res["panes"]["fa"])   # 2026-11-06: the note left the tab; the chips carry the status

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_a_day_with_no_pins_says_so_on_the_tab(self):
        html, _, _ = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertNotIn("No status pinned for the day", res["panes"]["fa"])   # 2026-11-06: the status note left the tab


class AfternoonRefresh(unittest.TestCase):
    """Owner 2026-10-28 ("Rebuild, flag morning parts"): the 3 PM run rebuilds the deck from its fresh rosters and status
    (--phase pm) and publishes it; the Today tab says the lineup, waiver pairs and title odds are the 5 AM run's. The
    afternoon page is written as deck_<date>_pm.html beside the morning's, which stays as it was."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d); self.out = os.path.join(self.d, "out")
        self._build = SD.build; self._refresh = SD.afternoon_lineup_refresh
        SD.afternoon_lineup_refresh = lambda date, briefs_dir=None: (None, "not run in this test")   # never the kit's briefs folder

    def tearDown(self):
        SD.build = self._build; SD.afternoon_lineup_refresh = self._refresh

    def test_the_afternoon_build_carries_its_phase_and_the_morning_build_does_not(self):
        _, pm, _ = SD.build(self.fx, date="2026-10-21", phase="pm")
        _, am, _ = SD.build(self.fx, date="2026-10-21")
        self.assertEqual(pm["refresh"]["phase"], "pm")
        self.assertNotIn("refresh", am)

    def test_a_player_dropped_since_the_morning_is_marked_on_his_morning_lines(self):
        # owner 2026-11-06 ("why does Today still show Matkovic?" -> "please build it"): the afternoon roster lost Bench
        # Guy; the 5 AM brief's today row still names him. The afternoon page marks the row; the morning page does not.
        lg = json.load(open(self.fx["league_state"]))
        lg["teams"][0]["players"] = [p for p in lg["teams"][0]["players"] if p["player"] != "Bench Guy"]
        json.dump(lg, open(self.fx["league_state"], "w"))
        b = json.load(open(self.fx["brief"])); b["today"].append(["Bench Guy", "DAL", "vs SAC", None, 1.0, 3]); b["lineup"].append(["Util", "Bench Guy"])
        json.dump(b, open(self.fx["brief"], "w"))
        html, data, rec = SD.build(self.fx, date="2026-10-21", phase="pm")
        self.assertEqual(data["refresh"]["gone"], ["Bench Guy"])
        p = os.path.join(self.d, "pm.html"); open(p, "w", encoding="utf-8").write(html)
        dom = visible_dom(p, "Today", "pane-today")
        self.assertEqual(dom["errors"], [])
        self.assertEqual(dom["text"].lower().count("no longer on your roster"), 3)   # the today row, the lineup row, the note
        self.assertIn("No longer on your roster since the 5 AM run (their morning lines are marked): Bench Guy", dom["text"])
        html_am, data_am, _ = SD.build(self.fx, date="2026-10-21")
        self.assertNotIn("refresh", data_am)
        p2 = os.path.join(self.d, "am.html"); open(p2, "w", encoding="utf-8").write(html_am)
        self.assertNotIn("no longer on your roster", visible_dom(p2, "Today", "pane-today")["text"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_afternoon_bench_line_reads_the_same_record_as_its_lineup_rows(self):
        # owner 2026-12-14 (screenshot: Collin Gillespie at G and on "Bench:"): the 5 AM brief benched Bench Guy and
        # started Alpha Man; by 3 PM the afternoon record has them the other way round. The lineup rows already read
        # the afternoon record; the Bench line read the morning brief, so one name stood in both. Both read one record.
        b = json.load(open(self.fx["brief"])); b["bench"] = ["Bench Guy"]
        json.dump(b, open(self.fx["brief"], "w"))
        wm = week_matchup_record(); wm["phase"] = "pm"
        wm["lineup_today"] = dict(wm.get("lineup_today") or {}, slots={"Bench Guy": "PG", "Alpha Man": "BN"})
        p_wm = os.path.join(self.d, "wm_pm.json"); json.dump(wm, open(p_wm, "w"))
        html, data, _ = SD.build(dict(self.fx, week_matchup=p_wm), date="2026-10-21", phase="pm")
        self.assertTrue(data["refresh"]["lineup_refreshed"])
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        text = visible_dom(p, "Today", "pane-today")["text"]
        self.assertIn("Bench: Alpha Man", text)
        self.assertNotIn("Bench: Bench Guy", text)
        # the morning page keeps the brief's bench
        html_am, _, _ = SD.build(self.fx, date="2026-10-21")
        p2 = os.path.join(self.d, "am.html"); open(p2, "w", encoding="utf-8").write(html_am)
        self.assertIn("Bench: Bench Guy", visible_dom(p2, "Today", "pane-today")["text"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_an_empty_start_sit_card_names_each_bench_player_and_why(self):
        # owner 2026-12-14 (pick "Name who and why"): "No bench player with a game today fits a starter's slot" read
        # wrong when the bench player had a game but was Out (Queta). The card names each bench player and the reason.
        st = json.load(open(self.fx["status"])); st["rows"][0]["availability"] = 0.0
        json.dump(st, open(self.fx["status"], "w"))
        wm = week_matchup_record(); wm["phase"] = "pm"
        wm["lineup_today"] = dict(date="2026-10-21", games_today=True, moves=[], replacements={},
                                  slots={"Alpha Man": "BN", "Bench Guy": "BN"})
        p_wm = os.path.join(self.d, "wm_pm.json"); json.dump(wm, open(p_wm, "w"))
        html, data, _ = SD.build(dict(self.fx, week_matchup=p_wm), date="2026-10-21", phase="pm")
        self.assertEqual(data["swap_grid"], []); self.assertIsNone(data["swap_keep"])
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        text = visible_dom(p, "Today", "pane-today")["text"]
        self.assertIn("No bench player can play today: Alpha Man Out, Bench Guy no game — nothing to swap.", text)
        self.assertNotIn("No bench player with a game today", text)

    def three_pm_roster_fixture(self):
        # D-HO-1 (owner 2026-12-15, "proceed with Fixes #'s 2 - 6"): the 3 PM page's Today's games table listed the 5 AM
        # roster. Here, after 5 AM, New Guy was added (BN, LAL) and Alpha Man went to IL; the 5 AM brief lists only Alpha.
        lg = json.load(open(self.fx["league_state"]))
        me = lg["teams"][0]["players"]
        me[0]["slot"] = "IL"
        me.append(dict(player="New Guy", slot="BN", status=None, positions=["SF"], yahoo_nba_team="LAL"))
        json.dump(lg, open(self.fx["league_state"], "w"))
        b = json.load(open(self.fx["brief"])); b["today"] = [["Alpha Man", "DEN", "@ LAL", None, 1.0, 3]]
        json.dump(b, open(self.fx["brief"], "w"))
        g = os.path.join(self.d, "games.csv")
        open(g, "w").write("date,visitor,home\n2026-10-21,DEN,LAL\n2026-10-23,LAL,SAC\n2026-10-25,DAL,LAL\n")
        return dict(self.fx, games=g)

    def test_the_afternoon_table_lists_the_3pm_roster_not_the_5am_one(self):
        _, data, _ = SD.build(self.three_pm_roster_fixture(), date="2026-10-21", phase="pm")
        names = [r[0] for r in data["today_now"]]
        self.assertIn("New Guy", names)                                  # added after 5 AM: listed, with his game
        self.assertNotIn("Alpha Man", names)                             # to IL after 5 AM: no longer listed
        row = next(r for r in data["today_now"] if r[0] == "New Guy")
        self.assertEqual(row[1:3], ["LAL", "vs DEN"]); self.assertEqual(row[5], 3)   # 10-21, 10-23, 10-25 this week
        self.assertEqual(data["refresh"]["to_il"], ["Alpha Man"])

    def test_the_morning_build_keeps_the_briefs_table(self):
        _, data, _ = SD.build(self.fx, date="2026-10-21")   # a morning build refuses a player off the board
        self.assertNotIn("today_now", data)

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_afternoon_page_shows_the_3pm_table(self):
        html, _, _ = SD.build(self.three_pm_roster_fixture(), date="2026-10-21", phase="pm")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        text = visible_dom(p, "Today", "pane-today")["text"]
        self.assertIn("New Guy (LAL)\tvs DEN\t—\t1.00\t3", text)
        self.assertNotIn("Alpha Man (DEN)\t@ LAL", text)

    def stale_morning_fixture(self):
        # owner 2026-12-14 ("Queta has a game today - though -. Why are you saying OUT?"): the 5 AM brief had Queta O
        # 0.0 (Sunday's rest); the 3 PM status file did not list him, which by the brief's own rule means healthy. The
        # afternoon deck fell back to the 5 AM value on every surface. Here both players are O 0.0 in the brief and
        # absent from the 3 PM status file.
        b = json.load(open(self.fx["brief"]))
        b["today"] = [["Alpha Man", "DEN", "@ LAL", "O", 0.0, 3], ["Bench Guy", "DAL", "vs BOS", "O", 0.0, 3]]
        json.dump(b, open(self.fx["brief"], "w"))
        st = json.load(open(self.fx["status"])); st["rows"] = []; json.dump(st, open(self.fx["status"], "w"))
        wm = week_matchup_record(); wm["phase"] = "pm"
        wm["lineup_today"] = dict(date="2026-10-21", games_today=True, moves=[], slots={"Alpha Man": "PG", "Bench Guy": "BN"},
                                  replacements={"Alpha Man": dict(slot="PG", candidates=[dict(player="Bench Guy", d_exp=-0.036, cats={})])})
        p_wm = os.path.join(self.d, "wm_pm.json"); json.dump(wm, open(p_wm, "w"))
        return SD.build(dict(self.fx, week_matchup=p_wm), date="2026-10-21", phase="pm")

    def test_a_player_absent_from_the_afternoon_status_file_is_healthy_not_the_mornings_out(self):
        html, data, _ = self.stale_morning_fixture()
        self.assertEqual(data["out_today"], [])                                   # Alpha Man is not Out at 3 PM
        self.assertEqual((data["swap_keep"] or {}).get("start"), "Bench Guy")      # Bench Guy is a live option
        self.assertEqual(data["avail_now"]["Bench Guy"], dict(code=None, availability=1.0))
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        text = visible_dom(p, "Today", "pane-today")["text"]
        self.assertIn("Alpha Man (DEN)\t@ LAL\t—\t1.00\t3", text)                # Today's games reads the 3 PM status
        self.assertIn("Bench Guy (DAL)\tvs BOS\t—\t1.00\t3", text)

    def test_an_empty_start_sit_card_gives_the_afternoon_reason_not_the_mornings_out(self):
        # the same case on the bench-reasons line (#330): Bench Guy, Out in the 5 AM brief and not listed at 3 PM, can
        # play; with no swap to offer, his reason is that he fits no open slot, not "Out"
        b = json.load(open(self.fx["brief"]))
        b["today"] = [["Alpha Man", "DEN", "@ LAL", None, 1.0, 3], ["Bench Guy", "DAL", "vs BOS", "O", 0.0, 3]]
        json.dump(b, open(self.fx["brief"], "w"))
        st = json.load(open(self.fx["status"])); st["rows"] = []; json.dump(st, open(self.fx["status"], "w"))
        wm = week_matchup_record(); wm["phase"] = "pm"
        wm["lineup_today"] = dict(date="2026-10-21", games_today=True, moves=[], replacements={},
                                  slots={"Alpha Man": "PG", "Bench Guy": "BN"})
        p_wm = os.path.join(self.d, "wm_pm.json"); json.dump(wm, open(p_wm, "w"))
        html, _, _ = SD.build(dict(self.fx, week_matchup=p_wm), date="2026-10-21", phase="pm")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        text = visible_dom(p, "Today", "pane-today")["text"]
        self.assertIn("No bench player fits a starter's slot today: Bench Guy fits no open slot — nothing to swap.", text)
        self.assertNotIn("Bench Guy Out", text)

    def test_a_player_the_afternoon_status_file_flags_keeps_its_flag(self):
        b = json.load(open(self.fx["brief"])); b["today"] = [["Alpha Man", "DEN", "@ LAL", None, 1.0, 3]]
        json.dump(b, open(self.fx["brief"], "w"))
        st = json.load(open(self.fx["status"])); st["rows"][0].update(yahoo_status="O", availability=0.0)
        json.dump(st, open(self.fx["status"], "w"))
        _, data, _ = SD.build(self.fx, date="2026-10-21", phase="pm")
        self.assertEqual(data["avail_now"]["Alpha Man"], dict(code="O", availability=0.0))
        self.assertEqual([r["player"] for r in data["out_today"]], ["Alpha Man"])

    def test_gone_since_morning_folds_accents_and_reads_every_morning_list(self):
        brief = dict(today=[["Karlo Matkovic", "NOP", None, None, 1.0, 2]], lineup=[["F", "Karlo Matkovic"]], bench=["Kyrie Irving"])
        wm = dict(lineup_today=dict(slots={"Karlo Matkovic": "F", "Ty Jerome": "PG"}, moves=[dict(start="Kris Dunn", sit="PJ Washington")]),
                  pickups=dict(this_week=dict(rows=[dict(add="X", drop="Karlo Matkovic")])))
        roster = [dict(player="Karlo Matković"), dict(player="Kyrie Irving"), dict(player="Ty Jerome"), dict(player="Kris Dunn")]
        self.assertEqual(SD.gone_since_morning(brief, wm, roster), ["PJ Washington"])   # the accent folds; PJ left
        self.assertEqual(SD.gone_since_morning(brief, None, roster + [dict(player="PJ Washington")]), [])
        self.assertEqual(SD.gone_since_morning({}, {}, []), [])

    def add_rostered(self, name, **more):
        lg = json.load(open(self.fx["league_state"]))
        lg["teams"][0]["players"].append(dict(player=name, slot="BN", status=None, positions=["C"], **more))
        json.dump(lg, open(self.fx["league_state"], "w"))

    def test_a_pickup_missing_from_the_mornings_board_is_named_not_a_halt_in_the_afternoon(self):
        # 2026-10-28: Mo Bamba was pooled after the 5 AM board was built; the afternoon rebuild must still publish
        self.add_rostered("New Guy")
        _, data, rec = SD.build(self.fx, date="2026-10-21", phase="pm")
        self.assertEqual(data["refresh"]["not_on_board"], ["New Guy"])
        self.assertIn("New Guy", data["league"]["rosters"]["MY TEAM"]["off_board"])
        self.assertEqual(rec["join"]["not_on_board"], ["New Guy"])

    def test_the_morning_build_names_him_too_and_does_not_halt(self):
        # owner 2026-11-20 (card "Build anyway, name him"): the 5 AM deck step failed because a rival had added Landry
        # Shamet, who has no board row; the morning build now carries and names him as the afternoon one does, when the
        # league intake matched him to a pool row (pool_team). A name with no pool row still halts the morning.
        self.add_rostered("New Guy", pool_team="DEN")
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertNotIn("refresh", data)
        self.assertEqual(data["not_on_board"], [dict(player="New Guy", team="MY TEAM")])
        self.assertIn("New Guy", data["league"]["rosters"]["MY TEAM"]["off_board"])
        self.assertEqual(rec["join"]["not_on_board"], ["New Guy"])
        p = os.path.join(self.d, "am_off.html"); open(p, "w", encoding="utf-8").write(html)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        self.assertIn("Rostered with no row on the board (no season line on this page): New Guy, on MY TEAM (you).",
                      visible_dom(p, "Today", "pane-today")["text"])

    def test_the_morning_still_halts_on_a_name_with_no_pool_row(self):
        self.add_rostered("New Guy")
        with self.assertRaises(SD.DeckError):
            SD.build(self.fx, date="2026-10-21")

    def test_a_morning_with_everyone_on_the_board_says_nothing(self):
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertEqual(data["not_on_board"], []); self.assertEqual(rec["join"]["not_on_board"], [])
        self.assertNotIn("Rostered with no row on the board", html.split("<script")[0])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_afternoon_note_names_the_players_added_since_the_morning_board(self):
        self.add_rostered("New Guy")
        html, _, _ = SD.build(self.fx, date="2026-10-21", phase="pm")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertIn("Added since the 5 AM board (no season line on this page): New Guy", res["panes"]["today"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_today_tab_says_which_parts_are_the_mornings(self):
        html, _, _ = SD.build(self.fx, date="2026-10-21", phase="pm")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertIn("Afternoon refresh", res["panes"]["today"])
        self.assertIn("lineup, waiver pairs and title odds are from the 5 AM run", res["panes"]["today"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_morning_page_has_no_afternoon_note(self):
        html, _, _ = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        self.assertNotIn("Afternoon refresh", DRC.check(p)["panes"]["today"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_afternoon_page_is_written_beside_the_mornings(self):
        built = self._build(self.fx, date="2026-10-21", phase="pm")
        SD.build = lambda paths, date, phase=None: built
        argv = sys.argv
        sys.argv = ["season_deck.py", "--date", "2026-10-21", "--out", self.out, "--phase", "pm"]
        try:
            SD.main()
        finally:
            sys.argv = argv
        self.assertTrue(os.path.exists(os.path.join(self.out, "deck_2026-10-21_pm.html")))
        self.assertTrue(os.path.exists(os.path.join(self.out, "deck_record_2026-10-21_pm.json")))
        # runner finding 3 (2026-11-05, owner pick A1): the afternoon record names its own page, not the morning's
        self.assertEqual(json.load(open(os.path.join(self.out, "deck_record_2026-10-21_pm.json")))["out"],
                         "report/season/deck_2026-10-21_pm.html")
        # and the page footer names that same record (owner 2026-11-06, "ride this PR"); the morning page keeps its own
        pm_html = open(os.path.join(self.out, "deck_2026-10-21_pm.html"), encoding="utf-8").read()
        self.assertIn('(D.refresh&&D.refresh.phase==="pm"?"_pm":"")', pm_html)
        self.assertEqual(visible_dom(os.path.join(self.out, "deck_2026-10-21_pm.html"), "Today", "foot")["text"].split("Record: ")[-1],
                         "report/season/deck_record_2026-10-21_pm.json")
        self.assertFalse(os.path.exists(os.path.join(self.out, "deck_2026-10-21.html")))


class PhasePaths(unittest.TestCase):
    """Owner 2026-10-29 (audit F3): the morning record hashes the morning's own copies, which the 3 PM run no longer
    overwrites; the afternoon page reads the afternoon's status files and the live league state."""
    def setUp(self):
        self.kit = tempfile.mkdtemp(); self._kit = SD.KIT; SD.KIT = self.kit
        os.makedirs(os.path.join(self.kit, "data", "news"))

    def tearDown(self):
        SD.KIT = self._kit

    def test_the_morning_reads_the_pinned_morning_state_when_it_exists(self):
        self.assertEqual(SD.default_paths("2026-10-29")["league_state"], os.path.join(self.kit, "data", "league_state.json"))
        open(os.path.join(self.kit, "data", "news", "league_state_am_2026-10-29.json"), "w").write("{}")
        p = SD.default_paths("2026-10-29")
        self.assertEqual(p["league_state"], os.path.join(self.kit, "data", "news", "league_state_am_2026-10-29.json"))
        self.assertEqual(p["status"], os.path.join(self.kit, "data", "status", "status_2026-10-29.json"))

    def test_the_afternoon_reads_its_own_status_and_the_live_state(self):
        open(os.path.join(self.kit, "data", "news", "league_state_am_2026-10-29.json"), "w").write("{}")
        p = SD.default_paths("2026-10-29", phase="pm")
        self.assertEqual(p["league_state"], os.path.join(self.kit, "data", "league_state.json"))
        self.assertEqual(p["status"], os.path.join(self.kit, "data", "status", "status_2026-10-29_pm.json"))
        self.assertEqual(p["espn_injuries"], os.path.join(self.kit, "data", "status", "espn_injuries_2026-10-29_pm.json"))
        # owner 2026-10-29 ("Fix like #225"): and the afternoon's own Flaim pull
        self.assertEqual(p["yahoo_pull"], os.path.join(self.kit, "data", "source", "flaim", "pull_2026-10-29_pm.json"))



class AbsentInputs(unittest.TestCase):
    """Owner 2026-11-09 (runner pick B1): an input the build names but cannot find is recorded absent (GAUNTLET
    decision 4) and is no longer silent: the PASS line lists it, and an empty card whose input was absent says so."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d); self.out = os.path.join(self.d, "out")
        self._dp = SD.default_paths

    def tearDown(self):
        SD.default_paths = self._dp

    def run_main(self):
        SD.default_paths = lambda date, phase="am": self.fx
        argv = sys.argv; sys.argv = ["season_deck.py", "--date", "2026-10-21", "--out", self.out]
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                SD.main()
        finally:
            sys.argv = argv
        return buf.getvalue()

    def test_the_pass_line_names_each_absent_input(self):
        self.fx["league"] = os.path.join(self.d, "league_2026-10-21.json")        # named, not written
        self.fx["scores"] = os.path.join(self.d, "calibration_daily.json")
        out = self.run_main()
        self.assertRegex(out, r"^SEASON DECK: PASS")
        self.assertIn("; absent: league, scores", out)

    def test_no_absent_input_adds_nothing(self):
        self.assertNotIn("absent:", self.run_main())

    def test_an_empty_card_whose_input_was_absent_says_why(self):
        self.fx["scores"] = os.path.join(self.d, "calibration_daily.json")
        self.fx["accuracy"] = os.path.join(self.d, "accuracy.json")
        self.fx["lineup"] = os.path.join(self.d, "lineup_scorecard.json")
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertEqual(data["absent_inputs"], ["accuracy", "lineup", "scores"])
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        txt = week_dom(p)["text"]
        for f in ("calibration_daily.json", "accuracy.json"):
            self.assertIn(f"{f} was absent this morning", txt)
        # owner 2026-12-07 ("Remove 2 deck panels"): the start/sit panel is no longer drawn, so it says nothing
        self.assertNotIn("lineup_scorecard.json was absent this morning", txt)



class AutoRowLabel(unittest.TestCase):
    """Owner 2026-11-09 (pick "Simulate them"): a player the season lines gave an auto row is shown as "auto row
    (blended)", never "not simulated"; a player with no row keeps the old line."""
    def test_auto_row_player_is_not_called_not_simulated(self):
        d = tempfile.mkdtemp(); fx = fixtures(d)
        st = json.load(open(fx["league_state"]))
        st["unpooled"] = [dict(player="Auto Guy", fantasy_team="THEM", seat=11, slot="BN", nba_team="CLE", status=None),
                          dict(player="Trevon Brazile", fantasy_team="THEM", seat=11, slot="BN", nba_team="DEN", status=None)]
        json.dump(st, open(fx["league_state"], "w"))
        ln = json.load(open(fx["season_lines"])); ln["auto_rows"] = [dict(player="Auto Guy", team="CLE", pos="SG", games=7, band=[146, 166])]
        json.dump(ln, open(fx["season_lines"], "w"))
        html, data, rec = SD.build(fx, date="2026-10-21")
        p = os.path.join(d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        txt = visible_dom(p, "Today", "pane-today")["text"]
        self.assertIn("Not in the pool, not simulated: Trevon Brazile (THEM, BN)", txt)
        self.assertNotIn("Auto Guy (THEM, BN). Each", txt)
        self.assertIn("Auto row (blended), simulated: Auto Guy (THEM, BN)", txt)


class PlainLanguageWeek(WordingPassTwo):
    """Owner 2026-11-09 ("make language more clear, ELI5 / plain language"; pick "Build it as shown"): the Week tab's
    Scorecard and Forecast accuracy cards in plain words; the technical terms and the switch-rule codes move to the
    hovers; no number changes."""
    def setUp(self):
        super().setUp()
        self.fx["accuracy"] = os.path.join(self.d, "accuracy.json"); json.dump(accuracy_record(), open(self.fx["accuracy"], "w"))
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        with open(self.page, "w", encoding="utf-8") as f:
            f.write(html)

    def test_week_cards_read_in_plain_words(self):
        v = visible_dom(self.page, "Week", "pane-week")
        self.assertEqual(v["errors"], [])
        text, hov = v["text"].lower(), " ".join(v["titles"])   # headings render uppercase: compare without case
        for g in ("brier card", "brier lead", "lead-only", "mae", "mean p", "hit rate", "stated p", "d-ml-1", "d-rg-1",
                  "minutes candidate", "league matchups scored", "skill"):
            self.assertNotIn(g, text, f"still visible: {g}")
        for k in ("Brier = (p − outcome)²", "MAE", "rank correlation", "D-ML-1", "D-RG-1", "from week 11 0.89 healthy, 0.64 minor knock (mild), 0.78 injury risk",
                  "week 10 ran on 0.75 / 0.64 / 0.59"):
            self.assertIn(k, hov, f"lost from the hovers: {k}")
        for sh in ("How good were our daily win chances?", "Our miss score", "Scoreboard miss score", "Beat the scoreboard by",
                   "When we said X%, did it happen X% of the time?", "It happened",
                   "How close were our player projections?", "Draft-day line", "Current line", "Test line (minutes trend)",
                   "Too high / too low by", "Typical miss", "Got the order right?",
                   "Do players actually play as often as we assume?", "Healthy", "Injury risk", "We assume now",
                   "Last 2 wks", "Show weekly detail", "Did our weekly win chance hold up?", "Our pre-week win chance", "Categories you won",
                   "Other matchups checked", "Since your OK on 2026-12-10"):
            self.assertIn(sh.lower(), text, f"missing: {sh}")
        # the numbers are untouched (the accuracy fixture's weeks and the scorecard's week)
        # owner 2026-12-08 ("4-row summary + detail"): the weekly availability rows ("727 / 918") sit in a closed
        # toggle, so they leave the visible text; the pooled summary (1,727 games) is what shows
        for n in ("13.0%", "3.50", "0.77", "1,727", "0.606", "0.090", "−0.090"):
            self.assertIn(n, v["text"])
        self.assertNotIn("727 / 918", v["text"])


class LineupGapLine(unittest.TestCase):
    """Owner 2026-11-11 (audit pick D): the live week tile warns when Yahoo counts far fewer games than the best lineup."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def gap_text(self, gap):
        r = week_matchup_record()
        for x in r["cats"]:
            x["p_win"] = 0.5
        r["exp_cats"], r["p_5plus"] = 4.5, 0.5
        if gap is not None:
            r["lineup_gap"] = gap
        self.fx["week_matchup"] = os.path.join(self.d, "wm.json")
        with open(self.fx["week_matchup"], "w") as f:
            json.dump(r, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        dom = today_dom(p)
        self.assertEqual(dom["errors"], [])
        return dom["text"]

    def test_the_warning_names_both_counts(self):
        t = self.gap_text(dict(yahoo=22, kit=31, short=9))
        self.assertIn("Yahoo counts 22 games left for you; your best lineup would play 31", t)
        self.assertIn("Check that your lineup is set", t)

    def test_no_gap_no_line(self):
        self.assertNotIn("Check that your lineup is set", self.gap_text(None))


class MethodStampOnThePage(unittest.TestCase):
    """Owner 2026-11-17 (pick F2): the Today tab prints, under the title odds, the method the brief's share was made
    with; a brief written before the stamp existed builds the page as before."""

    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_title_tile_carries_the_briefs_method_line(self):
        line = "Method: deck engine ecb60cb; line method: minutes ratio on PTS, REB, AST; constants registry 0123456789ab"
        b = json.load(open(self.fx["brief"])); b["method"] = dict(line=line); json.dump(b, open(self.fx["brief"], "w"))
        html, _, _ = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertIn(line, res["panes"]["today"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_a_brief_without_a_stamp_renders_as_before(self):
        html, _, _ = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertNotIn("Method:", res["panes"]["today"])




def accuracy_record():
    """Two graded weeks in accuracy_week.py's shape (accuracy.json on season/daily, 2026-11-02): week 1 has no
    minutes snapshot; week 2 has all three line columns."""
    cat = lambda bias, mae, rc: dict(proj=13.0, actual=11.9, bias_pct=bias, mae=mae, rank_corr=rc)
    line = lambda n, bias, mae, rc: dict(players=n, cats=dict(pts=cat(bias, mae, rc), reb=cat(5.0, 1.4, 0.70)),
                                         pct=dict(fg_pct=dict(proj=0.476, actual=0.461, attempts=7224)))
    av = lambda s, p, g: dict(assumed=s, played=p, team_games=g, share=(p / g) if g else 0.0)
    owner = lambda pw, won, brier, base: dict(p_win=pw, exp_cats=4.9, score=dict(won=won, cats_won=len(won)),
                                              daily=dict(n_forecasts=36, brier=brier, baseline_brier=base))
    return dict(weeks={
        "1": dict(week=1, days=["2026-10-20"], method=dict(min_games=2, frozen="players_v69.csv"),
                  lines=dict(preseason=line(261, 13.0, 3.50, 0.77), in_season=None),
                  availability={"0.88": av(0.88, 670, 809), "0.75": av(0.75, 55, 96)},
                  owner=owner(0.606, ["FG%", "FT%", "TO"], 0.034, 0.174),
                  matchups=dict(n=0), matchups_real=dict(n=0)),
        "2": dict(week=2, days=["2026-10-26"], method=dict(min_games=2, frozen="players_v69.csv"),
                  lines=dict(preseason=line(252, 10.6, 3.60, 0.77), in_season=line(252, 8.7, 3.46, 0.79),
                             candidate_minutes=line(252, 7.6, 3.34, 0.81)),
                  availability={"0.88": av(0.88, 727, 918), "0.75": av(0.75, 59, 111)},
                  owner=owner(0.576, ["3PTM", "BLK", "FG%", "PTS", "REB", "ST", "TO"], 0.145, 0.294),
                  matchups=dict(n=0), matchups_real=dict(n=0))})


class AccuracyCard(unittest.TestCase):
    """Owner 2026-10-27 ("After week 2 grades"), built 2026-11-02: the Week tab shows the weekly accuracy card from
    report/accuracy.json (lines bias / MAE / rank, availability by tier, the forecasts) beside the daily-card
    scorecard. Read-only from the record; nothing on the deck computes accuracy."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, record):
        if record is not None:
            self.fx["accuracy"] = os.path.join(self.d, "accuracy.json")
            with open(self.fx["accuracy"], "w") as f:
                json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p, rec

    def test_default_paths_name_the_record_and_an_absent_one_builds_with_a_pending_line(self):
        self.assertTrue(SD.default_paths("2026-11-02")["accuracy"].endswith(os.path.join("report", "accuracy.json")))
        p, rec = self.page(None)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = week_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertIn("How close were our player projections?", dom["text"]); self.assertIn("No week graded yet", dom["text"])
        self.assertNotIn("Typical miss", dom["text"])

    def test_two_graded_weeks_render_lines_availability_and_forecasts(self):
        p, rec = self.page(accuracy_record())
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = week_dom(p)
        self.assertEqual(dom["errors"], [])
        t = dom["text"]
        # lines: the three columns, week 1's missing snapshot named, bias and MAE as the markdown card prints them
        for s in ("How close were our player projections?", "Typical miss", "Draft-day line", "Current line", "Test line (minutes trend)", "no snapshot",
                  "13.0%", "3.50", "0.77", "7.6%", "3.34", "0.81"):
            self.assertIn(s, t)
        # availability by tier: assumed vs played share
        self.assertIn("Healthy", t); self.assertIn("0.88", t); self.assertIn("0.79", t); self.assertIn("727 / 918", t)
        # forecasts: P(win), result, daily Brier vs the lead-only baseline
        self.assertIn("0.606", t); self.assertIn("3 cats", t); self.assertIn("0.145", t); self.assertIn("0.294", t)
        # the switch rules are stated in plain words on the page (their codes are in the hovers); the threes rule is
        # undecided, the minutes rule was switched on the owner's word 2026-11-16 ("Switch now")
        self.assertEqual(t.count("Since your OK on 2026-12-10"), 1)   # 2026-12-10: D-RG-1 switched (owner, "Switch now")
        self.assertIn("since 2026-11-16 the current line uses it for those three", t)
        self.assertEqual(dom["page_overflow"], 0)

    def test_record_pins_the_accuracy_input(self):
        p, rec = self.page(accuracy_record())
        self.assertIn("accuracy", rec["inputs"]); self.assertTrue(rec["inputs"]["accuracy"]["present"])
        self.assertEqual(len(rec["inputs"]["accuracy"]["sha256"]), 64)


class AccuracyRecounted(unittest.TestCase):
    """D-SP-1 (owner 2026-12-29, "Yes add both"): weeks 1-10 were first graded without the players whose names the box scores spell
    another way. The first row on the new count carries those weeks recounted: the table then shows every week on the one count and
    the rows as first counted sit under it, closed."""
    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_table_reads_the_recounted_weeks_and_the_first_rows_sit_under_it(self):
        d = tempfile.mkdtemp(); fx = fixtures(d); rec = accuracy_record()
        again = json.loads(json.dumps({k: dict(days=w["days"], lines=w["lines"], availability=w["availability"]) for k, w in rec["weeks"].items()}))
        for k, n, mae in (("1", 270, 3.53), ("2", 261, 3.59)):
            again[k]["lines"]["preseason"].update(players=n); again[k]["lines"]["preseason"]["cats"]["pts"].update(mae=mae)
        w = json.loads(json.dumps(rec["weeks"]["2"])); w.update(week=11, recounted=again); w["lines"]["preseason"].update(players=266)
        rec["weeks"]["11"] = w
        fx["accuracy"] = os.path.join(d, "accuracy.json"); json.dump(rec, open(fx["accuracy"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21"); p = os.path.join(d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        errs, main, first = self.lines(p)
        self.assertEqual(errs, [])
        self.assertEqual([(r[0], r[1], r[4]) for r in main], [("1", "270", "3.53"), ("2", "261", "3.59"), ("11", "266", "3.60")])
        self.assertFalse(first["open"]); self.assertEqual(first["summary"], "Show weeks 1–2 as first counted")
        self.assertEqual([(r[0], r[1], r[4]) for r in first["rows"]], [("1", "261", "3.50"), ("2", "252", "3.60")])
        self.assertIn("Weeks 1–2 are recounted", visible_dom(p, "Week", "pane-week")["text"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_without_a_recount_nothing_is_said_about_one(self):
        d = tempfile.mkdtemp(); fx = fixtures(d)
        fx["accuracy"] = os.path.join(d, "accuracy.json"); json.dump(accuracy_record(), open(fx["accuracy"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21"); p = os.path.join(d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        errs, main, first = self.lines(p)
        self.assertEqual((errs, first), ([], None)); self.assertEqual([(r[0], r[1]) for r in main], [("1", "261"), ("2", "252")])
        self.assertNotIn("recounted", visible_dom(p, "Week", "pane-week")["text"])

    def lines(self, page):
        """(page errors, the points table's rows, the closed toggle's rows)."""
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b, exe, tried = DRC._launch(p)
            try:
                pg = b.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.route(re.compile(r"^https?://"), lambda r: r.abort())
                pg.goto("file://" + os.path.abspath(page), wait_until="load")
                pg.click("nav.tabs button:has-text('Week')")
                got = pg.evaluate("""() => { const cells=(t)=>[...t.querySelectorAll('tr')].slice(1).map(tr=>[...tr.querySelectorAll('td')].map(td=>td.textContent.trim()));
                    const d=document.getElementById('lines-first');
                    return {main:cells(document.getElementById('lines-week')), first:d? {open:d.open, summary:d.querySelector('summary').innerText, rows:cells(d.querySelector('table'))} : null}; }""")
                return errs, got["main"], got["first"]
            finally:
                b.close()


class AvailabilityTierNames(unittest.TestCase):
    """D-AV-1 (owner 2026-12-15): from week 10 healthy is 0.75, the value risk had in weeks 1-3; the Health group of a
    row that names its tier is that name, so week 10's healthy games never land in Injury risk."""
    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_a_named_row_is_grouped_by_its_name(self):
        d = tempfile.mkdtemp(); fx = fixtures(d); rec = accuracy_record()
        av = lambda s, p, g, t: dict(assumed=s, played=p, team_games=g, share=p / g, tier=t)
        w = json.loads(json.dumps(rec["weeks"]["2"])); w["week"] = 10
        w["availability"] = {"0.75": av(0.75, 700, 900, "healthy"), "0.59": av(0.59, 60, 100, "risk")}
        rec["weeks"]["10"] = w
        fx["accuracy"] = os.path.join(d, "accuracy.json"); json.dump(rec, open(fx["accuracy"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21")
        t = AvailabilitySummary.__new__(AvailabilitySummary); t.page = os.path.join(d, "deck.html")
        open(t.page, "w", encoding="utf-8").write(html)
        errs, rows, _ = AvailabilitySummary.summary_rows(t)
        self.assertEqual(errs, [])
        by = {r[0][0]: r for r in rows}
        self.assertEqual(by["Healthy"][1][0], "0.75")      # we assume now: week 10's healthy value
        self.assertEqual(by["Injury risk"][1][0], "0.59")  # not 0.75: week 10's 0.75 row is healthy
        legacy = sum(v["team_games"] for k, wk in rec["weeks"].items() if k != "10"
                     for t2, v in wk["availability"].items() if t2 in ("0.75", "0.65"))
        self.assertEqual(by["Injury risk"][4][0], f"{legacy + 100:,}")


class AvailabilityActiveSlots(unittest.TestCase):
    """D-AV-2 (owner 2026-12-28): the tiers are set from players on active roster slots, so from the first week graded with
    those rows the panel reads them, for every week, and no longer the whole pool's. Read on the pool, 0.89 would have shown
    "plays less than we assume" in red on IL players and free agents the season odds never let play."""
    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_panel_reads_the_active_rows_of_every_week(self):
        d = tempfile.mkdtemp(); fx = fixtures(d); rec = accuracy_record()
        av = lambda s, p, g, t: dict(assumed=s, played=p, team_games=g, share=p / g, tier=t)
        w = json.loads(json.dumps(rec["weeks"]["2"])); w["week"] = 11
        w["availability"] = {"healthy": av(0.89, 700, 1000, "healthy"), "risk": av(0.78, 60, 110, "risk")}
        w["availability_active"] = {"2": {"healthy": av(0.88, 400, 480, "healthy"), "risk": av(0.75, 40, 50, "risk")},
                                    "10": {"healthy": av(0.75, 420, 500, "healthy"), "risk": av(0.59, 38, 50, "risk")},
                                    "11": {"healthy": av(0.89, 440, 500, "healthy"), "risk": av(0.78, 36, 48, "risk")}}
        rec["weeks"]["11"] = w
        fx["accuracy"] = os.path.join(d, "accuracy.json"); json.dump(rec, open(fx["accuracy"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21")
        t = AvailabilitySummary.__new__(AvailabilitySummary); t.page = os.path.join(d, "deck.html")
        open(t.page, "w", encoding="utf-8").write(html)
        errs, rows, det = AvailabilitySummary.summary_rows(t)
        self.assertEqual(errs, [])
        by = {r[0][0]: r for r in rows}
        # healthy: now 0.89; season (400+420+440)/1,480 = 0.85; last 2 weeks 860/1,000; the verdict on week 11 alone, 0.88
        self.assertEqual([c[0] for c in by["Healthy"][1:5]], ["0.89", "0.85", "0.86", "1,480"])
        self.assertFalse(by["Healthy"][5][1]); self.assertIn("about right: 0.88 over wk 11 (500 games)", by["Healthy"][5][0])
        self.assertIn("too few games to judge: 0.75 over wk 11 (48 games)", by["Injury risk"][5][0])
        self.assertIn("6 rows", det["summary"])
        dom = visible_dom(t.page, "Week", "pane-week")["text"]
        self.assertIn("Players in active roster spots, the only ones the season odds let play.", dom); self.assertNotIn("700 / 1000", dom)

    def test_before_that_week_the_panel_says_whose_games_it_counts(self):
        d = tempfile.mkdtemp(); fx = fixtures(d)
        fx["accuracy"] = os.path.join(d, "accuracy.json"); json.dump(accuracy_record(), open(fx["accuracy"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21"); p = os.path.join(d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        t = visible_dom(p, "Week", "pane-week")["text"]
        self.assertIn("Every player in the preseason pool, players on IL and free agents included.", t)
        # the table's "we assume now" is the latest graded week's; from the first page on the new tiers to week 11's grade it lags them
        self.assertIn("The season odds now assume 0.89 healthy, 0.78 injury risk and 0.64 minor knock", t)
        import co_gm as CG
        self.assertEqual([CG.arena.WEEKLY_TIERS[k] for k in ("healthy", "risk", "mild")], [0.89, 0.78, 0.64])   # the sentence is typed: a new value fails here

    def test_an_empty_history_falls_back_to_the_pool(self):
        d = tempfile.mkdtemp(); fx = fixtures(d); rec = accuracy_record(); rec["weeks"]["2"]["availability_active"] = {}
        fx["accuracy"] = os.path.join(d, "accuracy.json"); json.dump(rec, open(fx["accuracy"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21"); p = os.path.join(d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        self.assertIn("1,727", visible_dom(p, "Week", "pane-week")["text"])


class AvailabilitySummary(unittest.TestCase):
    """Owner 2026-12-08 (card pick "4-row summary + detail"): the Week tab's "Do players actually play as often as we
    assume?" panel leads with one row per health group (assumed now, season pooled, last 2 graded weeks, games
    sampled, verdict); the week-by-week rows sit behind a closed "Show weekly detail" toggle. The verdict compares the
    assumption only with the weeks graded under that same value (owner's pick, "Weeks on today's assumption"); red only
    where that gap is 0.05+ on 100+ team games; a smaller sample reads "too few games to judge". Display only."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        rec = accuracy_record()
        av = lambda s, p, g: dict(assumed=s, played=p, team_games=g, share=(p / g) if g else 0.0)
        w3 = json.loads(json.dumps(rec["weeks"]["2"])); w3["week"] = 3
        w3["availability"] = {"0.80": av(0.80, 700, 1009), "0.65": av(0.65, 69, 119), "0.79": av(0.79, 7, 8),
                              "0.00": av(0.0, 3, 29)}
        rec["weeks"]["3"] = w3
        self.fx["accuracy"] = os.path.join(self.d, "accuracy.json"); json.dump(rec, open(self.fx["accuracy"], "w"))
        html, data, self.rec = SD.build(self.fx, date="2026-10-21")
        self.page = os.path.join(self.d, "deck.html")
        with open(self.page, "w", encoding="utf-8") as f:
            f.write(html)

    def summary_rows(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b, exe, tried = DRC._launch(p)
            try:
                pg = b.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.route(re.compile(r"^https?://"), lambda r: r.abort())
                pg.goto("file://" + os.path.abspath(self.page), wait_until="load")
                pg.click("nav.tabs button:has-text('Week')")
                rows = pg.evaluate("""() => [...document.querySelectorAll('#avail-summary tr')].slice(1).map(tr =>
                    [...tr.querySelectorAll('td')].map(td => [td.innerText.trim(), td.classList.contains('zneg')]))""")
                det = pg.evaluate("""() => { const d=document.getElementById('avail-detail');
                    return d? {open:d.open, rows:d.querySelectorAll('tr').length, summary:d.querySelector('summary').innerText} : null; }""")
                return errs, rows, det
            finally:
                b.close()

    def test_four_row_summary_pools_the_weeks_and_hides_the_weekly_rows(self):
        errs, rows, det = self.summary_rows()
        self.assertEqual(errs, [])
        by = {r[0][0]: r for r in rows}
        self.assertEqual(list(by), ["Healthy", "Minor knock", "Injury risk", "Out"])
        # Healthy: assumed now 0.80 (week 3); season (670+727+700)/2,736 = 0.766 (only 0.034 under: pooled with the
        # weeks run on 0.88, it would read "about right"); last 2 wks 1,427/1,927 = 0.741; the verdict uses week 3
        # alone (the only week on 0.80): 700/1,009 = 0.694 -> red, "plays less"
        h = by["Healthy"]
        self.assertEqual([c[0] for c in h[1:5]], ["0.80", "0.77", "0.74", "2,736"])
        self.assertTrue(h[5][1]); self.assertIn("plays less than we assume: 0.69 over wk 3 (1,009 games)", h[5][0])
        # Injury risk: now 0.65, week 3 only: 69/119 = 0.58 -> red; season 183/326 = 0.56
        r = by["Injury risk"]
        self.assertEqual([c[0] for c in r[1:5]], ["0.65", "0.56", "0.56", "326"])
        self.assertTrue(r[5][1]); self.assertIn("plays less than we assume: 0.58 over wk 3 (119 games)", r[5][0])
        # Minor knock: 8 games -> too few to judge, never red; no other cell is ever red
        m = by["Minor knock"]
        self.assertEqual(m[4][0], "8"); self.assertFalse(m[5][1]); self.assertIn("too few games to judge", m[5][0])
        self.assertFalse(any(c[1] for row in rows for c in row[:5]))
        # the weekly rows: closed toggle, header + 2 + 2 + 4 rows
        self.assertIsNotNone(det); self.assertFalse(det["open"]); self.assertEqual(det["rows"], 9)
        self.assertIn("Show weekly detail", det["summary"])

    def test_weekly_red_needs_a_big_enough_group_too(self):
        # inside the detail: a week's group under 100 team games is never red, even with a big gap
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b, exe, tried = DRC._launch(p)
            try:
                pg = b.new_page(); pg.goto("file://" + os.path.abspath(self.page), wait_until="load")
                cells = pg.evaluate("""() => [...document.querySelectorAll('#avail-detail tr')].slice(1).map(tr =>
                    { const t=[...tr.querySelectorAll('td')]; return [t[0].textContent, t[1].textContent, t[3].textContent,
                      t[4].classList.contains('zneg')]; })""")
            finally:
                b.close()
        red = {(c[0], c[1]): c[3] for c in cells}
        self.assertFalse(red[("1", "Injury risk")])    # 55 / 96: share 0.57 vs 0.75, but 96 games
        self.assertTrue(red[("2", "Injury risk")])     # 59 / 111: 0.53 vs 0.75, 111 games
        self.assertFalse(red[("3", "Minor knock")])     # 7 / 8


class OutToday(unittest.TestCase):
    """Owner 2026-11-02 ("Kyrie Irving is out today ... flag this at the top of the Today tab, and who is the best
    player from my bench to play in his spot?") and 2026-11-03 ("dynamic based on categorical needs for the
    matchup"): a starter whose live status reads Out, in his Yahoo slot, gets a banner at the top of the Today tab
    with the bench player who adds the most expected categories this week (week_matchup's replacement table from the
    5 AM run); season value is the labelled fallback when the table has no row for him."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        j = lambda name, obj: (json.dump(obj, open(os.path.join(self.d, name), "w")), os.path.join(self.d, name))[1]
        self.j = j
        b = json.load(open(self.fx["brief"]))
        b["today"] = [["Alpha Man", "DEN", "@ LAL", None, 1.0, 3], ["Star Guard", "DAL", "vs SAC", "Q", 0.5, 4],
                      ["Wing One", "SAS", "vs UTA", None, 1.0, 4], ["Big Two", "DAL", "vs SAC", None, 1.0, 4],
                      ["Idle Guard", "MEM", None, None, 1.0, 3]]
        b["lineup"] = [["PG", "Alpha Man"], ["Util", "Star Guard"]]; b["bench"] = ["Wing One", "Big Two"]
        self.fx["brief"] = j("brief_ot.json", b)
        bd = json.load(open(self.fx["board"]))
        z = lambda v: {c: v for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]}
        bd["board"] += [dict(rank=4, name="Star Guard", team="DAL", pos="PG,SG", gp=60.0, z_adj=3.0, z_total=3.9, z=z(0.4)),
                        dict(rank=5, name="Wing One", team="SAS", pos="SF,PF", gp=76.0, z_adj=-1.2, z_total=-1.17, z=z(-0.1)),
                        dict(rank=6, name="Big Two", team="DAL", pos="PF,C", gp=70.0, z_adj=-2.0, z_total=-2.04, z=z(-0.2)),
                        dict(rank=7, name="Idle Guard", team="MEM", pos="PG", gp=70.0, z_adj=5.0, z_total=5.0, z=z(0.5))]
        self.fx["board"] = j("board_ot.json", bd)
        lg = json.load(open(self.fx["league_state"]))
        lg["teams"][0]["players"] += [dict(player="Star Guard", slot="UTIL", status="O", positions=["PG", "SG"]),
                                      dict(player="Wing One", slot="BN", status=None, positions=["SF", "PF"]),
                                      dict(player="Big Two", slot="BN", status=None, positions=["PF", "C"]),
                                      dict(player="Idle Guard", slot="BN", status=None, positions=["PG"])]
        self.fx["league_state"] = j("league_ot.json", lg)
        st = json.load(open(self.fx["status"]))
        st["rows"].append(dict(player="Star Guard", fantasy_team="MY TEAM", seat=10, slot="UTIL", yahoo_status="O",
                               tier="out", availability=0.0, receipts=[]))
        self.fx["status"] = j("status_ot.json", st)
        self.me = [dict(player="Alpha Man", slot="PG", positions=["PG"]), dict(player="Star Guard", slot="UTIL", positions=["PG", "SG"]),
                   dict(player="Wing One", slot="BN", positions=["SF", "PF"]), dict(player="Big Two", slot="BN", positions=["PF", "C"]),
                   dict(player="Idle Guard", slot="BN", positions=["PG"])]
        self.val = {"Alpha Man": 11.29, "Star Guard": 3.9, "Wing One": -1.17, "Big Two": -2.04, "Idle Guard": 5.0}
        # the 5 AM table: Big Two helps this matchup more than Wing One, though Wing One has the higher season value
        self.repl = {"Star Guard": dict(slot="UTIL", candidates=[
            dict(player="Big Two", d_exp=0.06, cats={"REB": 0.04, "BLK": 0.03, "PTS": -0.01}),
            dict(player="Wing One", d_exp=0.02, cats={"PTS": 0.02})])}

    def test_the_swap_follows_the_matchup_table_and_names_the_categories(self):
        b = json.load(open(self.fx["brief"]))
        out = SD.out_today(b["today"], self.me, {"Star Guard": 0.0}, self.val, self.repl)
        self.assertEqual(len(out), 1); o = out[0]
        self.assertEqual((o["player"], o["slot"], o["swap"], o["basis"]), ("Star Guard", "UTIL", "Big Two", "matchup"))
        self.assertEqual(o["d_exp"], 0.06); self.assertEqual(o["helps"], ["REB", "BLK"])
        self.assertEqual([a["player"] for a in o["alternatives"]], ["Wing One"])
        # no table row for him: the season value decides, and says so; Idle Guard has no game and is never the swap
        out = SD.out_today(b["today"], self.me, {"Star Guard": 0.0}, self.val, {})
        self.assertEqual((out[0]["swap"], out[0]["basis"]), ("Wing One", "season"))
        # a starter in a slot no bench player fits: no swap, the re-filled lineup from the daily-fill rule instead
        me = [dict(x, slot="G") if x["player"] == "Star Guard" else x for x in self.me]
        out = SD.out_today(b["today"], me, {"Star Guard": 0.0}, self.val, {})
        self.assertIsNone(out[0]["swap"]); self.assertNotIn("Star Guard", [n for s, n in out[0]["refill"]])
        # nobody Out: nothing to flag (Q is the brief's own "check before lock" line, not this banner)
        self.assertEqual(SD.out_today(b["today"], self.me, {"Star Guard": 0.5}, self.val, self.repl), [])

    def page(self):
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p, data

    def test_the_banner_is_the_first_thing_on_the_today_tab_and_reads_the_matchup_table(self):
        wm = dict(date="2026-10-21", week=1, opponent=dict(name="THEM", seat=11),
                  lineup_today=dict(date="2026-10-21", replacements=self.repl))
        self.fx["week_matchup"] = self.j("wm_ot.json", wm)
        p, data = self.page()
        self.assertEqual([o["swap"] for o in data["out_today"]], ["Big Two"])
        v = visible_dom(p, "Today", "pane-today")
        self.assertEqual(v["errors"], [])
        self.assertTrue(v["text"].lstrip().lower().startswith("out today"), v["text"][:200])  # h2 is upper-cased by CSS
        self.assertIn("Star Guard (UTIL) is Out today", v["text"]); self.assertIn("start Big Two at UTIL", v["text"])
        self.assertIn("+0.06 expected categories this week", v["text"]); self.assertIn("REB, BLK", v["text"])

    def test_without_the_table_the_banner_uses_season_value_and_says_so(self):
        p, data = self.page()
        self.assertEqual([(o["swap"], o["basis"]) for o in data["out_today"]], [("Wing One", "season")])
        v = visible_dom(p, "Today", "pane-today")
        self.assertEqual(v["errors"], []); self.assertIn("start Wing One at UTIL", v["text"])
        self.assertIn("season value", v["text"])

    def test_no_banner_when_no_starter_is_out(self):
        st = json.load(open(self.fx["status"])); st["rows"][-1].update(yahoo_status="Q", tier="questionable", availability=0.5)
        json.dump(st, open(self.fx["status"], "w"))
        p, data = self.page()
        self.assertEqual(data["out_today"], [])
        v = visible_dom(p, "Today", "pane-today")
        self.assertEqual(v["errors"], []); self.assertNotIn("out today", v["text"].lower())


class WaiverChips(unittest.TestCase):
    """Owner pick 2026-11-03 (display only): the brief's waiver dates and own drops show beside free agents on the
    Free Agents tab, matched to the board's spelling through the deck's resolver."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, notes):
        b = json.load(open(self.fx["brief"]))
        if notes is not None:
            b["waiver_notes"] = notes
        p = os.path.join(self.d, "brief_wn.json"); json.dump(b, open(p, "w")); self.fx["brief"] = p
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        out = os.path.join(self.d, "deck.html")
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
        return out, data

    def test_waiver_date_and_own_drop_show_on_the_free_agent_row(self):
        out, data = self.page(dict(read=True, window_days=3, missing_days=[],
                                   by={"Free Agent": {"waiver_date": "2026-11-04", "own_drop_date": "2026-11-03"}}))
        v = visible_dom(out, "Free Agents", "pane-fa")
        self.assertEqual(v["errors"], [])
        self.assertIn("on waivers until 2026-11-04 · you dropped him 2026-11-03", v["text"])

    def test_the_briefs_spelling_reaches_the_boards_row(self):
        out, data = self.page(dict(read=True, window_days=3, missing_days=[],
                                   by={"Free Agent Jr.": {"waiver_date": "2026-11-02", "own_drop_date": None}}))
        self.assertIn("Free Agent", data["waiver_notes"]["by"])
        v = visible_dom(out, "Free Agents", "pane-fa")
        self.assertEqual(v["errors"], []); self.assertIn("on waivers until 2026-11-02", v["text"])
        self.assertNotIn("you dropped him", v["text"])

    def test_an_older_brief_without_notes_renders_as_before(self):
        out, data = self.page(None)
        self.assertIsNone(data["waiver_notes"])
        v = visible_dom(out, "Free Agents", "pane-fa")
        self.assertEqual(v["errors"], []); self.assertNotIn("on waivers until", v["text"])


def lineup_scorecard_record():
    """lineup_log.py's scorecard shape (report/decisions/lineup_scorecard.json): two days with a suggestion, one agreed."""
    pair = lambda s, t, gap, sf, tf, night, zg: dict(start=s, sit=t, kind="better", gap=gap, start_followed=sf, sit_followed=tf, night=night, z_gap=zg)
    return dict(as_of="2026-11-04", days=3, days_agreed=1, days_graded=2, days_no_brief=0, pairs=3, pairs_with_lineup=3,
                start_followed=2, sit_followed=1, both_followed=1, night_kit=2, night_against=1, night_no_grade=0, night_no_box=0,
                gap_sum_followed=8.88, gap_sum_ignored=0.36, start_followed_rate=0.667, sit_followed_rate=0.333,
                rows=[dict(date="2026-10-26", status="graded", lineup_record=True,
                           pairs=[pair("Ty Jerome", "PJ Washington", 4.48, True, False, "against", -5.12),
                                  pair("Miles Bridges", "Collin Gillespie", 0.36, False, True, "kit", 0.54)]),
                      dict(date="2026-10-27", status="agreed", lineup_record=True, pairs=[]),
                      dict(date="2026-11-04", status="graded", lineup_record=True,
                           pairs=[pair("Kyrie Irving", "Karlo Matkovic", 7.44, True, False, "kit", 3.29)])],
                method=dict(suggested="week_matchup_<day>.json lineup_today.moves", locked="pinned Flaim daily block",
                            night="engine z over the day's box lines", caveat="per-game z noise sd 3.65 vs a 0.5 line"))


class LineupCard(unittest.TestCase):
    """Owner 2026-11-05 ("track these on a ledger ... hit/miss rate"): the Week tab shows the start/sit scorecard from
    report/decisions/lineup_scorecard.json. Read-only from the record; nothing on the deck computes a rate."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, record):
        if record is not None:
            self.fx["lineup"] = os.path.join(self.d, "lineup_scorecard.json")
            with open(self.fx["lineup"], "w") as f:
                json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p, rec, data

    def test_default_path_names_the_scorecard_and_an_absent_one_builds_with_a_pending_line(self):
        self.assertTrue(SD.default_paths("2026-11-05")["lineup"].endswith(os.path.join("report", "decisions", "lineup_scorecard.json")))
        p, rec, data = self.page(None)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        self.assertIsNone(data["lineup_scorecard"])
        dom = week_dom(p)
        self.assertEqual(dom["errors"], [])
        # owner 2026-12-07 (week-8 build list, "Remove 2 deck panels"): the start/sit ledger panel is gone
        self.assertNotIn("Start/sit calls", dom["text"]); self.assertNotIn("No start/sit day on the ledger yet", dom["text"])

    def test_record_renders_the_rates_and_the_pairs_from_the_record_only(self):
        p, rec, data = self.page(lineup_scorecard_record())
        self.assertEqual(DRC.check(p)["status"], "PASS")
        self.assertTrue(rec["inputs"]["lineup"]["present"])
        dom = week_dom(p)
        self.assertEqual(dom["errors"], [])
        t = dom["text"]
        # owner 2026-12-07 ("Remove 2 deck panels"): a ledger on record still draws no start/sit panel
        self.assertNotIn("Start/sit calls", t)
        self.assertNotIn("2 / 3 (67%)", t); self.assertNotIn("Suggestions, by day", t)
        self.assertLessEqual(week_dom(p, width=390)["page_overflow"], 0)


class SwapGrid(unittest.TestCase):
    """Owner 2026-11-05 ("recommend roster moves for daily matchups ... dynamic based on the categorical needs of the
    matchup ... heat map"): the Today tab's swap grid — every bench->starter pair for today from the 5 AM replacement
    table, filtered by this build's status, ranked by the change in expected categories, shaded by category."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        self.today = [["Alpha Man", "DEN", "@ LAL", None, 1.0, 3], ["Star Guard", "DAL", "vs SAC", None, 1.0, 4],
                      ["Wing One", "SAS", "vs UTA", None, 1.0, 4], ["Big Two", "DAL", "vs SAC", None, 1.0, 4],
                      ["Idle Guard", "MEM", None, None, 1.0, 3]]
        self.me = [dict(player="Alpha Man", slot="PG", positions=["PG"]), dict(player="Star Guard", slot="UTIL", positions=["PG", "SG"]),
                   dict(player="Wing One", slot="BN", positions=["SF", "PF"]), dict(player="Big Two", slot="BN", positions=["PF", "C"]),
                   dict(player="Idle Guard", slot="BN", positions=["PG"])]
        self.repl = {"Star Guard": dict(slot="UTIL", candidates=[dict(player="Big Two", d_exp=0.06, cats={"REB": 0.04, "BLK": 0.03, "PTS": -0.01}),
                                                                   dict(player="Wing One", d_exp=0.02, cats={"PTS": 0.02}),
                                                                   dict(player="Idle Guard", d_exp=0.5, cats={"PTS": 0.5})]),
                     "Alpha Man": dict(slot="PG", candidates=[dict(player="Idle Guard", d_exp=0.4, cats={"AST": 0.4})])}

    def test_ranked_filtered_by_todays_games_and_status_and_marked_when_the_kit_named_it(self):
        g = SD.swap_grid(self.today, self.me, {}, self.repl, moves=[dict(start="Wing One", sit="Star Guard")])
        self.assertEqual([(r["start"], r["sit"]) for r in g], [("Big Two", "Star Guard"), ("Wing One", "Star Guard")])  # Idle Guard: no game
        self.assertEqual(g[0]["slot"], "UTIL"); self.assertEqual(g[0]["d_exp"], 0.06); self.assertEqual(g[0]["cats"]["REB"], 0.04)
        self.assertFalse(g[0]["kit"]); self.assertTrue(g[1]["kit"])
        # the starter Out by this build's status belongs to the Out-today card, not the grid; a bench player Out drops
        self.assertEqual(SD.swap_grid(self.today, self.me, {"Star Guard": 0.0}, self.repl), [])
        self.assertEqual([r["start"] for r in SD.swap_grid(self.today, self.me, {"Big Two": 0.0}, self.repl)], ["Wing One"])
        self.assertEqual(SD.swap_grid(self.today, self.me, {}, None), []); self.assertEqual(SD.swap_grid(None, self.me, {}, self.repl), [])
        self.assertEqual(len(SD.swap_grid(self.today, self.me, {}, self.repl, top=1)), 1)

    def test_only_swaps_that_help_once_per_bench_player_at_most_three_and_keep_otherwise(self):
        """Owner 2026-11-18 ("dialed down to top 1-3 player suggestions ... more concise with its decision"): the card
        had listed six PJ Washington pairs, every one costing categories."""
        g = SD.swap_grid(self.today, self.me, {}, self.repl)
        self.assertEqual([(r["start"], r["small"]) for r in g], [("Big Two", False), ("Wing One", True)])   # 0.02 < 0.05
        self.assertIsNone(SD.swap_keep(self.today, self.me, {}, self.repl))
        today = self.today + [["Guard Three", "DAL", "vs SAC", None, 1.0, 4], ["Wing Four", "SAS", "vs UTA", None, 1.0, 4],
                              ["Big Five", "DAL", "vs SAC", None, 1.0, 4], ["Bench Six", "DAL", "vs SAC", None, 1.0, 4]]
        me = self.me + [dict(player=n, slot="BN", positions=["PG"]) for n in ("Wing Four", "Big Five", "Bench Six")] \
            + [dict(player="Guard Three", slot="PG", positions=["PG"])]
        repl = {"Star Guard": dict(slot="UTIL", candidates=[dict(player="Big Two", d_exp=0.09, cats={}), dict(player="Wing Four", d_exp=0.07, cats={}),
                                                            dict(player="Big Five", d_exp=0.03, cats={}), dict(player="Bench Six", d_exp=0.01, cats={})]),
                "Guard Three": dict(slot="PG", candidates=[dict(player="Big Two", d_exp=0.08, cats={}), dict(player="Wing One", d_exp=-0.02, cats={})])}
        self.assertEqual([(r["start"], r["sit"]) for r in SD.swap_grid(today, me, {}, repl)],
                         [("Big Two", "Star Guard"), ("Wing Four", "Star Guard"), ("Big Five", "Star Guard")])   # Big Two once; three at most
        # every swap costs categories: none suggested, and the closest is named for the keep line
        bad = {"Star Guard": dict(slot="UTIL", candidates=[dict(player="Big Two", d_exp=-0.026, cats={}), dict(player="Wing One", d_exp=-0.010, cats={})])}
        self.assertEqual(SD.swap_grid(self.today, self.me, {}, bad), [])
        k = SD.swap_keep(self.today, self.me, {}, bad)
        self.assertEqual((k["start"], k["sit"], k["d_exp"]), ("Wing One", "Star Guard", -0.010))
        self.assertIsNone(SD.swap_keep(self.today, self.me, {}, None))

    def test_the_card_renders_the_heat_map_from_the_record_and_a_pending_line_without_one(self):
        j = lambda name, obj: (json.dump(obj, open(os.path.join(self.d, name), "w")), os.path.join(self.d, name))[1]
        b = json.load(open(self.fx["brief"])); b["today"] = self.today; b["lineup"] = [["PG", "Alpha Man"], ["Util", "Star Guard"]]; b["bench"] = ["Wing One", "Big Two"]
        self.fx["brief"] = j("brief_sg.json", b)
        lg = json.load(open(self.fx["league_state"]))
        lg["teams"][0]["players"] += [dict(player="Star Guard", slot="UTIL", status=None, positions=["PG", "SG"]),
                                      dict(player="Wing One", slot="BN", status=None, positions=["SF", "PF"]),
                                      dict(player="Big Two", slot="BN", status=None, positions=["PF", "C"])]
        self.fx["league_state"] = j("league_sg.json", lg)
        bd = json.load(open(self.fx["board"])); z = lambda v: {c: v for c in ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]}
        bd["board"] += [dict(rank=4, name="Star Guard", team="DAL", pos="PG,SG", gp=60.0, z_adj=3.0, z_total=3.9, z=z(0.4)),
                        dict(rank=5, name="Wing One", team="SAS", pos="SF,PF", gp=76.0, z_adj=-1.2, z_total=-1.17, z=z(-0.1)),
                        dict(rank=6, name="Big Two", team="DAL", pos="PF,C", gp=70.0, z_adj=-2.0, z_total=-2.04, z=z(-0.2))]
        self.fx["board"] = j("board_sg.json", bd)
        wm = week_matchup_record(); wm["lineup_today"] = dict(date="2026-10-21", games_today=True, moves=[], replacements=self.repl)
        self.fx["week_matchup"] = j("wm_sg.json", wm)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertEqual([(r["start"], r["sit"]) for r in data["swap_grid"]], [("Big Two", "Star Guard"), ("Wing One", "Star Guard")])
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        self.assertEqual(DRC.check(p)["status"], "PASS")
        dom = visible_dom(p, "Today", "pane-today")
        self.assertEqual(dom["errors"], [])
        t = dom["text"]
        self.assertIn("Start/sit today".upper(), t.upper())
        self.assertIn("1. Start Big Two for Star Guard (UTIL): +0.060 categories this week — helps REB +4.0, BLK +3.0 · costs PTS -1.0", t)
        self.assertIn("2. Start Wing One for Star Guard (UTIL): +0.020 categories this week (small) — helps PTS +2.0", t)
        self.assertNotIn("Each cell", t)                                    # the heat map is folded under "Category detail"
        self.assertIn("Category detail", t)
        # every swap costs categories (the owner's screenshot of 2026-11-18): one line, keep the lineup
        wm2 = week_matchup_record(); wm2["lineup_today"] = dict(date="2026-10-21", games_today=True, moves=[], replacements={
            "Star Guard": dict(slot="UTIL", candidates=[dict(player="Big Two", d_exp=-0.026, cats={"REB": -0.014}),
                                                        dict(player="Wing One", d_exp=-0.010, cats={"AST": 0.015, "FG%": -0.023})])})
        self.fx["week_matchup"] = j("wm_sg2.json", wm2)
        html3, data3, _ = SD.build(self.fx, date="2026-10-21")
        self.assertEqual(data3["swap_grid"], []); self.assertEqual(data3["swap_keep"]["start"], "Wing One")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html3)
        d3 = visible_dom(p, "Today", "pane-today")
        self.assertEqual(d3["errors"], [])
        self.assertIn("Keep your lineup. No bench swap adds categories this week; the closest, start Wing One for Star Guard, costs 0.010.", d3["text"])
        self.assertNotIn("Big Two for", d3["text"])
        # no record: the card says so, nothing else changes
        self.fx.pop("week_matchup")
        html2, data2, _ = SD.build(self.fx, date="2026-10-21")
        self.assertEqual(data2["swap_grid"], [])
        with open(p, "w", encoding="utf-8") as f:
            f.write(html2)
        self.assertIn("nothing to swap", visible_dom(p, "Today", "pane-today")["text"])


def compare_dom(html_path, tab, pane, picks):
    """Tick the named players in a pane's pick lists and read the season-compare card's text (None when absent)."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.click(f"nav.tabs button:has-text('{tab}')")
            for name in picks:
                pg.click(f"#{pane} .plist label:has-text('{name}') input")
            return dict(errors=errs, text=pg.evaluate(f"() => {{ const c=document.querySelector('#{pane} #season-compare'); return c? c.innerText : null }}"),
                        best=pg.evaluate(f"() => [...document.querySelectorAll('#{pane} #season-compare td.best')].map(x=>x.textContent)"),
                        align=pg.evaluate(f"() => {{ const t=document.querySelector('#{pane} #season-compare table'); if(!t) return null; "
                                          "const a=e=>getComputedStyle(e).textAlign; const r=t.rows; "
                                          "return {head:[a(r[0].cells[1]),a(r[0].cells[2])], body:[a(r[1].cells[1]),a(r[1].cells[2])]} }"))
        finally:
            b.close()


class SeasonCompare(unittest.TestCase):
    """Owner 2026-11-06 ("when I select 2 players, have their SEASON TOTAL stats displayed side by side ... add FG%, FT%,
    and 3PM"): on the Trade Analyzer and Free Agents tabs, exactly two picked players show their season totals from the
    form record, the better figure marked (fewer turnovers better). Read-only; nothing computed beyond a sum."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        self.fx["form"] = os.path.join(self.d, "form.json")
        with open(self.fx["form"], "w") as f:
            json.dump(form_record(), f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.p = os.path.join(self.d, "deck.html")
        with open(self.p, "w", encoding="utf-8") as f:
            f.write(html)

    def test_two_picks_on_the_free_agents_tab_show_totals_with_the_better_marked(self):
        d = compare_dom(self.p, "Free Agents", "pane-fa", ["Bench Guy", "Free Agent"])
        self.assertEqual(d["errors"], [])
        t = d["text"]
        self.assertIn("SEASON TOTALS — BENCH GUY VS FREE AGENT", t.upper())
        self.assertIn("50.0% (5/10)", t); self.assertIn("100.0% (2/2)", t)      # FG%, FT% as made/attempted
        self.assertIn("1 · 12.0", t); self.assertIn("1 · 20.0", t)                # games · min/g
        self.assertIn("PTS", t); self.assertIn("3PM", t); self.assertIn("TO", t)
        self.assertIn("10", d["best"])                                           # Free Agent's 10 pts (18.0 per 36 × 20 min) beats Bench Guy's 4
        self.assertEqual(len([x for x in d["best"] if x == "2"]), 0)             # equal figures (2 tov each) mark nobody

    def test_each_name_sits_over_its_own_figures(self):
        """Owner 2026-11-12 (screenshot): the two names were right-aligned over centered figures. The header cells
        take the alignment of the cells under them."""
        d = compare_dom(self.p, "Trade Analyzer", "pane-trade", ["Alpha Man", "Bench Guy"])
        self.assertEqual(d["errors"], [])
        self.assertEqual(d["align"]["head"], d["align"]["body"])
        self.assertEqual(d["align"]["head"], ["center", "center"])

    def test_one_pick_shows_nothing_and_the_trade_tab_compares_across_sides(self):
        self.assertIsNone(compare_dom(self.p, "Free Agents", "pane-fa", ["Bench Guy"])["text"])
        d = compare_dom(self.p, "Trade Analyzer", "pane-trade", ["Alpha Man", "Bench Guy"])   # the fixture's other roster has no board rows
        self.assertEqual(d["errors"], [])
        self.assertIn("ALPHA MAN VS BENCH GUY", d["text"].upper()); self.assertIn("2 · 33.0", d["text"]); self.assertIn("1 · 12.0", d["text"])

    def test_a_player_without_box_scores_says_so(self):
        fr = form_record()
        for r in fr["rows"]:
            if r["name"] == "Free Agent":
                r.update(games=0, mpg=None, per36={}, per_game={}, totals={}, fg=dict(made=0, att=0, pct=None), ft=dict(made=0, att=0, pct=None))
        with open(self.fx["form"], "w") as f:
            json.dump(fr, f)
        html, _, _ = SD.build(self.fx, date="2026-10-21")
        with open(self.p, "w", encoding="utf-8") as f:
            f.write(html)
        d = compare_dom(self.p, "Free Agents", "pane-fa", ["Bench Guy", "Free Agent"])
        self.assertEqual(d["errors"], []); self.assertIn("No box scores yet for Free Agent", d["text"] or "")


class AfternoonLineupRefresh(unittest.TestCase):
    """Owner 2026-11-06 ("refresh the lineup side only"): the 3 PM build recomputes the week-matchup record from the
    afternoon roster, status and pull (no simulator) and the page reads it; when the refresh cannot run, the 5 AM
    record stands and the step says so."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d); self.out = os.path.join(self.d, "out")
        self._refresh = SD.afternoon_lineup_refresh; self._dp = SD.default_paths

    def tearDown(self):
        SD.afternoon_lineup_refresh = self._refresh; SD.default_paths = self._dp

    def run_main(self):
        argv = sys.argv; sys.argv = ["season_deck.py", "--date", "2026-10-21", "--out", self.out, "--phase", "pm"]
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                SD.main()
        finally:
            sys.argv = argv
        return buf.getvalue()

    def test_a_refreshed_record_is_read_pinned_and_announced(self):
        wm = week_matchup_record(); wm["phase"] = "pm"
        wm["lineup_today"] = dict(date="2026-10-21", games_today=True, moves=[], replacements={}, slots={"Alpha Man": "PG", "Bench Guy": "BN"})
        pm = os.path.join(self.d, "week_matchup_2026-10-21_pm.json"); json.dump(wm, open(pm, "w"))
        SD.default_paths = lambda date, phase="am": self.fx
        SD.afternoon_lineup_refresh = lambda date, briefs_dir=None: (pm, None)
        out = self.run_main()
        self.assertIn("lineup side refreshed (week_matchup_2026-10-21_pm.json)", out)
        rec = json.load(open(os.path.join(self.out, "deck_record_2026-10-21_pm.json")))
        self.assertTrue(rec["inputs"]["week_matchup"]["path"].endswith("week_matchup_2026-10-21_pm.json"))
        dom = visible_dom(os.path.join(self.out, "deck_2026-10-21_pm.html"), "Today", "pane-today")
        self.assertEqual(dom["errors"], [])
        self.assertIn("today's lineup, the start/sit pairs and this week's adds are from the 3 PM run", dom["text"])
        self.assertIn("LINEUP\nPG\tAlpha Man", dom["text"])   # the Lineup card from the afternoon slots (Bench Guy on BN is not listed)

    def test_a_failed_refresh_keeps_the_morning_record_and_says_so(self):
        SD.default_paths = lambda date, phase="am": self.fx
        SD.afternoon_lineup_refresh = lambda date, briefs_dir=None: (None, "FileNotFoundError: no pull")
        out = self.run_main()
        self.assertIn("lineup refresh did not run (FileNotFoundError: no pull), the 5 AM record stands", out)
        dom = visible_dom(os.path.join(self.out, "deck_2026-10-21_pm.html"), "Today", "pane-today")
        self.assertIn("the lineup, waiver pairs and title odds are from the 5 AM run", dom["text"])


class StartedGamesPage(unittest.TestCase):
    """Owner 2026-12-28 ("1", started games on the 3 PM page): the page says how many of today's games had started when it
    was built, or that the tip times could not be read, and names no move a started game rules out."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def tips(self, **k):
        return dict(dict(file="tips_2026-10-21_pm.json", as_of="2026-10-21T22:03:50Z", checked="2026-10-21T22:04Z", games=8, started=[],
                         teams=[], off=[], off_teams=[], mine=[]), **k)

    def today(self, tips, slots=None, refreshed=True, **wm_extra):
        wm = week_matchup_record()
        wm["lineup_today"] = dict(date="2026-10-21", games_today=True, moves=[], replacements={}, slots=slots or {"Alpha Man": "PG", "Bench Guy": "BN"})
        if refreshed:
            wm["phase"] = "pm"
        if tips is not None:
            wm["tips"] = tips
        wm.update(wm_extra)
        p = os.path.join(self.d, "wm_pm.json"); json.dump(wm, open(p, "w"))
        html, data, _ = SD.build(dict(self.fx, week_matchup=p), date="2026-10-21", phase="pm")
        out = os.path.join(self.d, "deck.html"); open(out, "w", encoding="utf-8").write(html)
        return visible_dom(out, "Today", "pane-today"), data

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_note_says_how_many_games_had_started(self):
        dom, _ = self.today(self.tips(started=["BOS at DET", "NYK at MIA"], teams=["BOS", "DET", "MIA", "NYK"]))
        self.assertEqual(dom["errors"], [])
        self.assertIn("2 of today's 8 games had started (BOS at DET, NYK at MIA): their players are left out of today's pickups and lineup moves.", dom["text"])
        one = self.today(self.tips(started=["BOS at DET"], teams=["BOS", "DET"], off=["CHI at ATL"], off_teams=["ATL", "CHI"]))[0]["text"]
        self.assertIn("1 of today's 8 games had started (BOS at DET)", one); self.assertIn("Postponed or canceled: CHI at ATL.", one)

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_tip_times_that_could_not_be_read_are_said_and_nothing_started_is_quiet(self):
        text = self.today(self.tips(file=None, games=0, warning="tip times could not be read (FileNotFoundError): ..."))[0]["text"]
        self.assertIn("Today's tip times could not be read: check that a game has not started before you make a move for today.", text)
        for t in (self.tips(), None):
            text = self.today(t)[0]["text"]
            self.assertNotIn("had started", text); self.assertNotIn("tip times", text)

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_an_afternoon_page_on_the_morning_record_says_a_game_can_have_started(self):
        self.assertIn("they can be out of date after a roster move, a new injury or a tip-off", self.today(None, refreshed=False)[0]["text"])

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_a_bench_player_whose_game_has_started_is_given_that_reason(self):
        b = json.load(open(self.fx["brief"]))
        b["today"] = [["Alpha Man", "DEN", "@ LAL", None, 1.0, 3], ["Bench Guy", "DAL", "vs BOS", None, 1.0, 3]]
        json.dump(b, open(self.fx["brief"], "w"))
        text = self.today(self.tips(started=["BOS at DAL"], teams=["BOS", "DAL"], mine=["Bench Guy"]))[0]["text"]
        self.assertIn("Bench Guy already playing — nothing to swap.", text); self.assertNotIn("Bench Guy fits no open slot", text)

    @unittest.skipUnless(RENDER_OK, RENDER_WHY)
    def test_the_pickup_check_reads_the_afternoons_own_pair(self):
        # the decision card is the 5 AM run's; its "made today before tip" can name a game that has started by 3 PM
        pair = dict(add="John Collins", drop="Kris Dunn")
        self.fx["decision_card"] = os.path.join(self.d, "dc.json")
        json.dump(dict(DecisionCardDeck.CARD, pairs=[dict(DecisionCardDeck.CARD["pairs"][0], week=dict(pair, timing="same day", d_exp=0.31, p_5plus=0.8, d_p_5plus=0.05))]),
                  open(self.fx["decision_card"], "w"))
        pm = [dict(pair, timing="after tonight", d_exp=0.12, p_5plus=0.77, d_p_5plus=0.02)]
        text = self.today(self.tips(started=["UTA at ATL"], teams=["ATL", "UTA"]), pair_checks=pm)[0]["text"]
        self.assertIn("+2.0 points (+0.12 categories)", text); self.assertNotIn("made today before tip", text)
        self.assertIn("+5.0 points (+0.31 categories), made today before tip", self.today(None, refreshed=False, pair_checks=pm)[0]["text"])

    def test_the_out_today_card_offers_nobody_whose_game_has_started(self):
        me = [dict(player="Star", slot="C", positions=["C"]), dict(player="Early", slot="BN", positions=["C"]),
              dict(player="Later", slot="BN", positions=["C"]), dict(player="Locked", slot="UTIL", positions=["C"])]
        rows = [[p["player"], "X", "vs Y", None, 1.0, 1] for p in me]
        val = {"Star": 5.0, "Early": 3.0, "Later": 1.0, "Locked": 0.5}
        one = lambda avail, started: SD.out_today(rows, me, avail, val, {}, started=started)
        self.assertEqual(one({"Star": 0.0}, ())[0]["swap"], "Early")
        self.assertEqual(one({"Star": 0.0}, {"Early", "Locked"})[0]["swap"], "Later")
        self.assertEqual(one({"Star": 0.0}, {"Star"}), [])                       # his own game has started: his slot is locked
        r = one({"Star": 0.0, "Later": 0.0}, {"Early", "Locked"})[0]             # nobody left to bring in: the refill moves no locked player
        self.assertIsNone(r["swap"]); self.assertEqual(r["refill"], [["UTIL", "Locked"]])

    def test_the_afternoon_refresh_reads_the_days_tip_pin(self):
        import week_matchup as WM
        seen, keep = {}, WM.build
        self.addCleanup(setattr, WM, "build", keep)
        WM.build = lambda date, paths, **k: seen.update(paths) or {}
        SD.afternoon_lineup_refresh("2026-12-27", briefs_dir=self.d)
        self.assertTrue(seen["tips"].endswith(os.path.join("data", "status", "tips_2026-12-27_pm.json")))


class StatusRangeLine(unittest.TestCase):
    """Owner 2026-11-10 (audit F2, council ruling): the live week tile says both ends when the week card carries a
    status range (one of my players tagged Questionable with a game left): plays every game, sits every game."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, record):
        self.fx["week_matchup"] = os.path.join(self.d, "wm.json")
        with open(self.fx["week_matchup"], "w") as f:
            json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p

    def _rec(self, rng):
        r = week_matchup_record()
        for x in r["cats"]:
            x["p_win"] = 0.5
        r["exp_cats"], r["p_5plus"], r["status_range"] = 5.1, 0.693, rng
        return r

    def test_the_tile_names_the_player_and_both_ends(self):
        dom = today_dom(self.page(self._rec(dict(players=[dict(player="Kel'el Ware", availability=0.5)],
                                                 plays=dict(p_5plus=0.824, exp_cats=5.64), sits=dict(p_5plus=0.551, exp_cats=4.6)))))
        self.assertEqual(dom["errors"], [])
        for s in ("5+ of 9: 69.3%", "Kel'el Ware is Questionable", "plays every game: 82.4%", "sits all week: 55.1%"):
            self.assertIn(s, dom["text"])

    def test_two_players_are_both_named(self):
        dom = today_dom(self.page(self._rec(dict(players=[dict(player="A One", availability=0.5), dict(player="B Two", availability=0.75)],
                                                 plays=dict(p_5plus=0.8, exp_cats=5.5), sits=dict(p_5plus=0.4, exp_cats=4.2)))))
        self.assertEqual(dom["errors"], [])
        for s in ("A One and B Two are Questionable", "both play every game: 80.0%", "both sit all week: 40.0%"):
            self.assertIn(s, dom["text"])

    def test_no_line_without_a_range_or_on_an_older_record(self):
        for rng in (None, "absent"):
            r = self._rec(None)
            if rng == "absent":
                del r["status_range"]
            dom = today_dom(self.page(r))
            self.assertEqual(dom["errors"], [])
            self.assertNotIn("Questionable", dom["text"]); self.assertNotIn("every game", dom["text"])


class DecisionCardDeck(unittest.TestCase):
    """Owner 2026-11-10 (pick "Decision card + watchdog"): the Today tab draws the day's decision card when its
    record exists: each pair in both worlds and this week, the flip line, the band line. No record, no card."""
    CARD = dict(date="2026-10-21", seasons=10000, base=dict(never=12.3, on_time=21.9),
                pairs=[dict(add="John Collins", drop="Kris Dunn", never=dict(title=15.7, d_title=3.44), on_time=dict(title=23.4, d_title=1.52),
                            week=dict(d_exp=-0.05, p_5plus=0.817, d_p_5plus=-0.007)),
                       dict(add="John Collins", drop="Cameron Johnson", never=dict(title=13.9, d_title=1.57), on_time=dict(title=24.4, d_title=2.52),
                            week=None)],
                order=dict(never=[], on_time=[]), rank_flip=True,
                robust=dict(add="John Collins", drop="Kris Dunn", constant="weekly_availability", held=4, holds=True, low=2.61, high=3.94,
                            variants=[dict(label="a", d_title=2.8)] * 4),
                notes=[], label="Display only: the brief's ranking and the headline title share are unchanged.")

    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def page(self, card):
        if card is not None:
            self.fx["decision_card"] = os.path.join(self.d, "dc.json")
            with open(self.fx["decision_card"], "w") as f:
                json.dump(card, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p, rec

    def test_the_card_shows_both_worlds_the_flip_and_the_band(self):
        p, rec = self.page(self.CARD)
        dom = today_dom(p)
        self.assertEqual(dom["errors"], [])
        for s in ("Pickup check", "John Collins", "Kris Dunn", "never return", "return on time", "+3.4", "+1.5", "+2.5",
                  "−0.7 points", "not shown", "The order changes between the two worlds", "holds in 4 of 4 settings",
                  "12.3%", "21.9%", "Display only"):
            self.assertIn(s, dom["text"])
        self.assertIs(rec["inputs"]["decision_card"]["present"], True)

    def test_the_same_order_says_so_and_an_unscored_world_says_so(self):
        c = dict(self.CARD, rank_flip=False)
        self.assertIn("The order is the same in both worlds", today_dom(self.page(c)[0])["text"])
        c = dict(self.CARD, rank_flip=None, base=dict(never=12.3, on_time=None), robust=None,
                 pairs=[dict(self.CARD["pairs"][0], on_time=None)], notes=["no il_return record for the day: the return world is not scored"])
        dom = today_dom(self.page(c)[0])
        self.assertEqual(dom["errors"], [])
        self.assertIn("not scored", dom["text"]); self.assertNotIn("holds in", dom["text"])

    def test_no_record_or_no_pair_draws_no_card(self):
        self.assertNotIn("Pickup check", today_dom(self.page(None)[0])["text"])
        dom = today_dom(self.page(dict(self.CARD, pairs=[], robust=None, rank_flip=None))[0])
        self.assertEqual(dom["errors"], []); self.assertNotIn("Pickup check", dom["text"])

    def test_the_default_paths_name_the_days_card(self):
        self.assertTrue(SD.default_paths("2026-11-10")["decision_card"].endswith(os.path.join("report", "briefs", "decision_card_2026-11-10.json")))



class AddsLine(unittest.TestCase):
    """Owner 2026-11-10 (pick "P5 + P7"): the live week tile says the adds used against the league's weekly limit."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)

    def text(self, adds):
        r = week_matchup_record()
        for x in r["cats"]:
            x["p_win"] = 0.5
        r["exp_cats"], r["p_5plus"] = 4.5, 0.5
        if adds != "absent":
            r["adds_this_week"] = adds
        self.fx["week_matchup"] = os.path.join(self.d, "wm.json")
        with open(self.fx["week_matchup"], "w") as f:
            json.dump(r, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        dom = today_dom(p)
        self.assertEqual(dom["errors"], [])
        return dom["text"]

    def test_used_of_limit_with_the_names(self):
        t = self.text(dict(used=1, limit=4, left=3, players=["Alex Caruso"], note=None))
        self.assertIn("Adds this week: 1 of 4 used (Alex Caruso); 3 left.", t)

    def test_none_used_and_the_limit_reached(self):
        self.assertIn("Adds this week: 0 of 4 used; 4 left.", self.text(dict(used=0, limit=4, left=4, players=[], note=None)))
        self.assertIn("Adds this week: 4 of 4 used (A, B, C, D); none left.", self.text(dict(used=4, limit=4, left=0, players=["A", "B", "C", "D"], note=None)))

    def test_no_limit_on_record_shows_the_count_only(self):
        t = self.text(dict(used=2, limit=None, left=None, players=["A", "B"], note="the weekly limit is not on record"))
        self.assertIn("Adds this week: 2 used (A, B); the weekly limit is not on record.", t)

    def test_an_older_record_draws_no_line(self):
        self.assertNotIn("Adds this week", self.text("absent"))


class PlayoffGamesColumn(unittest.TestCase):
    """Owner 2026-11-10 (pick "Playoff games column"): each board row carries its NBA team's games in the fantasy
    playoff weeks (the league schedule's playoff_weeks, counted from the season's game file); display only. The
    simulator still plays every week at the same games per player."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        self.fx["games"] = os.path.join(self.d, "games.csv"); self.fx["league_schedule"] = os.path.join(self.d, "sched.json")
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.team = data["board"]["board"][0]["team"]            # a pool code the fixture board really carries
        import co_gm
        code = {v: k for k, v in co_gm.TEAM_CODE.items()}.get(self.team, self.team)   # the schedule file's spelling
        with open(self.fx["games"], "w") as f:
            f.write("date,yahoo_week,visitor,home,note\n"
                    f"2027-03-01,18,{code},XXX,\n2027-03-03,18,YYY,{code},\n2027-03-09,19,{code},YYY,\n"
                    f"2027-03-16,20,XXX,{code},\n2027-02-20,17,{code},XXX,\n2027-03-25,21,{code},XXX,\n")
        json.dump(dict(regular_season_weeks=17, playoff_weeks=[18, 19, 20]), open(self.fx["league_schedule"], "w"))

    def test_the_rows_and_the_page_carry_the_count(self):
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        row = data["board"]["board"][0]
        self.assertEqual(row["po_games"], 4)                      # 2 + 1 + 1; weeks 17 and 21 are not playoff weeks
        self.assertEqual(data["playoff"]["weeks"], [18, 19, 20]); self.assertEqual(data["playoff"]["by_team"][self.team], [2, 1, 1])
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        v = visible_dom(p, "Board", "pane-board")
        self.assertEqual(v["errors"], [])
        self.assertIn("PO G", v["text"].upper())
        self.assertTrue(any("weeks 18" in t and "2 + 1 + 1" in t for t in v["titles"]), v["titles"][:8])

    def test_a_team_with_no_game_listed_shows_a_dash_not_zero(self):
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        other = [r for r in data["board"]["board"] if r["team"] != self.team]
        self.assertTrue(other); self.assertTrue(all(r["po_games"] is None for r in other))

    def test_without_the_files_there_is_no_column(self):
        del self.fx["games"]
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertIsNone(data["playoff"]); self.assertNotIn("po_games", data["board"]["board"][0])
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        v = visible_dom(p, "Board", "pane-board")
        self.assertEqual(v["errors"], []); self.assertNotIn("PO G", v["text"].upper())


class FaabBids(unittest.TestCase):
    """Owner 2026-11-10 (pick "FAAB bid history table"): the league's winning bids from the transaction record
    (manager_log.py pins Yahoo's faab_bid), newest first, on the League tab; display only, no bid advice."""
    K = "478.l.36464.t."

    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        self.fx["league_tx"] = os.path.join(self.d, "transactions.json")
        self.fx["yahoo_pull"] = os.path.join(self.d, "pull.json")
        self.fx["league"] = os.path.join(self.d, "league_table.json")       # the League tab draws its cards from a league record
        json.dump(league_record(), open(self.fx["league"], "w"))
        json.dump(dict(rows=[
            dict(type="add", date="2026-11-10", team_ids=[self.K + "11"], players_added=[dict(name="Alex Caruso")], faab_bid=15),
            dict(type="add", date="2026-10-26", team_ids=[self.K + "9"], players_added=[dict(name="Anthony Black")], faab_bid=100),
            dict(type="add", date="2026-11-08", team_ids=[self.K + "11"], players_added=[dict(name="Cameron Johnson")], faab_bid=None),
            dict(type="drop", date="2026-11-09", team_ids=[self.K + "9"], players_added=[], faab_bid=None)]), open(self.fx["league_tx"], "w"))
        json.dump(dict(source="flaim", rosters={self.K + "11": dict(teamName="MINE", players=[]), self.K + "9": dict(teamName="ROOKS", players=[])},
                       free_agents=dict(freeAgents=[])), open(self.fx["yahoo_pull"], "w"))

    def test_the_bids_are_listed_newest_first_with_team_names(self):
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertEqual(data["faab"]["bids"], [dict(date="2026-11-10", team="MINE", player="Alex Caruso", bid=15),
                                                dict(date="2026-10-26", team="ROOKS", player="Anthony Black", bid=100)])
        self.assertEqual((data["faab"]["n"], data["faab"]["low"], data["faab"]["median"], data["faab"]["high"]), (2, 15, 57.5, 100))
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        v = visible_dom(p, "League", "pane-league")
        self.assertEqual(v["errors"], [])
        # owner 2026-12-07 ("Remove 2 deck panels"): the bids stay in the page's data, the League tab draws no panel
        self.assertNotIn("WINNING BIDS", v["text"].upper()); self.assertNotIn("2 winning bids", v["text"])

    def test_a_team_key_with_no_name_keeps_its_key_and_no_record_draws_no_card(self):
        os.remove(self.fx["yahoo_pull"])
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertEqual(data["faab"]["bids"][0]["team"], "team 11")
        os.remove(self.fx["league_tx"])
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        self.assertIsNone(data["faab"])
        p = os.path.join(self.d, "deck.html"); open(p, "w", encoding="utf-8").write(html)
        v = visible_dom(p, "League", "pane-league")
        self.assertEqual(v["errors"], []); self.assertNotIn("WINNING BIDS", v["text"].upper())


class DecisionCardFirstCut(DecisionCardDeck):
    """Owner 2026-11-11 (audit pick C): an add the room rule removes on an IL return is named in the return column."""
    def test_the_return_column_names_the_add_that_leaves(self):
        import copy
        card = copy.deepcopy(self.CARD)
        card["pairs"][0]["on_time"]["first_cut"] = dict(when="Tyrese Haliburton", return_date="2026-11-13", week=4)
        p, rec = self.page(card)
        dom = today_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertIn("John Collins leaves when Tyrese Haliburton returns", dom["text"])

    def test_the_week_column_says_when_a_swap_must_be_made_for_its_price_to_hold(self):
        # owner 2026-12-28 (council 4-1): the week card prices a pair from the day it is made, not from tomorrow
        import copy
        card = copy.deepcopy(self.CARD)
        card["pairs"][0]["week"]["timing"] = "same day"
        p, rec = self.page(card)
        dom = today_dom(p)
        self.assertEqual(dom["errors"], [])
        self.assertIn("categories), made today before tip", dom["text"])
        html = open(p, encoding="utf-8").read()
        self.assertNotIn("the add counted from tomorrow", html)
        self.assertIn("priced from the day the swap is made", html)


def draft_check_record():
    """A draft check as draft_check.py writes it (two picks, one disagreement, three teams)."""
    row = lambda name, pre, act, g, tg=10, **k: dict(name=name, pre=pre, pre_rank=1, act=act, act_rank=2, games=g, team_games=tg, **k)
    return dict(date="2026-10-19", window=["2026-10-20", "2026-10-20"], days=1, min_games=5, top_n=156, weeks_graded=[1],
                picks=[row("Alpha Man", 2.5, 4.25, 9, pick=10), row("Bench Guy", -1.5, -3.75, 2, pick=15)],
                preferred=[dict(pick=15, mine=row("Bench Guy", -1.5, -3.75, 2), card=row("Free Agent", 0.5, 1.25, 8))],
                teams=[dict(name="RIVAL ONE", seat=3, mine=False, rank=1, wins=6, losses=3, ties=0, pre_title=12.5, pre_rank=2),
                       dict(name="MY TEAM", seat=10, mine=True, rank=2, wins=5, losses=4, ties=0, pre_title=21.5, pre_rank=1),
                       dict(name="RIVAL TWO", seat=5, mine=False, rank=3, wins=2, losses=7, ties=0, pre_title=3.5, pre_rank=3)],
                team_rank_agreement=0.5,
                cats=[dict(cat=c, plan=55.0, won=1, lost=0, tied=0) for c in ["FG%", "FT%", "3PTM", "PTS", "REB", "ST", "BLK", "TO"]]
                     + [dict(cat="AST", plan=33.0, won=0, lost=1, tied=0)],
                scatter=[dict(name="Alpha Man", pre=2.5, act=4.25, games=9, mine=True), dict(name="Free Agent", pre=0.5, act=1.25, games=8, mine=False)],
                rank_agreement=0.71, sources={}, method="test")


@unittest.skipUnless(RENDER_OK, RENDER_WHY)
class DraftCheckTab(unittest.TestCase):
    """Owner 2026-11-11 ("implement this with updating tables every Monday, and include this on the season deck
    replacing the Movers tab"; picks "Keep minutes, drop movers", "Draft Check"): the tab draws the newest draft-check
    record (picks, disagreements, league, categories, all players), then the minutes board, collapsed."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        self.fx["form"] = os.path.join(self.d, "form.json")
        with open(self.fx["form"], "w") as f:
            json.dump(form_record(), f)

    def page(self, record):
        if record is not None:
            self.fx["draft_check"] = os.path.join(self.d, "draft_check.json")
            with open(self.fx["draft_check"], "w") as f:
                json.dump(record, f)
        html, data, rec = SD.build(self.fx, date="2026-10-21")
        p = os.path.join(self.d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p, data, rec

    def test_the_tab_bar_reads_draft_check_where_movers_stood(self):
        p, data, rec = self.page(draft_check_record())
        res = DRC.check(p)
        self.assertEqual(res["status"], "PASS", res["reasons"])
        self.assertEqual(DRC.TABS, ["Today", "Trade Analyzer", "Free Agents", "Board", "Draft Check", "Week", "League"])
        self.assertEqual(data["draft_check"]["date"], "2026-10-19")
        self.assertTrue(rec["inputs"]["draft_check"]["present"])

    def test_the_five_tables_draw_from_the_record(self):
        p, data, rec = self.page(draft_check_record())
        v = visible_dom(p, "Draft Check", "pane-draft")
        self.assertEqual(v["errors"], [])
        t = v["text"]
        for s in ["Record of 2026-10-19", "updates every Monday", "#10", "Alpha Man", "+2.5", "+4.3", "9 / 10",   # picks: pre, act, games
                  "WHERE YOU AND THE DRAFT CARD DISAGREED", "Free Agent (8 g)", "card (your pick: 2 games)",
                  "RIVAL ONE", "6-3-0", "21.5%", "▼ 1", "▲ 1", "Rank agreement between the draft-day order and the standings: 0.50",
                  "YOUR CATEGORIES: PLANNED VS WON", "2 pool players with 5+ games", "rank agreement 0.71"]:
            self.assertIn(s, t, s)
        self.assertNotIn("Season-line movers", t)
        self.assertNotIn("No draft check on record yet", t)

    def test_the_minutes_board_follows_collapsed(self):
        p, data, rec = self.page(draft_check_record())
        v = visible_dom(p, "Draft Check", "pane-draft")
        self.assertIn("MINUTES & ROLE", v["text"])
        closed = [t for o, t in v["details"] if not o and "not a projection" in t]
        self.assertTrue(closed, "the minutes board is not inside a closed details")
        self.assertLess(v["text"].index("ALL PLAYERS"), v["text"].index("MINUTES & ROLE"))

    def test_no_record_says_so_and_the_page_still_draws(self):
        p, data, rec = self.page(None)
        self.assertIsNone(data["draft_check"])
        self.assertEqual(DRC.check(p)["status"], "PASS")
        v = visible_dom(p, "Draft Check", "pane-draft")
        self.assertIn("No draft check on record yet", v["text"])

    def test_default_paths_take_the_newest_record_on_or_before_the_day(self):
        import draft_check as DC
        old = DC.OUT_DIR
        try:
            DC.OUT_DIR = self.d
            for day in ("2026-11-02", "2026-11-09", "2026-11-16"):
                open(os.path.join(self.d, f"draft_check_{day}.json"), "w").write("{}")
            got = lambda day: os.path.basename(SD._draft_check_path(day))
            self.assertEqual(got("2026-11-11"), "draft_check_2026-11-09.json")
            self.assertEqual(got("2026-11-16"), "draft_check_2026-11-16.json")
            self.assertEqual(got("2026-10-30"), "draft_check_2026-10-30.json")   # none yet: the day's own (absent) path
        finally:
            DC.OUT_DIR = old


@unittest.skipUnless(RENDER_OK, RENDER_WHY)
class IlReturnOneWorld(unittest.TestCase):
    """Owner 2026-11-11 (card: "Cancel the two late worlds"): from then on the brief carries never and on time only, and
    the Today pane states one figure; a brief from before still carries three worlds and reads as a range."""
    def page(self, scenarios):
        d = tempfile.mkdtemp(); fx = fixtures(d)
        b = json.load(open(fx["brief"]))
        b["il_return"] = dict(espn_date="2026-10-21", n_il=3, room_rule="r", error=0.7, seasons=10000, label="l",
                              room_band=dict(constant="il_return.ROOM_RULE_ON", shift=11.5, label="rule off", tier="FRAGILE"),
                              scenarios={k: dict(title=t, playoffs=99.0) for k, t in scenarios})
        json.dump(b, open(fx["brief"], "w"))
        html, data, rec = SD.build(fx, date="2026-10-21")
        p = os.path.join(d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        v = visible_dom(p, "Today", "pane-today")
        self.assertEqual(v["errors"], [])
        return v["text"]

    def test_two_worlds_read_as_one_figure(self):
        t = self.page([("never", 16.1), ("on_time", 25.9)])
        self.assertIn("if they return on ESPN's dates", t); self.assertIn("25.9%", t); self.assertIn("16.1%", t)
        self.assertNotIn("+2 wk", t); self.assertIn("A scenario, not a forecast", t)

    def test_an_older_brief_with_three_worlds_still_reads_as_a_range(self):
        t = self.page([("never", 15.0), ("on_time", 25.0), ("late_2", 22.0), ("late_4", 20.0)])
        self.assertIn("if they return (20.0 to 25.0 across on time / +2 wk / +4 wk)", t)
        self.assertIn("Scenario range, not a forecast", t)


def season_board_dom(html_path, clicks):
    """Open the Board tab, click the named selectors in order, and read the table's header and rows."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.click("nav.tabs button:has-text('Board')")
            for sel in clicks:
                pg.click(sel)
            return dict(errors=errs,
                        head=pg.evaluate("() => [...document.querySelectorAll('#pane-board table tr:first-child th')].map(x=>x.textContent.replace(/[ ↑↓]/g,''))"),
                        rows=pg.evaluate("() => [...document.querySelectorAll('#pane-board table tr')].slice(1).map(r=>[...r.cells].map(c=>c.textContent))"),
                        off=pg.evaluate("() => [...document.querySelectorAll('#bd-punt button[aria-pressed=false]')].map(x=>x.dataset.cat)"),
                        text=pg.evaluate("() => document.querySelector('#pane-board').textContent"),
                        notes=pg.evaluate("() => [...document.querySelectorAll('#pane-board .more')].map(m=>m.title).join(' | ')"))
        finally:
            b.close()


class CompareSearch(unittest.TestCase):
    """Owner 2026-12-16 (screenshot of the Board's Compare card: "update this function on the Season tool to be
    searchable"): each pick is a search box on a shared suggestion list (name, team and rank; accents optional). A box
    picks a player only on an exact board name, any case; typing keeps focus; Reset clears both. Display only."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        b = json.load(open(self.fx["board"]))
        b["board"].append(dict(b["board"][1], rank=4, name="Nikola Jokić", team="DEN"))
        b["n_rows"] = len(b["board"])
        json.dump(b, open(self.fx["board"], "w"))
        html, _, _ = SD.build(self.fx, date="2026-10-21")
        self.p = os.path.join(self.d, "deck.html")
        with open(self.p, "w", encoding="utf-8") as f:
            f.write(html)

    def run_page(self, steps):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b, exe, tried = DRC._launch(pw)
            try:
                pg = b.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.route(re.compile(r"^https?://"), lambda r: r.abort())
                pg.goto("file://" + os.path.abspath(self.p), wait_until="load")
                pg.click("nav.tabs button:has-text('Board')")
                out = steps(pg)
                out["errors"] = errs
                return out
            finally:
                b.close()

    @staticmethod
    def card(pg):
        return pg.evaluate("() => document.querySelector('#cmp-a').closest('.card').innerText")

    def test_the_picks_are_search_boxes_on_one_list_of_every_board_player(self):
        d = self.run_page(lambda pg: dict(
            types=pg.evaluate("() => ['#cmp-a','#cmp-b'].map(s=>{const e=document.querySelector(s); return [e.tagName, e.type, e.getAttribute('list')]})"),
            opts=pg.evaluate("() => [...document.querySelectorAll('#cmp-list option')].map(o=>[o.value,o.label])"),
            selects=pg.evaluate("() => document.querySelectorAll('#pane-board select#cmp-a, #pane-board select#cmp-b').length"),
            text=self.card(pg)))
        self.assertEqual(d["errors"], [])
        self.assertEqual(d["types"], [["INPUT", "search", "cmp-list"]] * 2)
        self.assertEqual(d["selects"], 0)
        self.assertEqual([o[0] for o in d["opts"]], ["Alpha Man", "Free Agent", "Bench Guy", "Nikola Jokić"])
        self.assertEqual(d["opts"][0][1], "1. DEN")
        self.assertEqual(d["opts"][3][1], "4. DEN · nikola jokic")          # the plain spelling is searchable too
        self.assertIn("Pick two players.", d["text"])

    def test_typing_two_names_draws_the_chart_and_keeps_focus(self):
        def steps(pg):
            pg.click("#cmp-a"); pg.keyboard.type("alpha man")              # any case
            focus = pg.evaluate("() => document.activeElement.id")
            pg.click("#cmp-b"); pg.keyboard.type("nikola jokic")            # accents optional
            return dict(focus=focus, text=self.card(pg),
                        vals=pg.evaluate("() => [document.querySelector('#cmp-a').value, document.querySelector('#cmp-b').value]"))
        d = self.run_page(steps)
        self.assertEqual(d["errors"], [])
        self.assertEqual(d["focus"], "cmp-a")
        self.assertIn("Alpha Man (z", d["text"]); self.assertIn("vs Nikola Jokić (z", d["text"])
        self.assertNotIn("Pick two players.", d["text"])
        self.assertEqual(d["vals"], ["alpha man", "nikola jokic"])           # what was typed stays as typed

    def test_a_partial_name_picks_nobody_and_reset_clears_both(self):
        def steps(pg):
            pg.fill("#cmp-a", "Alpha Man"); pg.fill("#cmp-b", "Free")
            partial = self.card(pg)
            pg.fill("#cmp-b", "Free Agent")
            both = self.card(pg)
            pg.click("#bd-reset")
            return dict(partial=partial, both=both, after=self.card(pg),
                        vals=pg.evaluate("() => [document.querySelector('#cmp-a').value, document.querySelector('#cmp-b').value]"))
        d = self.run_page(steps)
        self.assertEqual(d["errors"], [])
        self.assertIn("Pick two players.", d["partial"])
        self.assertIn("Alpha Man (z", d["both"]); self.assertIn("vs Free Agent (z", d["both"])
        self.assertIn("Pick two players.", d["after"]); self.assertEqual(d["vals"], ["", ""])


class PuntView(unittest.TestCase):
    """Owner 2026-11-12 (card: "Punt-aware build view"): category chips on the Board; a category switched off leaves
    every player's sum, the table adds a fit column and sorts by it. Display only: # and z adj never change."""
    CATS = ["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"]

    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fx = fixtures(self.d)
        b = json.load(open(self.fx["board"]))
        z = lambda **kw: {c: kw.get(c.replace("%", "p").replace("3PM", "tpm"), 0.0) for c in self.CATS}
        # Alpha Man: 3.0 of his 4.0 is assists. Free Agent: 3.0 spread over rebounds and blocks. gp 82 -> availability 1.0.
        b["board"] = [dict(rank=1, name="Alpha Man", team="DEN", pos="PG", gp=82.0, z_adj=4.0, z_total=4.0, z=z(AST=3.0, PTS=1.0)),
                      dict(rank=2, name="Free Agent", team="GSW", pos="C", gp=82.0, z_adj=3.0, z_total=3.0, z=z(REB=1.5, BLK=1.5)),
                      dict(rank=3, name="Bench Guy", team="DAL", pos="SF", gp=41.0, z_adj=1.5, z_total=2.0, z=z(PTS=2.0))]
        b["n_rows"] = 3
        json.dump(b, open(self.fx["board"], "w"))
        html, self.data, _ = SD.build(self.fx, date="2026-10-21")
        self.p = os.path.join(self.d, "deck.html")
        with open(self.p, "w", encoding="utf-8") as f:
            f.write(html)

    def test_with_every_category_on_the_table_is_as_before(self):
        d = season_board_dom(self.p, [])
        self.assertEqual(d["errors"], []); self.assertNotIn("fit", d["head"]); self.assertEqual(d["off"], [])
        self.assertEqual([r[1].split(" · ")[0] for r in d["rows"]], ["Alpha Man", "Free Agent", "Bench Guy"])

    def test_assists_off_reorders_by_fit_and_leaves_rank_and_z_adj_alone(self):
        d = season_board_dom(self.p, ["#bd-punt button[data-cat='AST']"])
        self.assertEqual(d["errors"], []); self.assertEqual(d["off"], ["AST"]); self.assertIn("fit", d["head"])
        i = d["head"].index("fit"); by = {r[1].split(" · ")[0]: r for r in d["rows"]}
        self.assertEqual([r[1].split(" · ")[0] for r in d["rows"]], ["Free Agent", "Bench Guy", "Alpha Man"])
        self.assertEqual(float(by["Free Agent"][i]), 3.0)                 # nothing of his is assists
        self.assertEqual(float(by["Alpha Man"][i]), 1.0)              # 4.0 - 3.0 assists
        r = self.data["punt"]["stream_r"]                          # Bench Guy: 2.0 x (0.5 + 0.5 x r)
        self.assertAlmostEqual(float(by["Bench Guy"][i]), round(2.0 * (0.5 + 0.5 * r), 2), places=2)
        self.assertEqual(by["Alpha Man"][0], "1"); self.assertEqual(float(by["Alpha Man"][d["head"].index("zadj")]), 4.0)

    def test_all_nine_puts_it_back(self):
        d = season_board_dom(self.p, ["#bd-punt button[data-cat='AST']", "#bd-allcats"])
        self.assertEqual(d["off"], []); self.assertNotIn("fit", d["head"])
        self.assertEqual([r[1].split(" · ")[0] for r in d["rows"]], ["Alpha Man", "Free Agent", "Bench Guy"])


def board_lens_dom(html_path, clicks):
    """Open the Board, click each selector in order (a header is "th:<label>"), then read rows, chips, the note and the
    cats column."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.click("nav.tabs button:has-text('Board')")
            for sel in clicks:
                if sel.startswith("pos:"):
                    pg.select_option("#bd-pos", sel[4:])
                elif sel.startswith("th:"):
                    lab = sel[3:]
                    pg.evaluate("(l) => [...document.querySelectorAll('#pane-board table tr:first-child th')].find(x=>x.textContent.replace(/[ ↑↓•▼]/g,'')===l).click()", lab)
                else:
                    pg.click(sel)
            head = pg.evaluate("() => [...document.querySelectorAll('#pane-board table tr:first-child th')].map(x=>x.textContent.replace(/[ ↑↓•▼]/g,''))")
            rows = pg.evaluate("() => [...document.querySelectorAll('#pane-board table tr')].slice(1).map(r=>[...r.cells].map(c=>c.textContent))")
            return dict(errors=errs, head=head, names=[r[1].split(" · ")[0] for r in rows], rows=rows,
                        chips=pg.evaluate("() => [...document.querySelectorAll('#bd-cats .catchip')].map(x=>x.dataset.cat+(x.classList.contains('drilled')?'*':''))"),
                        note=pg.evaluate("() => { const n=document.querySelector('#bd-cats .small'); return n? n.textContent : '' }"),
                        pos_tag=pg.evaluate("() => { const e=document.querySelector('#bd-pos'); return e? e.tagName : '' }"),
                        pos_buttons=pg.evaluate("() => [...document.querySelectorAll('#bd-pos option')].map(x=>x.textContent)"),
                        pos_on=pg.evaluate("() => [...document.querySelectorAll('#bd-pos option')].filter(x=>x.selected).map(x=>x.textContent)"),
                        pos_note=pg.evaluate("() => { const n=document.querySelector('#bd-pos-n'); return n? n.textContent : '' }"))
        finally:
            b.close()


class BoardCategoryLens(unittest.TestCase):
    """Owner 2026-11-13 ("add the multi-category filter ability like on the Draft Deck tool"): clicking a category
    header stacks it into a lens of up to 3; the board ranks by the selected categories' combined z, a re-click drills
    into one, × removes, Reset clears, any other header clears. Display only."""
    CATS = PuntView.CATS

    def setUp(self):
        self.d = tempfile.mkdtemp(); fx = fixtures(self.d)
        z = lambda **kw: {c: kw.get(c, 0.0) for c in self.CATS}
        b = json.load(open(fx["board"]))
        b["board"] = [dict(rank=1, name="Alpha Man", team="DEN", pos="PG", gp=82.0, z_adj=4.0, z_total=4.0, z=z(AST=3.0, PTS=1.0)),
                      dict(rank=2, name="Free Agent", team="GSW", pos="C", gp=82.0, z_adj=3.0, z_total=3.0, z=z(REB=2.0, BLK=1.0)),
                      dict(rank=3, name="Bench Guy", team="DAL", pos="SF", gp=82.0, z_adj=2.5, z_total=2.5, z=z(PTS=2.0, REB=0.5)),
                      dict(rank=4, name="Steal Man", team="BOS", pos="SG", gp=82.0, z_adj=2.0, z_total=2.0, z=z(STL=2.0))]
        b["n_rows"] = 4
        json.dump(b, open(fx["board"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21")
        self.p = os.path.join(self.d, "deck.html")
        with open(self.p, "w", encoding="utf-8") as f:
            f.write(html)

    def test_two_categories_rank_by_their_combined_z_and_show_it(self):
        d = board_lens_dom(self.p, ["th:PTS", "th:REB"])
        self.assertEqual(d["errors"], []); self.assertEqual(d["chips"], ["PTS", "REB"])
        self.assertEqual(d["names"], ["Bench Guy", "Free Agent", "Alpha Man", "Steal Man"])    # 2.5, 2.0, 1.0, 0.0
        i = d["head"].index("cats"); self.assertEqual([r[i] for r in d["rows"]], ["2.50", "2.00", "1.00", "0.00"])
        self.assertIn("combined", d["note"])

    def test_a_reclick_drills_into_one_category_and_a_fourth_is_blocked(self):
        d = board_lens_dom(self.p, ["th:PTS", "th:REB", "th:REB"])
        self.assertEqual(d["chips"], ["PTS", "REB*"]); self.assertEqual(d["names"][:2], ["Free Agent", "Bench Guy"])   # REB alone
        d = board_lens_dom(self.p, ["th:PTS", "th:REB", "th:AST", "th:STL"])
        self.assertEqual(d["errors"], []); self.assertEqual(d["chips"], ["PTS", "REB", "AST"]); self.assertIn("3-category limit", d["note"])

    def test_the_x_reset_and_another_header_clear_the_lens(self):
        d = board_lens_dom(self.p, ["th:PTS", "th:REB", "#bd-cats .catchip[data-cat='PTS']"])
        self.assertEqual(d["chips"], ["REB"]); self.assertEqual(d["names"][0], "Free Agent")
        d = board_lens_dom(self.p, ["th:PTS", "#bd-reset"])
        self.assertEqual((d["chips"], d["names"][0]), ([], "Alpha Man")); self.assertNotIn("cats", d["head"])
        d = board_lens_dom(self.p, ["th:PTS", "th:zadj"])
        self.assertEqual(d["chips"], []); self.assertEqual(d["names"][0], "Alpha Man")      # z adj, highest first


class FullHealthBuild(unittest.TestCase):
    """Owner 2026-11-12 (council verdict): "My build" reads the league with IL players counting 0 (D-IS-8), so a category
    can look weak only because someone is hurt. "Full health" switches off the categories that are weak with every
    team's IL players counted as active, before any cuts. Display only; shown only when some roster has an IL player."""
    CATS = PuntView.CATS

    def build(self, il_slot):
        d = tempfile.mkdtemp(); fx = fixtures(d)
        z = lambda **kw: {c: kw.get(c, 0.0) for c in self.CATS}
        b = json.load(open(fx["board"]))
        b["board"] = [dict(rank=1, name="Alpha Man", team="DEN", pos="PG", gp=82.0, z_adj=4.0, z_total=4.0, z=z(AST=3.0, PTS=1.0)),
                      dict(rank=2, name="Star Hurt", team="LAC", pos="SF", gp=82.0, z_adj=5.0, z_total=5.0, z=z(STL=5.0)),
                      dict(rank=3, name="Rival One", team="BOS", pos="PG", gp=82.0, z_adj=6.0, z_total=6.0, z=z(STL=2.0, AST=4.0)),
                      dict(rank=4, name="Rival Hurt", team="PHI", pos="C", gp=82.0, z_adj=6.0, z_total=6.0, z=z(PTS=6.0))]
        b["n_rows"] = 4
        json.dump(b, open(fx["board"], "w"))
        lg = json.load(open(fx["league_state"]))
        pl = lambda n, slot: dict(player=n, slot=slot, status=None, positions=["PG"])
        lg["teams"][0]["players"] = [pl("Alpha Man", "PG"), pl("Star Hurt", il_slot)]
        lg["teams"][1]["players"] = [pl("Rival One", "PG"), pl("Rival Hurt", il_slot)]
        json.dump(lg, open(fx["league_state"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21")
        p = os.path.join(d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return p

    def test_my_build_reads_today_and_full_health_counts_every_teams_il_players(self):
        p = self.build("IL")
        d = season_board_dom(p, ["#bd-mybuild"])                # IL counts 0: steals 0 v 2, assists 3 v 4
        self.assertEqual(d["errors"], []); self.assertEqual(d["off"], ["AST", "STL"])
        d = season_board_dom(p, ["#bd-fullhealth"])             # steals 5 v 2; the rival's hurt scorer now tops points 6 v 1
        self.assertEqual(d["errors"], []); self.assertEqual(d["off"], ["PTS", "AST"])
        self.assertIn("Full health", d["text"]); self.assertIn("every team's IL players counted as active", d["notes"])
        from playwright.sync_api import sync_playwright         # the same button on the analyzer tab sets the same shared switches
        with sync_playwright() as pw:
            br, exe, tried = DRC._launch(pw)
            try:
                pg = br.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e))); pg.route(re.compile(r"^https?://"), lambda r: r.abort())
                pg.goto("file://" + os.path.abspath(p), wait_until="load")
                pg.click("nav.tabs button:has-text('Trade Analyzer')"); pg.click("#tr-fullhealth")
                off = lambda pfx: pg.evaluate("(p) => [...document.querySelectorAll('#'+p+'-punt button[aria-pressed=false]')].map(x=>x.dataset.cat)", pfx)
                self.assertEqual((off("tr"), off("bd"), errs), (["PTS", "AST"], ["PTS", "AST"], []))
            finally:
                br.close()

    def test_with_nobody_on_il_the_button_is_not_drawn(self):
        p = self.build("BN")
        d = season_board_dom(p, [])
        self.assertEqual(d["errors"], []); self.assertNotIn("Full health", d["notes"])
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b, exe, tried = DRC._launch(pw)
            try:
                pg = b.new_page(); pg.route(re.compile(r"^https?://"), lambda r: r.abort())
                pg.goto("file://" + os.path.abspath(p), wait_until="load")
                self.assertEqual(pg.evaluate("() => document.querySelectorAll('#bd-fullhealth, #tr-fullhealth, #fa-fullhealth').length"), 0)
                self.assertEqual(pg.evaluate("() => document.querySelectorAll('#bd-mybuild').length"), 1)
            finally:
                b.close()


def trending_dom(html_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.click("nav.tabs button:has-text('Free Agents')")
            return dict(errors=errs,
                        text=pg.evaluate("() => { const c=document.querySelector('#pane-fa #fa-trending'); return c? c.textContent : null }"),
                        note=pg.evaluate("() => { const m=document.querySelector('#fa-trending .more'); return m? m.title : null }"),
                        rows=pg.evaluate("() => [...document.querySelectorAll('#fa-trending table tr')].slice(1).map(r=>[...r.cells].map(c=>c.textContent))"))
        finally:
            b.close()


class TrendingUp(unittest.TestCase):
    """Owner 2026-11-12 (card: "Trending-up screen"): the Free Agents tab lists free agents whose last 3 games run above
    the games before them in minutes, from the form record, with usage beside it. Rostered players never appear.
    Display only."""
    def build(self, edit):
        d = tempfile.mkdtemp(); fx = fixtures(d); fr = form_record(); fr["method"]["usg_trend_min"] = 4.0
        edit({r["name"]: r for r in fr["rows"]}, fr)
        fx["form"] = os.path.join(d, "form.json")
        with open(fx["form"], "w") as f:
            json.dump(fr, f)
        html, _, _ = SD.build(fx, date="2026-10-21")
        p = os.path.join(d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return trending_dom(p)

    def test_a_free_agent_up_in_minutes_is_listed_and_usage_alone_does_not_list_one(self):
        """Owner 2026-11-12 (council verdict on the backtest): a usage rise without a minutes rise no longer lists a
        player; usage stays as two columns, with its own mark."""
        def edit(by, fr):
            by["Free Agent"].update(games=6, trend="up", last3_mpg=28.0, prior_mpg=19.0, usg_trend="up", last3_usg=22.0, prior_usg=17.0)
            by["Hurt FA"].update(games=5, trend="flat", last3_mpg=20.0, prior_mpg=19.0, usg_trend="up", last3_usg=24.5, prior_usg=18.0, status="Q")
            by["Bench Guy"].update(games=6, trend="up", last3_mpg=30.0, prior_mpg=12.0, usg_trend="up", last3_usg=30.0, prior_usg=10.0)   # rostered
            fr["rows"].append(dict(by["Free Agent"], name="Fading FA", trend="down", last3_mpg=12.0, prior_mpg=24.0, usg_trend="up", last3_usg=25.0, prior_usg=17.0))
        d = self.build(edit)
        self.assertEqual(d["errors"], [])
        self.assertEqual([r[0] for r in d["rows"]], ["Free Agent · GSW"])
        self.assertEqual(d["rows"][0][2:6], ["▲ 28.0", "19.0", "▲ 22.0%", "17.0%"])
        for name in ("Hurt FA", "Bench Guy", "Fading FA"):
            self.assertNotIn(name, d["text"])
        self.assertIn("minutes are up 6", d["note"]); self.assertNotIn("or his usage is up", d["note"])
        self.assertIn("A usage rise alone does not list a player", d["note"]); self.assertIn("up 4 points or more", d["note"])

    def test_nobody_trending_says_so_and_an_older_record_without_usage_still_draws(self):
        d = self.build(lambda by, fr: None)                              # the fixture's rows carry no trend
        self.assertEqual(d["errors"], []); self.assertIn("No free agent is trending up", d["text"])
        def old(by, fr):
            fr["method"].pop("usg_trend_min"); by["Free Agent"].update(games=6, trend="up", last3_mpg=28.0, prior_mpg=19.0)
        d = self.build(old)
        self.assertEqual(d["errors"], []); self.assertEqual(d["rows"][0][0], "Free Agent · GSW"); self.assertEqual(d["rows"][0][4], "—")


def punt_verdict_dom(html_path, chip_clicks):
    """Click chips on the Trade Analyzer, then score "drop Alpha Man, add Free Agent" on the Free Agents tab (the same
    verdict block the Trade Analyzer draws) and read the verdict line and each pane's switched-off chips."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.click("nav.tabs button:has-text('Trade Analyzer')")
            for sel in chip_clicks:
                pg.click(sel)
            off = lambda pfx: pg.evaluate("(p) => [...document.querySelectorAll('#'+p+'-punt button[aria-pressed=false]')].map(x=>x.dataset.cat)", pfx)
            tr_off = off("tr")
            pg.click("nav.tabs button:has-text('Free Agents')")
            pg.click("#pane-fa .plist label:has-text('Alpha Man') input"); pg.click("#pane-fa .plist label:has-text('Free Agent') input")
            return dict(errors=errs, tr_off=tr_off, bd_off=off("bd"),
                        verdict=pg.evaluate("() => { const v=document.querySelector('#pane-fa .verdict'); return v? v.parentElement.textContent : null }"),
                        dimmed=pg.evaluate("() => [...document.querySelectorAll('#pane-fa tr.puntoff td:first-child')].map(x=>x.textContent)"),
                        tr_chips=pg.evaluate("() => document.querySelectorAll('#tr-punt button[data-cat]').length"))
        finally:
            b.close()


class PuntVerdict(PuntView):
    """Owner 2026-11-12 ("have punt chips drive the trade analyzer as well"): the same switches on the Trade Analyzer,
    one shared set; with a category off the verdict counts the categories still on and names what was left out, with
    the all-nine figure beside it. Out: Alpha Man (assists 3.0, points 1.0). In: Free Agent (rebounds 1.5, blocks 1.5)."""
    def test_all_nine_reads_as_before(self):
        d = punt_verdict_dom(self.p, [])
        self.assertEqual(d["errors"], []); self.assertEqual(d["tr_chips"], 9); self.assertEqual(d["tr_off"], []); self.assertEqual(d["dimmed"], [])
        self.assertIn("net Δz", d["verdict"]); self.assertNotIn("fit net", d["verdict"]); self.assertNotIn("all nine", d["verdict"])
        self.assertRegex(d["verdict"], r"net Δz [−-]1\.00")                                   # 3.0 in, 4.0 out
        self.assertIn("UNFAVORABLE", d["verdict"])

    def test_assists_off_on_the_trade_tab_flips_the_verdict_everywhere(self):
        d = punt_verdict_dom(self.p, ["#tr-punt button[data-cat='AST']"])
        self.assertEqual(d["errors"], []); self.assertEqual(d["tr_off"], ["AST"]); self.assertEqual(d["bd_off"], ["AST"])   # one shared set
        self.assertEqual(d["dimmed"], ["AST"])
        self.assertRegex(d["verdict"], r"fit net Δz \+2\.00 without AST \(all nine: [−-]1\.00\)")      # 3.0 in, 1.0 out
        self.assertIn("FAVORABLE", d["verdict"]); self.assertNotIn("UNFAVORABLE", d["verdict"])


def role_dom(html_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, exe, tried = DRC._launch(p)
        try:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(html_path), wait_until="load")
            pg.click("nav.tabs button:has-text('Free Agents')")
            card = lambda i: dict(  # noqa: E731
                text=pg.evaluate("(i) => { const c=document.querySelector('#pane-fa #'+i); return c? c.textContent : null }", i),
                note=pg.evaluate("(i) => { const m=document.querySelector('#'+i+' .more'); return m? m.title : null }", i),
                rows=pg.evaluate("(i) => [...document.querySelectorAll('#'+i+' table tr')].slice(1).map(r=>[...r.cells].map(c=>c.textContent))", i))
            return dict(errors=errs, starts=card("fa-starts"), hold=card("fa-hold"))
        finally:
            b.close()


class RoleWatchCards(unittest.TestCase):
    """Owner 2026-11-17 (card: "Add to the Waivers tab"; the Free Agents tab carries it): the brief's starts watch and
    hold check (role_watch.py) on the page, drawn from the brief's record and nothing else."""
    LINE = dict(pts=15.3, reb=5.0, ast=1.0, stl=2.3, blk=1.0, tpm=1.0, tov=1.0)

    def build(self, rw):
        d = tempfile.mkdtemp(); fx = fixtures(d)
        with open(fx["brief"]) as f:
            brief = json.load(f)
        if rw is not None:
            brief["role_watch"] = rw
        with open(fx["brief"], "w") as f:
            json.dump(brief, f)
        html, _, _ = SD.build(fx, date="2026-10-21")
        p = os.path.join(d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return role_dom(p)

    def rec(self, starts, hold, shown=8):
        return dict(box_scores=["2026-10-20", "2026-11-16"], rule=dict(start_run=2, stale_days=7, dropped_days=3, hold_days=7, shown=shown),
                    starts_watch=starts, hold_check=hold)

    def row(self, name, new=False, dropped=None, pooled=True, status=None, run=3):
        return dict(player=name, team="IND", starts_in_a_row=run, new=new, last_game="2026-11-15", season_games=9, pooled=pooled,
                    status=status, dropped=dropped, games=3, minutes=[34, 30, 29], starts=3, line=self.LINE)

    def test_the_starts_watch_lists_the_news_first_and_fills_to_the_cap(self):
        d = self.build(self.rec([self.row("Fresh Drop", dropped=dict(day="2026-11-17", team="Rival")),
                                 self.row("New Run", new=True, pooled=False, run=2, status=dict(status="Day-To-Day", return_date="2026-11-18")),
                                 self.row("Standing One"), self.row("Standing Two")], [], shown=3))
        self.assertEqual(d["errors"], [])
        s = d["starts"]
        self.assertEqual([r[0] for r in s["rows"]], ["Fresh Drop · IND", "New Run · IND", "Standing One · IND"])
        self.assertEqual(s["rows"][0][1:3], ["3", "last 3: 34/30/29 min, 3 starts · 15.3 pts, 5 reb, 1 ast, 2.3 stl, 1 blk, 1 3s, 1 to"])
        self.assertEqual(s["rows"][0][3], "dropped Nov 17 by Rival")
        self.assertEqual(s["rows"][1][3], "new run · no line in the pool · ESPN: Day-To-Day")
        self.assertIn("4 on the list, 3 shown", s["text"]); self.assertIn("box scores through 2026-11-16", s["text"])
        self.assertIn("not a pick", s["note"]); self.assertNotIn("Standing Two", s["text"])

    def test_the_hold_check_reads_unjudged_hold_and_no_run(self):
        base = dict(starts_in_a_row=0, hold=False, season_games=5, games=3, minutes=[24, 34, 32], starts=2, line=self.LINE,
                    added=None, games_since_add=None, unjudged=False)
        d = self.build(self.rec([], [dict(base, player="New Guy", why=["added 2026-11-16"], added="2026-11-16", games_since_add=0, unjudged=True),
                                     dict(base, player="Starter", why=["named as a drop today"], starts_in_a_row=14, hold=True),
                                     dict(base, player="Rental", why=["added 2026-11-12", "named as a drop today"], added="2026-11-12", games_since_add=1)]))
        self.assertEqual(d["errors"], [])
        rows = d["hold"]["rows"]
        self.assertEqual([(r[0], r[1], r[3]) for r in rows],
                         [("New Guy", "added Nov 16 · 0 games since", "not played since the add"),
                          ("Starter", "named as a drop today", "Hold?"),
                          ("Rental", "added Nov 12 · named as a drop today · 1 game since", "no start run")])
        self.assertIn("A question, not an instruction", d["hold"]["note"])
        self.assertIn("No free player has started his last 2 games.", d["starts"]["text"])

    def test_empty_lists_an_error_and_an_older_brief_each_read_plainly(self):
        d = self.build(self.rec([], []))
        self.assertEqual(d["errors"], []); self.assertIn("None of your active players was added in the last 7 days", d["hold"]["text"])
        d = self.build({"error": "KeyError: 'date'"})
        self.assertEqual(d["errors"], [])
        self.assertIn("Not available today (KeyError: 'date').", d["starts"]["text"]); self.assertIn("Not available today", d["hold"]["text"])
        d = self.build(None)                                             # a brief written before role_watch existed
        self.assertEqual(d["errors"], []); self.assertIsNone(d["starts"]["text"]); self.assertIsNone(d["hold"]["text"])


class BandStale(unittest.TestCase):
    """Owner 2026-11-17 ("Flag it and re-sweep"): a band measured on another engine says STALE on the Today tab, and a
    sweep with no FRAGILE constant says so instead of printing an empty band."""
    def page(self, sweep, stale):
        from unittest import mock
        d = tempfile.mkdtemp(); fx = fixtures(d)
        with open(fx["sweep"], "w") as f:
            json.dump(sweep, f)
        with mock.patch.object(SD.SR, "stale", return_value=stale):
            html, data, rec = SD.build(fx, date="2026-10-21")
        p = os.path.join(d, "deck.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        return data, visible_dom(p, "Today", "pane-today")

    def test_a_stale_band_is_marked_on_the_page(self):
        sw = dict(engine_commit="c933f07", fragile=["arena.weekly_availability"], constants={"arena.weekly_availability": dict(
            tier="FRAGILE", variants=[dict(label="risk at the old 0.75", shift_mean=-3.2), dict(label="harsher", shift_mean=2.8)])})
        data, v = self.page(sw, dict(status="STALE", why="measured on engine 95ebade, the live engine is ecb60cb"))
        self.assertEqual(v["errors"], [])
        self.assertEqual(data["band_stale"]["status"], "STALE")
        self.assertIn("Model bands: STALE, weekly_availability -3.2/+2.8 title pts", v["text"])
        self.assertTrue(any("STALE: measured on engine 95ebade, the live engine is ecb60cb, so these shifts are not today's" in t
                            for t in v["titles"]))

    def test_no_fragile_constant_shows_the_largest_sensitive_band_and_a_current_band_carries_no_mark(self):
        # owner 2026-11-17 ("Show the largest band anyway")
        sw = dict(engine_commit="3551a15", fragile=[], constants={
            "arena.weekly_availability": dict(tier="SENSITIVE", max_abs_shift=1.93, variants=[
                dict(label="risk at the old 0.75", shift_mean=-1.93), dict(label="risk at the unfloored fit (0.56)", shift_mean=1.9)]),
            "arena.TEAM_WEEK_SHOCK": dict(tier="SENSITIVE", max_abs_shift=1.52, variants=[dict(label="no shock", shift_mean=1.52)])})
        data, v = self.page(sw, dict(status="CURRENT", why=""))
        self.assertEqual(v["errors"], [])
        self.assertIn("Model bands: weekly_availability (SENSITIVE, the largest) -1.9/+1.9 title pts", v["text"])
        self.assertTrue(any("weekly_availability is SENSITIVE: -1.9 (risk at the old 0.75) / +1.9" in t for t in v["titles"]))
        self.assertNotIn("TEAM_WEEK_SHOCK", v["text"])
        self.assertNotIn("STALE", v["text"]); self.assertFalse(any("STALE" in t for t in v["titles"]))

    def test_an_all_robust_sweep_says_no_fragile_constant(self):
        sw = dict(engine_commit="3551a15", fragile=[], constants={"arena.BENCH_WEIGHT": dict(
            tier="ROBUST", max_abs_shift=0.0, variants=[dict(label="bench", shift_mean=0.0)])})
        data, v = self.page(sw, dict(status="CURRENT", why=""))
        self.assertEqual(v["errors"], []); self.assertIn("Model bands: no FRAGILE constant", v["text"])


class BoardPositionFilter(unittest.TestCase):
    """Owner 2026-11-20 ("give me the option to also filter by POSITION ... PG, SG, G, SF, PF, F, C", card "Build it,
    display-only"): one position at a time on the Board; G is PG or SG, F is SF or PF (the league's slots,
    hoops.POSITIONAL_SLOTS); eligibility is the pos column. Display only: # and z adj keep their overall values.
    Owner 2026-11-20, the same day ("can you make it a drop down select, like the Draft deck tool?"): one select with
    the Draft deck's list, which adds G/F (eligible at a guard and a forward spot) and F/C (a forward spot and center)."""
    CATS = PuntView.CATS

    def setUp(self):
        self.d = tempfile.mkdtemp(); fx = fixtures(self.d)
        z = lambda **kw: {c: kw.get(c, 0.0) for c in self.CATS}
        b = json.load(open(fx["board"]))
        b["board"] = [dict(rank=1, name="Alpha Man", team="DEN", pos="PG", gp=82.0, z_adj=4.0, z_total=4.0, z=z(AST=3.0, PTS=1.0)),
                      dict(rank=2, name="Free Agent", team="GSW", pos="C", gp=82.0, z_adj=3.0, z_total=3.0, z=z(REB=2.0, BLK=1.0)),
                      dict(rank=3, name="Bench Guy", team="DAL", pos="SF", gp=82.0, z_adj=2.5, z_total=2.5, z=z(PTS=2.0, REB=0.5)),
                      dict(rank=4, name="Steal Man", team="BOS", pos="SG", gp=82.0, z_adj=2.0, z_total=2.0, z=z(STL=2.0)),
                      dict(rank=5, name="Big Wing", team="NYK", pos="PF,C", gp=82.0, z_adj=1.5, z_total=1.5, z=z(REB=1.5, PTS=3.0)),
                      dict(rank=6, name="Combo Guard", team="LAL", pos="PG,SG", gp=82.0, z_adj=1.0, z_total=1.0, z=z(AST=1.0)),
                      dict(rank=7, name="Swing Man", team="TOR", pos="SG,SF", gp=82.0, z_adj=0.5, z_total=0.5, z=z(STL=0.5))]
        b["n_rows"] = 7
        json.dump(b, open(fx["board"], "w"))
        html, _, _ = SD.build(fx, date="2026-10-21")
        self.p = os.path.join(self.d, "deck.html")
        with open(self.p, "w", encoding="utf-8") as f:
            f.write(html)

    def pos(self, k):
        return "pos:" + k

    def test_it_is_one_select_with_the_draft_decks_list_and_all_is_on_by_default(self):
        d = board_lens_dom(self.p, [])
        self.assertEqual(d["errors"], []); self.assertEqual(d["pos_tag"], "SELECT")
        self.assertEqual(d["pos_buttons"], ["All", "PG", "SG", "G", "SF", "PF", "F", "G/F", "F/C", "C"])
        self.assertEqual(d["pos_on"], ["All"]); self.assertEqual(len(d["names"]), 7); self.assertEqual(d["pos_note"], "")

    def test_g_f_and_f_c_are_the_dual_eligible_players(self):
        gf = board_lens_dom(self.p, [self.pos("G+F")])
        self.assertEqual(gf["errors"], []); self.assertEqual(gf["names"], ["Swing Man"]); self.assertEqual(gf["pos_on"], ["G/F"])
        self.assertIn("a guard spot and a forward spot", gf["pos_note"])
        fc = board_lens_dom(self.p, [self.pos("F+C")])
        self.assertEqual(fc["names"], ["Big Wing"]); self.assertIn("a forward spot and center", fc["pos_note"])

    def test_a_single_position_keeps_only_players_eligible_there_and_their_overall_rank(self):
        d = board_lens_dom(self.p, [self.pos("PG")])
        self.assertEqual(d["errors"], []); self.assertEqual(d["pos_on"], ["PG"])
        self.assertEqual(d["names"], ["Alpha Man", "Combo Guard"])
        self.assertEqual([r[0] for r in d["rows"]], ["1", "6"])          # the # column is the overall rank, not 1 and 2
        self.assertIn("2 of 7", d["pos_note"])
        c = board_lens_dom(self.p, [self.pos("C")])
        self.assertEqual(c["names"], ["Free Agent", "Big Wing"])          # "PF,C" is eligible at C

    def test_g_is_pg_or_sg_and_f_is_sf_or_pf(self):
        g = board_lens_dom(self.p, [self.pos("G")])
        self.assertEqual(g["names"], ["Alpha Man", "Steal Man", "Combo Guard", "Swing Man"]); self.assertIn("PG or SG", g["pos_note"])
        f = board_lens_dom(self.p, [self.pos("F")])
        self.assertEqual(f["names"], ["Bench Guy", "Big Wing", "Swing Man"]); self.assertIn("SF or PF", f["pos_note"])

    def test_all_and_reset_each_clear_it(self):
        for clicks in ([self.pos("SG"), self.pos("")], [self.pos("SG"), "#bd-reset"]):
            d = board_lens_dom(self.p, clicks)
            self.assertEqual(d["errors"], []); self.assertEqual(d["pos_on"], ["All"], clicks); self.assertEqual(len(d["names"]), 7)

    def test_it_combines_with_the_free_agent_box_and_the_category_lens(self):
        d = board_lens_dom(self.p, [self.pos("C"), "th:PTS"])
        self.assertEqual(d["errors"], []); self.assertEqual(d["names"], ["Big Wing", "Free Agent"])   # PTS 3.0, then 0.0
        self.assertEqual(d["pos_on"], ["C"]); self.assertEqual(d["chips"], ["PTS"])
        fa = board_lens_dom(self.p, [self.pos("G"), "#bd-fa"])
        every = board_lens_dom(self.p, ["#bd-fa"])
        self.assertEqual(fa["names"], [n for n in every["names"] if n in ("Alpha Man", "Steal Man", "Combo Guard", "Swing Man")])
        self.assertLess(len(fa["names"]), 4)                               # Alpha Man is rostered in the fixture


class RunBlockLast(unittest.TestCase):
    """Owner 2026-11-23: the file must run every class whether it is run as a script or as a module."""
    def test_the_run_block_comes_after_every_class_and_function(self):
        src = open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
        run = [i for i, l in enumerate(src) if l.startswith('if __name__ == "__main__"')]
        defs = [i for i, l in enumerate(src) if l.startswith(("class ", "def "))]
        self.assertEqual(len(run), 1); self.assertGreater(run[0], max(defs))


# owner 2026-11-23 (Monday list, Council 4-1): the run block sits at the end, so the file run as a script runs every
# test class (at line 1750 it stopped before 24 classes and helpers: 178 tests with 5 errors, against 254 as a module)
if __name__ == "__main__":
    unittest.main()

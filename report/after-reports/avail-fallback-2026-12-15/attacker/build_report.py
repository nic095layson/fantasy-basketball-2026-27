"""Builds attacker_report.json from pass1_reports.json + raw_extraction.json (both produced by
check_pages.py) and records the pass-2 agreement produced by check_pass2.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
p1 = json.load(open(os.path.join(HERE, "pass1_reports.json")))
raw = json.load(open(os.path.join(HERE, "raw_extraction.json")))
p2 = json.load(open(os.path.join(HERE, "pass2_results.json")))

EM = "—"


def board_of(label):
    return {b["name"]: b for b in raw[label]["board"] if b.get("name")}


def table_rows(label):
    out = {}
    for g in raw[label]["games"]:
        m = re.match(r"^(.*) \(([A-Z]{2,4})\)$", g["player"]["base"])
        out[m.group(1) if m else g["player"]["base"]] = g
    return out


pages = []
for r in p1:
    label = r["page"]
    board = board_of(label)
    rows = table_rows(label)
    entry = {
        "page": label,
        "page_file": r["page_file"],
        "status_file": r["status_file"],
        "status_file_date": r["status_date"],
        "table_rows_total": r["table_rows_total"],
        "table_rows_checked": r["table_rows_checked"],
        "table_rows_checked_with_game_today": r["table_rows_checked_with_game"],
        "table_rows_checked_with_empty_game_cell": r["table_rows_checked_without_game"],
        "rows_set_aside": [
            {"player": a["player"], "player_cell": a["player_cell"], "game": a["game"],
             "shown": {"status": a["shown_status"], "avail": a["shown_avail"]},
             "rule": {"status": a["rule_status"], "avail": a["rule_avail"]},
             "would_have_contradicted": a["would_contradict"]}
            for a in r["rows_set_aside"]],
        "out_today_card_present": r["out_today_card_present"],
        "start_sit_card": ({"heading": r.get("start_sit_heading"),
                            "players_told_to_start": r.get("start_sit_told_to_start", []),
                            "out_mentions_in_reasons": r.get("start_sit_out_mentions", [])}
                           if r["start_sit_card_present"] else None),
        "contradictions": [],
        "out_today_card_absent_but_starter_due": [],
        "observations_outside_the_four_checks": [],
    }
    # table: one contradiction per row, both fields reported
    by_player = {}
    for c in r["contradictions"]:
        if c["check"] != "table":
            continue
        e = by_player.setdefault(c["player"], {
            "check": "table", "player": c["player"], "nba_team": c.get("nba_team"),
            "where": "Today's games table, row '%s (%s)', game cell '%s'" % (c["player"], c.get("nba_team"), c.get("game", "")),
            "has_game_today": bool((c.get("game") or "").strip()),
            "shown": {}, "rule": {}, "fields_wrong": [], "rule_basis": c["rule_basis"]})
        e["shown"][c["field"]] = c["shown"]
        e["rule"][c["field"]] = c["rule"]
        e["fields_wrong"].append(c["field"])
    for name, e in by_player.items():
        g = rows.get(name)
        if g:
            e["shown"].setdefault("status", g["cells"][2])
            e["shown"].setdefault("avail", g["cells"][3])
        b = board.get(name)
        e["same_page_matchup_board_status_chip"] = (b["chips"][0] if b and b["chips"] else EM) if b else "player not on board"
        entry["contradictions"].append(e)
    for c in r["contradictions"]:
        if c["check"] == "out_today_false":
            entry["contradictions"].append({"check": "out_today_false", "player": c["player"], "where": c["where"],
                                            "shown": c["shown"], "rule": c["rule"], "rule_basis": c["rule_basis"]})
        elif c["check"] == "out_today_missing":
            entry["contradictions"].append({"check": "out_today_missing", "player": c["player"], "where": c["where"],
                                            "shown": c["shown"], "rule": c["rule"]})
        elif c["check"] == "start_sit":
            entry["contradictions"].append(dict(c))
    for d in r["out_today_card_absent_but_due"]:
        entry["out_today_card_absent_but_starter_due"].append({
            "player": d["player"], "where": d["where"], "lineup_card_slot": d["lineup_slots"],
            "matchup_board_slot": (board.get(d["player"]) or {}).get("slot"), "game": d["table_game"] or d["board_game"],
            "rule": d["rule"], "shown_in_table": (lambda g: {"status": g["cells"][2], "avail": g["cells"][3]} if g else None)(rows.get(d["player"]))})
    # observations (not counted)
    obs = entry["observations_outside_the_four_checks"]
    nonil = {n for n, b in board.items() if b["slot"] not in ("IL", "IL+")}
    missing = sorted(nonil - set(rows))
    for n in missing:
        obs.append({"kind": "roster_player_missing_from_todays_games_table", "player": n, "board_slot": board[n]["slot"],
                    "board_game": board[n]["smalls"][-1] if board[n]["smalls"] else None,
                    "note": "absent from the table, so his status/avail could not be checked there"})
    for n in sorted(set(rows) - nonil):
        if n in board and board[n]["slot"] in ("IL", "IL+"):
            obs.append({"kind": "IL_player_listed_in_todays_games_table", "player": n, "board_slot": board[n]["slot"]})
    for o in r["observations"]:
        k = o["kind"]
        if k in ("lineup_bench_note_vs_board_bench_differ", "player_both_in_starting_slot_and_bench_note",
                 "start_sit_mentioned_alternative_not_recommended", "out_today_parse_mismatch", "player_cell_unparsed",
                 "games_header_unexpected", "duplicate_card", "near_name_match_not_exact", "status_row_on_other_fantasy_team",
                 "page_js_errors", "extraction_error", "avail_not_2_decimals", "start_sit_decision_unparsed",
                 "out_today_refill_names_avail0_player", "out_today_swap_names_avail0_player",
                 "start_sit_sit_player_avail0_despite_both_still_play_claim", "keep_your_lineup_while_starter_avail0",
                 "board_only_starter_avail0_not_in_out_today", "start_sit_table_vs_decisions_differ"):
            obs.append(o)
        elif k == "lineup_vs_board_starters_differ":
            obs.append(dict(o, note="Lineup card lists today's (daily-fill) starters; matchup board shows roster slots"))
    nogame = [o["player"] for o in r["observations"] if o["kind"] == "table_row_without_game"]
    if nogame:
        obs.append({"kind": "table_rows_with_empty_game_cell", "count": len(nogame), "players": nogame,
                    "note": "the page lists non-IL roster players with no game today; checked anyway (rule is per row)"})
    pages.append(entry)

published = [p for p in pages if p["page"].startswith("published_")]
rebuilt = [p for p in pages if p["page"].startswith("rebuilt_")]


def tally(ps):
    t = {"pages": len(ps),
         "table_rows_total": sum(p["table_rows_total"] for p in ps),
         "table_rows_checked": sum(p["table_rows_checked"] for p in ps),
         "table_rows_checked_with_game_today": sum(p["table_rows_checked_with_game_today"] for p in ps),
         "table_rows_set_aside": sum(len(p["rows_set_aside"]) for p in ps),
         "contradictions_by_check": {
             "table": sum(1 for p in ps for c in p["contradictions"] if c["check"] == "table"),
             "out_today_false": sum(1 for p in ps for c in p["contradictions"] if c["check"] == "out_today_false"),
             "out_today_missing": sum(1 for p in ps for c in p["contradictions"] if c["check"] == "out_today_missing"),
             "start_sit": sum(1 for p in ps for c in p["contradictions"] if c["check"] == "start_sit")},
         "table_field_mismatches": {
             "status": sum(1 for p in ps for c in p["contradictions"] if c["check"] == "table" and "status" in c["fields_wrong"]),
             "avail": sum(1 for p in ps for c in p["contradictions"] if c["check"] == "table" and "avail" in c["fields_wrong"])},
         "table_contradictions_on_rows_with_a_game_today": sum(1 for p in ps for c in p["contradictions"] if c["check"] == "table" and c["has_game_today"]),
         "pages_with_at_least_one_contradiction": sum(1 for p in ps if p["contradictions"]),
         "pages_with_at_least_one_contradiction_list": [p["page"] for p in ps if p["contradictions"]],
         "pages_with_table_contradiction_on_a_row_with_a_game_today": sum(1 for p in ps if any(c["check"] == "table" and c["has_game_today"] for c in p["contradictions"])),
         "out_today_card_absent_but_starter_due": sum(len(p["out_today_card_absent_but_starter_due"]) for p in ps),
         "pages_with_at_least_one_contradiction_if_card_absent_case_counted": sum(1 for p in ps if p["contradictions"] or p["out_today_card_absent_but_starter_due"]),
         "pages_with_out_today_card": [p["page"] for p in ps if p["out_today_card_present"]],
         "table_contradiction_rows_where_same_page_board_chip_matches_rule": sum(
             1 for p in ps for c in p["contradictions"] if c["check"] == "table" and c["same_page_matchup_board_status_chip"] == c["rule"].get("status"))}
    return t


pair_pub = next(p for p in published if p["page"] == "published_2026-12-14")
report = {
    "checker": "independent attacker, attack_a12 (session model label withheld)",
    "run_date": "2026-12-15",
    "inputs": {
        "published_pages": "history/deck_<date>_pm.html (45 pages, 2026-10-29..2026-12-14; 2026-11-15 and 2026-12-07 absent)",
        "rebuilt_page": "pair/rebuilt_2026-12-14_pm.html with pair/status_2026-12-14_pm.json",
        "pair_published_identity": "pair/published_2026-12-14_pm.html is byte-identical to history/deck_2026-12-14_pm.html (sha256 ab273d6e...b2558f) and pair/status_2026-12-14_pm.json to history/status_2026-12-14_pm.json (sha256 3ed473f4...094a6f); it is entry 'published_2026-12-14' and is counted once."},
    "method": {
        "render": "Python Playwright, headless Chromium at the given executable; file:// URLs; all non-file/data/blob requests aborted (no network; Google Fonts blocked, no page JS errors); text read with textContent (script/style excluded) from the Today pane.",
        "rule": "name looked up exactly (string equality) in status rows; listed -> (yahoo_status, availability); not listed -> (no code, 1.0). Matching is by name only, not by the fantasy_team column.",
        "table_compare": "shown status must equal the rule code, with the em dash for no code; shown avail string must equal format(rule_availability, '.2f'). Player name = cell text minus chips minus the trailing ' (TEAM)'. One contradiction per row; fields_wrong lists status/avail.",
        "set_aside": "rows whose player cell contains 'no longer on your roster' are set aside and reported, not counted.",
        "out_today": "each '<name> (<slot>) is Out today' claim in the Out today card must have rule availability 0. Starters = Lineup-card slots other than BN/IL (pass 2 also used the matchup-board Pos column; same result). Game today = non-empty game cell in Today's games or a matchup-board game other than 'No game'.",
        "start_sit": "'told to start' = explicit 'Start X for Y (SLOT)' decisions (and the matching rows in its Category detail table). 'Keep your lineup ... the closest, start X for Y, costs/adds ...' is a mentioned alternative, not a start instruction (kept as an observation). 'Out' in a reason = the word Out in the card's visible text (tooltip title attributes excluded).",
        "verification": [
            "pass 2 (check_pass2.py): serialized DOM parsed with Python html.parser, checks re-implemented separately; agrees with pass 1 on all 46 pages (row counts, set-aside rows, and every contradiction per check).",
            "the 12-14 published, rebuilt and every history page were also re-rendered with the clock fixed to the page date 15:30 and at a 390px phone viewport: the Today's games, Lineup, Out today and Start/sit cards are identical in all three renders.",
            "rule values for the reported players were re-read straight from the status files.",
            "status files: no duplicate player names, no non-ASCII names, the availability always equals the tier value. Every owner-team status row names a player shown on the page, and no page player is listed under another fantasy team.",
            "known-answer tests (selftest/): mutated copies of status files (inputs untouched) made each detector fire as expected in both passes: table (T1), out-today missing (T2), out-today false (T3), start/sit told-to-start (T4), card-absent-but-due (T5). The 'Out'-in-a-reason path was tested on a synthetic text (T6). So the zero counts for out_today_missing and start_sit are not a dead detector.",
            "determinism: a second full run of pass 1 gave byte-identical pass1_reports.json and attacker_report.json.",
            "incidental: the first exploratory text search matched the page's own inline script (the client-side renderer inside the HTML, not the builder). All later reads exclude script/style, and no check relies on that script."]},
    "totals": {"published_45_pages": tally(published), "rebuilt_2026-12-14": tally(rebuilt)},
    "notable_observations_outside_the_four_checks": {
        "same_page_board_agrees_with_rule_on_contradicting_table_rows": "%d of %d" % (
            tally(published)["table_contradiction_rows_where_same_page_board_chip_matches_rule"], tally(published)["contradictions_by_check"]["table"]),
        "same_page_board_note": "On 30 of the 33 contradicting rows, the status chip in the Week matchup card on the same page equals the rule. The exceptions are Kyrie Irving on 11-01, 11-02 and 11-03, where the board chip matches the table instead. So most published pages contradict themselves.",
        "roster_players_with_a_game_missing_from_todays_games": [
            {"page": p["page"], "player": o["player"], "board_slot": o["board_slot"], "board_game": o["board_game"]}
            for p in published for o in p["observations_outside_the_four_checks"] if o["kind"] == "roster_player_missing_from_todays_games_table"],
        "missing_players_rule_status": "all four are healthy by the rule, so their absence hides no Out starter",
        "IL_player_listed_in_todays_games": [
            {"page": p["page"], "player": o["player"]} for p in published for o in p["observations_outside_the_four_checks"] if o["kind"] == "IL_player_listed_in_todays_games_table"],
        "lineup_card_player_in_a_starting_slot_and_in_its_bench_note": [
            {"page": p["page"], "player": o["player"], "lineup_slots": o["lineup_slots"]}
            for p in pages for o in p["observations_outside_the_four_checks"] if o["kind"] == "player_both_in_starting_slot_and_bench_note"],
        "lineup_card_bench_note_differs_from_board_BN": [
            {"page": p["page"], "bench_note": o["bench_note"], "board_BN": o["board_BN"]}
            for p in pages for o in p["observations_outside_the_four_checks"] if o["kind"] == "lineup_bench_note_vs_board_bench_differ"],
        "bench_note_caveat": "The Lineup card can show a re-filled (daily-fill) lineup, so a difference from the board's BN list is not by itself an error. The firm internal inconsistency is a player who is both in a starting slot and in the bench note: 11-27 Collin Gillespie (G) and PJ Washington (UTIL); 12-14 published Collin Gillespie (G).",
        "rebuilt_fixes_bench_note": "The rebuilt 12-14 page's bench note reads 'Kyrie Irving, Neemias Queta, Tyrese Haliburton', which matches the board. The published page reads 'Collin Gillespie', who also holds the G slot."},
    "pair_2026-12-14": {
        "published_contradictions": pair_pub["contradictions"],
        "published_out_today_card_absent_but_starter_due": pair_pub["out_today_card_absent_but_starter_due"],
        "rebuilt_contradictions": rebuilt[0]["contradictions"],
        "rebuilt_out_today_card_absent_but_starter_due": rebuilt[0]["out_today_card_absent_but_starter_due"],
        "published_table_rows_checked": pair_pub["table_rows_checked"],
        "rebuilt_table_rows_checked": rebuilt[0]["table_rows_checked"]},
    "ambiguities_and_resolutions": [
        {"issue": "The rule describes Today's games as one row per player with a game today, but every page lists all non-IL roster players (12-13 rows), many with an empty game cell (e.g. 12-14 published: Tyrese Haliburton, no game).",
         "resolution": "Every row was checked, because the rule applies to each row. The counts are also given restricted to rows that have a game today."},
        {"issue": "Check 2 says 'if the page has one'. 2026-11-02 has no Out today card, yet Kyrie Irving (rule O / 0.00) is a starter (Lineup Util, board Util) with a game (vs SAC).",
         "resolution": "Reported separately as out_today_card_absent_but_starter_due. It is not counted under 'out-today missing', which is read literally as needing the card to exist. A second page count that includes it is given; it does not change the number of pages (11-02 already has a table contradiction)."},
        {"issue": "Two slot tables: the Lineup card (today's daily-fill starters, no BN/IL rows, a separate 'Bench:' note) and the matchup board's Pos column (roster slots with BN/IL). They disagree on 6 early pages.",
         "resolution": "Pass 1 used the Lineup card and pass 2 used the union of both tables. The results are identical. On every page that has an Out today card, its slot matches both tables."},
        {"issue": "Start/sit 'Keep your lineup. ... the closest, start X for Y, costs Z' names a start without recommending it.",
         "resolution": "Not treated as a start instruction. Every such X (11-18 PJ Washington, 12-02 PJ Washington, rebuilt 12-14 Neemias Queta) is healthy by the rule anyway, so either reading gives 0."},
        {"issue": "The Week tab has 'Start/sit calls - followed, and how the night went' (11-05..12-06), which logs past mornings' calls with their dates.",
         "resolution": "This is not the Start/Sit card and was not checked against the same-day status file."},
        {"issue": "How 'no status code' and avail are displayed.",
         "resolution": "Across all 46 pages the status cell shows only D, O, P, Q or the em dash, and every avail is a 2-decimal string, so the comparison never needed any other 'none' marker or rounding rule."},
        {"issue": "The rule keys on the name only, while status rows also carry fantasy_team.",
         "resolution": "The match is on the name only. No table player was matched to a row of another fantasy team, and no near-miss names (case, accent or punctuation variants) occur."}],
    "pages": pages,
}
json.dump(report, open(os.path.join(HERE, "attacker_report.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(report["totals"], indent=1, ensure_ascii=False))
print(json.dumps(report["pair_2026-12-14"], indent=1, ensure_ascii=False)[:4000])

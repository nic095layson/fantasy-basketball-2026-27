"""Independent checker: Today's games / Out today / Start-sit cards vs the status-file rule.

Reads pages and status files under attack_a12/ only; writes attacker_report.json (and a raw
extraction dump) inside attack_a12/. Network is blocked for the browser (file:, data:, blob: only).
"""
import glob
import json
import os
import re
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
NONE_MARK = "—"  # em dash shown for "no status code"

EXTRACT_JS = r"""
() => {
  const out = {found:{}, games:[], lineup:[], lineup_notes:[], board:[], out_today:null, startsit:null, gone_rows:[]};
  const pane = document.getElementById('pane-today');
  if (!pane) { out.error = 'no #pane-today'; return out; }
  const cards = [...pane.querySelectorAll('.card')];
  const headOf = c => { const h = c.querySelector('h2'); return h ? h.textContent.trim() : ''; };
  const cellText = td => {
    const cl = td.cloneNode(true);
    const chips = [...cl.querySelectorAll('span.chip, .chip')].map(x => x.textContent.trim());
    cl.querySelectorAll('span.chip, .chip, small').forEach(x => x.remove());
    return {base: cl.textContent.trim(), chips: chips, full: td.textContent.trim()};
  };
  for (const c of cards) {
    const ht = headOf(c);
    if (/^Today's games/i.test(ht)) {
      out.found.games = (out.found.games || 0) + 1;
      const t = c.querySelector('table');
      const trs = t ? [...t.querySelectorAll('tr')] : [];
      out.games_header = trs.length ? [...trs[0].children].map(x => x.textContent.trim()) : null;
      for (const tr of trs.slice(1)) {
        const tds = [...tr.children];
        out.games.push({cells: tds.map(td => td.textContent.trim()), player: cellText(tds[0]), html0: tds[0].innerHTML});
      }
      out.games_notes = [...c.querySelectorAll('p')].map(p => p.textContent.trim());
    }
    if (/^Lineup$/i.test(ht)) {
      out.found.lineup = (out.found.lineup || 0) + 1;
      const t = c.querySelector('table');
      for (const tr of (t ? [...t.querySelectorAll('tr')] : [])) {
        const tds = [...tr.children];
        out.lineup.push(tds.map(td => td.textContent.trim()));
      }
      out.lineup_notes = [...c.querySelectorAll('p')].map(p => p.textContent.trim());
    }
    if (/^Out today/i.test(ht)) {
      out.found.out_today = (out.found.out_today || 0) + 1;
      out.out_today = {
        id: c.id,
        bolds: [...c.querySelectorAll('b')].map(b => b.textContent.trim()),
        paras: [...c.querySelectorAll('p')].map(p => ({text: p.textContent.trim(), chips: [...p.querySelectorAll('.chip')].map(x => x.textContent.trim()), cls: p.className})),
        text: c.textContent.trim()
      };
    }
    if (/^Start\/sit/i.test(ht)) {
      out.found.startsit = (out.found.startsit || 0) + 1;
      const t = c.querySelector('table');
      out.startsit = {
        heading: ht, id: c.id,
        decisions: [...c.querySelectorAll('p.decision')].map(p => ({text: p.textContent.trim(), bolds: [...p.querySelectorAll('b')].map(b => b.textContent.trim())})),
        zero: [...c.querySelectorAll('.zero')].map(z => z.textContent.trim()),
        table: t ? [...t.querySelectorAll('tr')].map(tr => [...tr.children].map(td => td.textContent.trim())) : [],
        visible_text: (() => { const cl = c.cloneNode(true); return cl.textContent.trim(); })(),
        titles: [...c.querySelectorAll('[title]')].map(x => x.getAttribute('title'))
      };
    }
  }
  // matchup board: owner's side is the first .mb-pl cell of each row; slot is td.slot
  const mt = document.querySelector('#mboard table.mb-players');
  if (mt) {
    out.found.board = 1;
    const head = mt.querySelector('tr');
    out.board_owner_team = head ? head.children[0].textContent.trim() : null;
    for (const tr of [...mt.querySelectorAll('tr')].slice(1)) {
      if (tr.classList.contains('mb-total')) continue;
      const pl = tr.querySelector('td.mb-pl');
      const slot = tr.querySelector('td.slot');
      if (!pl || !slot) continue;
      const b = pl.querySelector('b');
      const smalls = [...pl.querySelectorAll('small')].map(x => x.textContent.trim());
      out.board.push({name: b ? b.textContent.trim() : null, chips: [...pl.querySelectorAll('.chip')].map(x => x.textContent.trim()), smalls: smalls, slot: slot.textContent.trim(), full: pl.textContent.trim()});
    }
  }
  return out;
}
"""

ROW_NAME_RE = re.compile(r"^(?P<name>.+?) \((?P<team>[A-Z]{2,4})\)$")
OUT_B_RE = re.compile(r"^(?P<name>.+?) \((?P<slot>[A-Za-z+]+)\) is Out today$")
START_RE = re.compile(r"\b[Ss]tart (?P<start>.+?) for (?P<for>.+?)(?: ★)? \((?P<slot>[A-Za-z+]+)\):")
ALT_RE = re.compile(r"the closest, start (?P<start>.+?) for (?P<for>.+?)(?: ★)?, (?P<tail>costs|adds)")


def fold(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def load_status(path):
    d = json.load(open(path))
    rule = {}
    dups = []
    for r in d["rows"]:
        if r["player"] in rule:
            dups.append(r["player"])
        rule[r["player"]] = r
    return d, rule, dups


def rule_for(rule, name):
    r = rule.get(name)
    if r is None:
        return {"code": None, "avail": 1.0, "listed": False}
    return {"code": r["yahoo_status"], "avail": float(r["availability"]), "listed": True,
            "fantasy_team": r.get("fantasy_team"), "status_slot": r.get("slot")}


def show_code(code):
    return NONE_MARK if code is None else code


def near_matches(rule, name):
    f = fold(name)
    return [k for k in rule if k != name and fold(k) == f]


def check_page(label, page_path, status_path, data):
    sd, rule, dups = load_status(status_path)
    rep = {"page": label, "page_file": os.path.relpath(page_path, HERE), "status_file": os.path.relpath(status_path, HERE),
           "status_date": sd.get("date"), "contradictions": [], "table_rows_total": 0, "table_rows_checked": 0,
           "table_rows_checked_with_game": 0, "table_rows_checked_without_game": 0,
           "rows_set_aside": [], "out_today_card_present": False, "start_sit_card_present": False,
           "out_today_card_absent_but_due": [], "observations": [], "status_duplicates": dups}
    if data.get("error"):
        rep["observations"].append({"kind": "extraction_error", "detail": data["error"]})
        return rep
    found = data.get("found", {})
    for k in ("games", "lineup", "out_today", "startsit"):
        if found.get(k, 0) > 1:
            rep["observations"].append({"kind": "duplicate_card", "card": k, "count": found[k]})

    # ---------- owner roster facts from the page ----------
    board = {b["name"]: b for b in data.get("board", []) if b.get("name")}
    lineup_slots = {}
    for row in data.get("lineup", []):
        if len(row) >= 2:
            lineup_slots.setdefault(row[1], []).append(row[0])
    starters_lineup = {n for n, slots in lineup_slots.items() if any(s not in ("BN", "IL", "IL+") for s in slots)}
    starters_board = {n for n, b in board.items() if b["slot"] not in ("BN", "IL", "IL+")}
    bench_note = [t for t in data.get("lineup_notes", []) if t.startswith("Bench:")]
    bench_names = []
    if bench_note:
        bench_names = [x.strip() for x in bench_note[0][len("Bench:"):].split(",") if x.strip()]
    if starters_lineup != starters_board:
        rep["observations"].append({"kind": "lineup_vs_board_starters_differ",
                                    "lineup_only": sorted(starters_lineup - starters_board),
                                    "board_only": sorted(starters_board - starters_lineup)})
    board_bench = sorted(n for n, b in board.items() if b["slot"] == "BN")
    if bench_note and sorted(bench_names) != board_bench:
        rep["observations"].append({"kind": "lineup_bench_note_vs_board_bench_differ",
                                    "bench_note": bench_names, "board_BN": board_bench})
    for n in bench_names:
        if n in starters_lineup:
            rep["observations"].append({"kind": "player_both_in_starting_slot_and_bench_note", "player": n,
                                        "lineup_slots": lineup_slots.get(n)})

    # ---------- check 1: Today's games table ----------
    games_by_name = {}
    hdr = data.get("games_header")
    rep["games_header"] = hdr
    expected_hdr_ok = hdr is not None and len(hdr) >= 4 and hdr[2].lower() == "status" and hdr[3].lower() == "avail"
    if not expected_hdr_ok:
        rep["observations"].append({"kind": "games_header_unexpected", "header": hdr})
    for g in data.get("games", []):
        rep["table_rows_total"] += 1
        cells = g["cells"]
        base = g["player"]["base"]
        m = ROW_NAME_RE.match(base)
        name = m.group("name") if m else base
        nba = m.group("team") if m else None
        game = cells[1] if len(cells) > 1 else ""
        shown_status = cells[2] if len(cells) > 2 else None
        shown_avail = cells[3] if len(cells) > 3 else None
        has_game = bool(game.strip())
        games_by_name[name] = {"game": game, "status": shown_status, "avail": shown_avail}
        full = g["player"]["full"]
        if "no longer on your roster" in full.lower():
            r = rule_for(rule, name)
            rep["rows_set_aside"].append({"player": name, "player_cell": full, "game": game,
                                          "shown_status": shown_status, "shown_avail": shown_avail,
                                          "rule_status": show_code(r["code"]), "rule_avail": "%.2f" % r["avail"],
                                          "would_contradict": (shown_status != show_code(r["code"]) or shown_avail != "%.2f" % r["avail"])})
            continue
        if not m:
            rep["observations"].append({"kind": "player_cell_unparsed", "cell": full})
        extra_chips = [c for c in g["player"]["chips"] if c]
        if extra_chips:
            rep["observations"].append({"kind": "player_cell_chips", "player": name, "chips": extra_chips})
        rep["table_rows_checked"] += 1
        if has_game:
            rep["table_rows_checked_with_game"] += 1
        else:
            rep["table_rows_checked_without_game"] += 1
            rep["observations"].append({"kind": "table_row_without_game", "player": name, "shown_status": shown_status, "shown_avail": shown_avail,
                                        "board_game": (board.get(name) or {}).get("smalls", [None, None])[-1] if board.get(name) else None})
        r = rule_for(rule, name)
        exp_status = show_code(r["code"])
        exp_avail = "%.2f" % r["avail"]
        nm = near_matches(rule, name) if not r["listed"] else []
        if nm:
            rep["observations"].append({"kind": "near_name_match_not_exact", "page_name": name, "status_names": nm})
        if r["listed"] and r.get("fantasy_team") and data.get("board_owner_team") and r["fantasy_team"] != data["board_owner_team"]:
            rep["observations"].append({"kind": "status_row_on_other_fantasy_team", "player": name, "status_fantasy_team": r["fantasy_team"]})
        # numeric sanity on avail format
        try:
            shown_num = float(shown_avail)
        except (TypeError, ValueError):
            shown_num = None
        if shown_avail is not None and not re.fullmatch(r"\d\.\d\d", shown_avail or ""):
            rep["observations"].append({"kind": "avail_not_2_decimals", "player": name, "shown_avail": shown_avail})
        if shown_status != exp_status:
            rep["contradictions"].append({"check": "table", "field": "status", "player": name, "nba_team": nba,
                                          "where": "Today's games table, status column", "game": game,
                                          "shown": shown_status, "rule": exp_status,
                                          "rule_basis": ("listed in status file" if r["listed"] else "not listed -> healthy")})
        if shown_avail != exp_avail:
            rep["contradictions"].append({"check": "table", "field": "avail", "player": name, "nba_team": nba,
                                          "where": "Today's games table, avail column", "game": game,
                                          "shown": shown_avail, "rule": exp_avail,
                                          "numeric_equal": (shown_num is not None and abs(shown_num - r["avail"]) < 0.005),
                                          "rule_basis": ("listed in status file" if r["listed"] else "not listed -> healthy")})
        # cross-check board chip vs rule (observation only)
        if name in board:
            bchips = [c for c in board[name]["chips"] if c]
            bcode = bchips[0] if bchips else None
            if bcode != r["code"]:
                rep["observations"].append({"kind": "matchup_board_status_chip_vs_rule", "player": name,
                                            "board_chip": bcode, "rule_code": r["code"]})
            bgame = board[name]["smalls"][-1] if board[name]["smalls"] else None
            board_has_game = bgame is not None and bgame != "No game"
            if board_has_game != has_game:
                rep["observations"].append({"kind": "game_presence_table_vs_board_differ", "player": name,
                                            "table_game": game, "board_game": bgame})

    # ---------- check 2: Out today ----------
    ot = data.get("out_today")
    out_named = []
    if ot:
        rep["out_today_card_present"] = True
        claims = []
        for b in ot["bolds"]:
            mm = OUT_B_RE.match(b)
            if mm:
                claims.append((mm.group("name"), mm.group("slot"), b))
        text_hits = len(re.findall(r"is Out today", ot["text"]))
        if text_hits != len(claims):
            rep["observations"].append({"kind": "out_today_parse_mismatch", "bold_claims": len(claims), "text_hits": text_hits,
                                        "text": ot["text"]})
        for (name, slot, btxt) in claims:
            out_named.append(name)
            r = rule_for(rule, name)
            if r["avail"] != 0.0:
                rep["contradictions"].append({"check": "out_today_false", "player": name,
                                              "where": "Out today card: '%s'" % btxt, "shown": "is Out today (slot %s)" % slot,
                                              "rule": "%s / %.2f" % (show_code(r["code"]), r["avail"]),
                                              "rule_basis": ("listed in status file" if r["listed"] else "not listed -> healthy")})
            # observations on the re-fill / swap text (outside the four checks)
        for p in ot["paras"]:
            if "no longer on your roster" in p["text"].lower():
                rep["observations"].append({"kind": "out_today_entry_gone_chip", "text": p["text"]})
            mref = re.search(r"daily-fill rule: (.+?)\.$", p["text"])
            if mref:
                for part in mref.group(1).split(", "):
                    bits = part.split(" ", 1)
                    if len(bits) == 2:
                        rr = rule_for(rule, bits[1])
                        if rr["avail"] == 0.0:
                            rep["observations"].append({"kind": "out_today_refill_names_avail0_player", "slot": bits[0], "player": bits[1],
                                                        "rule": "%s / %.2f" % (show_code(rr["code"]), rr["avail"]), "text": p["text"]})
            mswap = re.search(r"start (.+?) at ([A-Za-z+]+):", p["text"])
            if mswap:
                rr = rule_for(rule, mswap.group(1))
                if rr["avail"] == 0.0:
                    rep["observations"].append({"kind": "out_today_swap_names_avail0_player", "player": mswap.group(1),
                                                "rule": "%s / %.2f" % (show_code(rr["code"]), rr["avail"]), "text": p["text"]})
    # starters with a game whom the rule gives availability 0
    due = []
    for n in sorted(starters_lineup):
        g = games_by_name.get(n)
        has_game_tbl = bool(g and g["game"].strip())
        b = board.get(n)
        bgame = (b["smalls"][-1] if b and b["smalls"] else None)
        has_game_board = bgame is not None and bgame != "No game"
        r = rule_for(rule, n)
        if r["avail"] == 0.0 and (has_game_tbl or has_game_board):
            due.append({"player": n, "lineup_slots": lineup_slots.get(n), "table_game": g["game"] if g else None, "board_game": bgame,
                        "game_evidence": ("table+board" if has_game_tbl and has_game_board else ("table only" if has_game_tbl else "board only")),
                        "rule": "%s / %.2f" % (show_code(r["code"]), r["avail"])})
    rep["starters_with_game_avail0_by_rule"] = due
    for d in due:
        if ot:
            if d["player"] not in out_named:
                rep["contradictions"].append({"check": "out_today_missing", "player": d["player"],
                                              "where": "Out today card omits a starter (Lineup slot %s) with a game today (%s)" % ("/".join(d["lineup_slots"] or []), d["table_game"] or d["board_game"]),
                                              "shown": "not listed in Out today card", "rule": d["rule"],
                                              "game_evidence": d["game_evidence"]})
        else:
            rep["out_today_card_absent_but_due"].append(dict(d, where="no Out today card on the page; starter (Lineup slot %s) with a game today (%s)" % ("/".join(d["lineup_slots"] or []), d["table_game"] or d["board_game"])))
    # board-based starters too (observation if differs)
    for n in sorted(starters_board - starters_lineup):
        r = rule_for(rule, n)
        b = board[n]
        bgame = b["smalls"][-1] if b["smalls"] else None
        if r["avail"] == 0.0 and bgame and bgame != "No game" and n not in out_named:
            rep["observations"].append({"kind": "board_only_starter_avail0_not_in_out_today", "player": n, "board_slot": b["slot"], "board_game": bgame})

    # ---------- check 3: Start/sit ----------
    ss = data.get("startsit")
    if ss:
        rep["start_sit_card_present"] = True
        rep["start_sit_heading"] = ss["heading"]
        told_start = []
        for dcs in ss["decisions"]:
            t = dcs["text"]
            for mm in START_RE.finditer(t):
                told_start.append((mm.group("start"), mm.group("for"), mm.group("slot"), t))
            ma = ALT_RE.search(t)
            if ma:
                ra = rule_for(rule, ma.group("start"))
                rf = rule_for(rule, ma.group("for"))
                rep["observations"].append({"kind": "start_sit_mentioned_alternative_not_recommended", "text": t,
                                            "start_player": ma.group("start"), "start_rule": "%s / %.2f" % (show_code(ra["code"]), ra["avail"]),
                                            "for_player": ma.group("for"), "for_rule": "%s / %.2f" % (show_code(rf["code"]), rf["avail"])})
            if re.search(r"Keep your lineup", t):
                # implicit: current starters with a game who are avail 0 would be 'kept'
                for d in due:
                    rep["observations"].append({"kind": "keep_your_lineup_while_starter_avail0", "player": d["player"], "rule": d["rule"]})
            if not START_RE.search(t) and not ALT_RE.search(t) and not re.search(r"Keep your lineup", t):
                rep["observations"].append({"kind": "start_sit_decision_unparsed", "text": t})
        # table 'start' column cross-check
        tbl = ss.get("table") or []
        if tbl:
            hdrs = [h.lower() for h in tbl[0]]
            if "start" in hdrs:
                si = hdrs.index("start"); fi = hdrs.index("for") if "for" in hdrs else None
                tstarts = [(row[si], row[fi].replace(" ★", "") if fi is not None else None) for row in tbl[1:]]
                dstarts = [(a, b) for (a, b, _, _) in told_start]
                if sorted(tstarts) != sorted(dstarts):
                    rep["observations"].append({"kind": "start_sit_table_vs_decisions_differ", "table": tstarts, "decisions": dstarts})
        for (st, fo, slot, t) in told_start:
            r = rule_for(rule, st)
            if r["avail"] == 0.0:
                rep["contradictions"].append({"check": "start_sit", "kind": "told_to_start_but_avail0", "player": st,
                                              "where": "Start/sit card: '%s'" % t, "shown": "Start %s for %s (%s)" % (st, fo, slot),
                                              "rule": "%s / %.2f" % (show_code(r["code"]), r["avail"])})
            rf = rule_for(rule, fo)
            if rf["avail"] == 0.0:
                rep["observations"].append({"kind": "start_sit_sit_player_avail0_despite_both_still_play_claim", "player": fo,
                                            "rule": "%s / %.2f" % (show_code(rf["code"]), rf["avail"]), "text": t})
        rep["start_sit_told_to_start"] = [s for (s, _, _, _) in told_start]
        # 'Out' in a stated reason: scan visible card text (title attributes excluded)
        vis = ss["visible_text"]
        outs = [mo for mo in re.finditer(r"\bOut\b", vis)]
        rep["start_sit_out_mentions"] = [vis[max(0, mo.start() - 80): mo.end() + 40] for mo in outs]
        for mo in outs:
            ctx = vis[max(0, mo.start() - 80): mo.end() + 40]
            # attribute to the nearest preceding roster name
            names = sorted(set(list(board.keys()) + list(games_by_name.keys())), key=len, reverse=True)
            prefix = vis[max(0, mo.start() - 80): mo.start()]
            cand = None; pos = -1
            for n in names:
                i = prefix.rfind(n)
                if i > pos:
                    pos = i; cand = n
            if cand is None:
                rep["observations"].append({"kind": "start_sit_out_mention_unattributed", "context": ctx})
                continue
            r = rule_for(rule, cand)
            if r["avail"] != 0.0:
                rep["contradictions"].append({"check": "start_sit", "kind": "called_out_but_not_avail0", "player": cand,
                                              "where": "Start/sit card reason: '%s'" % ctx, "shown": "Out",
                                              "rule": "%s / %.2f" % (show_code(r["code"]), r["avail"])})
    return rep


def extract(browser, path):
    ctx = browser.new_context()
    ctx.route("**/*", lambda route: route.continue_() if route.request.url.split(":")[0] in ("file", "data", "blob") else route.abort())
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + os.path.abspath(path), wait_until="load")
    pg.wait_for_timeout(300)
    data = pg.evaluate(EXTRACT_JS)
    data["page_errors"] = errs
    ctx.close()
    return data


def main():
    pages = []
    for p in sorted(glob.glob(os.path.join(HERE, "history", "deck_*_pm.html"))):
        date = re.search(r"deck_(\d{4}-\d\d-\d\d)_pm", p).group(1)
        pages.append(("published_" + date, p, os.path.join(HERE, "history", "status_%s_pm.json" % date)))
    pages.append(("rebuilt_2026-12-14", os.path.join(HERE, "pair", "rebuilt_2026-12-14_pm.html"), os.path.join(HERE, "pair", "status_2026-12-14_pm.json")))
    raw = {}
    reports = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        for label, page, status in pages:
            data = extract(b, page)
            raw[label] = data
            rep = check_page(label, page, status, data)
            if data.get("page_errors"):
                rep["observations"].append({"kind": "page_js_errors", "errors": data["page_errors"]})
            reports.append(rep)
        b.close()
    json.dump(raw, open(os.path.join(HERE, "raw_extraction.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(reports, open(os.path.join(HERE, "pass1_reports.json"), "w"), indent=1, ensure_ascii=False)
    for r in reports:
        kinds = {}
        for c in r["contradictions"]:
            kinds[c["check"]] = kinds.get(c["check"], 0) + 1
        print(r["page"], "rows", r["table_rows_total"], "checked", r["table_rows_checked"], "aside", len(r["rows_set_aside"]),
              "OT" if r["out_today_card_present"] else "--", kinds, "absent_due", len(r["out_today_card_absent_but_due"]))


if __name__ == "__main__":
    main()

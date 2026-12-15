"""Second, independent pass: serialize the rendered DOM, parse it in Python (html.parser), and
re-derive every contradiction without reusing pass-1 code. Prints a diff against pass1_reports.json."""
import glob
import json
import os
import re
from html.parser import HTMLParser

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.kids = tag, dict(attrs), parent, []

    def text(self):
        out = []
        for k in self.kids:
            out.append(k if isinstance(k, str) else ("" if k.tag in ("script", "style") else k.text()))
        return "".join(out)

    def cls(self):
        return (self.attrs.get("class") or "").split()

    def walk(self):
        for k in self.kids:
            if isinstance(k, Node):
                yield k
                yield from k.walk()

    def find_all(self, pred):
        return [n for n in self.walk() if pred(n)]


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", [], None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.kids.append(data)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def rule_of(rows, name):
    for r in rows:
        if r["player"] == name:
            return (r["yahoo_status"], float(r["availability"]))
    return (None, 1.0)


def analyse(html, status_rows):
    b = Builder(); b.feed(html)
    pane = [n for n in b.root.walk() if n.attrs.get("id") == "pane-today"]
    assert len(pane) == 1, "pane-today count %d" % len(pane)
    pane = pane[0]
    cards = pane.find_all(lambda n: "card" in n.cls())
    def head(c):
        hs = c.find_all(lambda n: n.tag == "h2")
        return norm(hs[0].text()) if hs else ""
    res = {"table": [], "aside": [], "rows": 0, "checked": 0, "out_false": [], "out_missing": [], "out_absent_due": [], "startsit": [], "shown_status_values": set()}
    games = [c for c in cards if head(c).startswith("Today's games")]
    lineup = [c for c in cards if head(c) == "Lineup"]
    outc = [c for c in cards if head(c).startswith("Out today")]
    ss = [c for c in cards if head(c).startswith("Start/sit")]
    has_game = {}
    # check 1
    for g in games:
        trs = g.find_all(lambda n: n.tag == "tr")
        for tr in trs[1:]:
            tds = [k for k in tr.kids if isinstance(k, Node) and k.tag in ("td", "th")]
            res["rows"] += 1
            cell0 = tds[0]
            full = norm(cell0.text())
            base = norm("".join(k if isinstance(k, str) else ("" if "chip" in k.cls() else k.text()) for k in cell0.kids))
            m = re.match(r"^(.*) \(([A-Z]+)\)$", base)
            name = m.group(1) if m else base
            game, st, av = norm(tds[1].text()), norm(tds[2].text()), norm(tds[3].text())
            res["shown_status_values"].add(st)
            has_game[name] = bool(game)
            if "no longer on your roster" in full:
                res["aside"].append(name)
                continue
            res["checked"] += 1
            code, avail = rule_of(status_rows, name)
            exp_st = "—" if code is None else code
            exp_av = "%.2f" % avail
            if st != exp_st or av != exp_av:
                res["table"].append((name, st + "/" + av, exp_st + "/" + exp_av, bool(game)))
    # starters from Lineup card
    starters = []
    for lc in lineup:
        for tr in lc.find_all(lambda n: n.tag == "tr"):
            tds = [k for k in tr.kids if isinstance(k, Node) and k.tag == "td"]
            if len(tds) >= 2:
                slot, name = norm(tds[0].text()), norm(tds[1].text())
                if slot not in ("BN", "IL", "IL+"):
                    starters.append(name)
    # board starters & games (owner side = first cell)
    board_games, board_starters = {}, []
    mb = [n for n in b.root.walk() if n.tag == "table" and "mb-players" in n.cls()]
    for t in mb:
        for tr in t.find_all(lambda n: n.tag == "tr")[1:]:
            tds = [k for k in tr.kids if isinstance(k, Node) and k.tag == "td"]
            if not tds or "mb-pl" not in tds[0].cls() or "mb-empty" in tds[0].cls():
                continue
            bs = [k for k in tds[0].kids if isinstance(k, Node) and k.tag == "b"]
            smalls = [norm(k.text()) for k in tds[0].kids if isinstance(k, Node) and k.tag == "small"]
            slot = [k for k in tds if "slot" in k.cls()]
            if bs:
                nm = norm(bs[0].text())
                board_games[nm] = smalls[-1] if smalls else None
                if slot and norm(slot[0].text()) not in ("BN", "IL", "IL+"):
                    board_starters.append(nm)
    # check 2
    named = []
    for oc in outc:
        for bb in oc.find_all(lambda n: n.tag == "b"):
            m = re.match(r"^(.*) \(([^()]*)\) is Out today$", norm(bb.text()))
            if m:
                named.append(m.group(1))
                if rule_of(status_rows, m.group(1))[1] != 0.0:
                    res["out_false"].append(m.group(1))
    for n in sorted(set(starters) | set(board_starters)):
        g = has_game.get(n, False) or (board_games.get(n) not in (None, "No game"))
        if g and rule_of(status_rows, n)[1] == 0.0 and n not in named:
            src = ("lineup" if n in starters else "") + ("+board" if n in board_starters else "")
            (res["out_missing"] if outc else res["out_absent_due"]).append((n, src))
    # check 3
    for sc in ss:
        for p in sc.find_all(lambda n: n.tag == "p" and "decision" in n.cls()):
            t = norm(p.text())
            for m in re.finditer(r"(?:^|\d\. )Start (.+?) for (.+?)(?: ★)? \(([A-Za-z]+)\):", t):
                if rule_of(status_rows, m.group(1))[1] == 0.0:
                    res["startsit"].append(("start", m.group(1)))
        vis = norm(sc.text())
        for m in re.finditer(r"\bOut\b", vis):
            res["startsit"].append(("out-mention", vis[max(0, m.start() - 60): m.end() + 20]))
    res["shown_status_values"] = sorted(res["shown_status_values"])
    return res


def main():
    pages = []
    for p in sorted(glob.glob(os.path.join(HERE, "history", "deck_*_pm.html"))):
        date = re.search(r"deck_(\d{4}-\d\d-\d\d)_pm", p).group(1)
        pages.append(("published_" + date, p, os.path.join(HERE, "history", "status_%s_pm.json" % date)))
    pages.append(("rebuilt_2026-12-14", os.path.join(HERE, "pair", "rebuilt_2026-12-14_pm.html"), os.path.join(HERE, "pair", "status_2026-12-14_pm.json")))
    p1 = {r["page"]: r for r in json.load(open(os.path.join(HERE, "pass1_reports.json")))}
    out = {}
    diffs = 0
    allvals = set()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME)
        for label, page, status in pages:
            ctx = br.new_context()
            ctx.route("**/*", lambda route: route.continue_() if route.request.url.split(":")[0] in ("file", "data", "blob") else route.abort())
            pg = ctx.new_page()
            pg.goto("file://" + page, wait_until="load")
            pg.wait_for_timeout(300)
            html = pg.content()
            ctx.close()
            rows = json.load(open(status))["rows"]
            r = analyse(html, rows)
            allvals |= set(r["shown_status_values"])
            out[label] = r
            a = p1[label]
            p1_table = sorted(set(c["player"] for c in a["contradictions"] if c["check"] == "table"))
            p2_table = sorted(set(x[0] for x in r["table"]))
            p1_of = sorted(c["player"] for c in a["contradictions"] if c["check"] == "out_today_false")
            p1_om = sorted(c["player"] for c in a["contradictions"] if c["check"] == "out_today_missing")
            p1_ss = sorted(c["player"] for c in a["contradictions"] if c["check"] == "start_sit")
            p1_abs = sorted(d["player"] for d in a["out_today_card_absent_but_due"])
            checks = [
                ("rows", a["table_rows_total"], r["rows"]),
                ("checked", a["table_rows_checked"], r["checked"]),
                ("aside", sorted(x["player"] for x in a["rows_set_aside"]), sorted(r["aside"])),
                ("table", p1_table, p2_table),
                ("out_false", p1_of, sorted(r["out_false"])),
                ("out_missing", p1_om, sorted(x[0] for x in r["out_missing"])),
                ("out_absent_due", p1_abs, sorted(x[0] for x in r["out_absent_due"])),
                ("startsit", p1_ss, sorted(x[1] for x in r["startsit"])),
            ]
            bad = [(k, x, y) for (k, x, y) in checks if x != y]
            if bad:
                diffs += 1
            print(label, "OK" if not bad else "DIFF %s" % bad, "| p2 table:", r["table"], "| absent_due:", r["out_absent_due"], "| missing:", r["out_missing"])
        br.close()
    print("pages with pass1/pass2 differences:", diffs)
    print("all shown status values:", sorted(allvals))
    json.dump(out, open(os.path.join(HERE, "pass2_results.json"), "w"), indent=1, ensure_ascii=False, default=list)


if __name__ == "__main__":
    main()

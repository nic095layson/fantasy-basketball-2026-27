#!/usr/bin/env python3
"""Attack A-12, availability consistency (owner 2026-12-14: "Queta has a game today - though -. Why are you saying
OUT?" and "Fix the Queta fallback and conduct red team tests to ensure Tool Integrity").

Question it tries to break: do the availabilities a deck shows or decides on in Today's games, the Out-today card,
the start/sit card and the bench reasons agree with the status file that deck was built from (the matchup board is
not judged)? The rule is the status file's own, as daily_brief.py applies it: a player the file lists has its
availability; a player it does not list is healthy (1.0). The 12-14 3 PM deck broke it: Queta, rested Sunday and
absent from the 3 PM file, was shown "O 0.00" from the 5 AM brief and dropped from the start/sit card.

The checker reads the page as rendered in a headless browser (what the owner sees) and the status rows embedded in
it, and applies the rule itself; it shares no code path with the deck. Per deck it counts:
  T  a Today's games row whose status or avail differs from the rule (a player gone since the morning is skipped
     and counted: he is off the roster and marked so)
  O  false_out: an Out-today entry for a player who can play; missing_out: a starter with a game whom the rule calls
     Out and the card omits
  S  a start/sit swap (grid or keep) that names a player the rule calls Out
  B  a bench reason "<name> Out" for a player who can play (false_out), or "<name> fits no open slot" for one with a
     game whom the rule calls Out (missing_out)
  M  the card's best swap is not the best the replacement table allows under the rule (none shown counts)
  E  the embedded status differs from that date's status file as the page's own commit held it (the file on disk
     outside a git checkout)
A page older than a card (Out today 2026-11-02, Start/Sit 2026-11-05) is not judged on that card.
O (missing_out) and M need the Yahoo slots the build used: the morning record's, or the 3 PM record's when the 3 PM
run refreshed the lineup side; an afternoon page without that refresh is not judged on them (counted as skipped).

    # incidence on published pages (the engine each was built with):
    python3 scripts/redteam/avail_consistency.py --root <season/daily checkout> [--decks GLOB] --out REC.json
    # the standing attack: re-build one published afternoon page with THIS kit's scripts, on the records of the
    # season/daily commit that published it, and judge both pages (exit 1 if the re-built page contradicts):
    python3 scripts/redteam/avail_consistency.py --rebuild 2026-12-14 [--records-rev origin/season/daily] --out REC.json
Re-run the standing attack whenever scripts/season_deck.py changes (its sha256 is in the record; run_attacks.py
--check calls the record STALE otherwise).
"""
import argparse
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import run_attacks  # noqa: E402
import deck_render_check as DRC  # noqa: E402  (the kit's browser launcher, as the deck tests use)

KIT_FILES = ["scripts/season_deck.py", "scripts/redteam/avail_consistency.py"]
RULE = "a player the build's status file lists has its availability; one it does not list is healthy (1.0) (daily_brief.py)"
BENCH = ("BN", "IL", "IL+")
DATA_RE = re.compile(r'<script[^>]*id="deck-data"[^>]*>(.*?)</script>', re.S)
ROW_RE = re.compile(r"^(.*?) \(([A-Z]{2,4})\)")
ITEM_RE = re.compile(r"^(.+) (Out|no game|fits no open slot)$")


def deck_data(html):
    return json.loads(DATA_RE.search(html).group(1))


def rendered(path):
    """The Today pane as the owner sees it: Today's games rows (cells) and the Start/Sit card's zero text."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, _exe, _tried = DRC._launch(p)
        try:
            pg = b.new_page()
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto("file://" + os.path.abspath(path), wait_until="load")
            pg.click("nav.tabs button:has-text('Today')")
            return pg.evaluate("""() => {
              const card=[...document.querySelectorAll('#pane-today .card')].find(c=>{const h=c.querySelector('h2');return h&&h.textContent.trim()==="Today's games";});
              const rows=card?[...card.querySelectorAll('tr')].slice(1).map(tr=>[...tr.querySelectorAll('td')].map(td=>td.innerText.trim())):[];
              const sw=document.querySelector('#swap-grid .zero');
              return {rows:rows, zero: sw?sw.innerText:""}; }""")
        finally:
            b.close()


def status_as_published(path, root, status_rel):
    """The status file as the commit that last wrote the page held it (audit F3, 2026-10-29: before that day the
    afternoon check rewrote status_<date>.json after the morning page was published); the file on disk when `root`
    is not a git checkout or does not hold the page. Returns (status or None, source)."""
    try:
        rel = os.path.relpath(path, root)
        rev = "" if rel.startswith("..") else _git("log", "-1", "--format=%H", "--", rel, cwd=root)
        if rev:
            return json.loads(_git("show", f"{rev}:{status_rel}", cwd=root)), f"file at the page's commit {rev[:7]}"
    except (subprocess.CalledProcessError, OSError, ValueError):
        pass
    sf = os.path.join(root, status_rel)
    if os.path.exists(sf):
        with open(sf, encoding="utf-8") as f:
            return json.load(f), "file on disk"
    return None, "no status file"


def check_deck(path, root):
    html = open(path, encoding="utf-8").read()
    D = deck_data(html)
    st = {r["player"]: r for r in (D.get("status") or {}).get("rows") or []}
    exp = lambda n: st[n].get("availability") if n in st else 1.0
    out_ = lambda n: (exp(n) or 0) <= 0
    code = lambda n: st[n].get("yahoo_status") if n in st else None
    gone = set((D.get("refresh") or {}).get("gone") or [])
    # D-HO-1 (2026-12-15): a 3 PM page shows the 3 PM roster's rows (today_now); judge the rows the page shows
    today = {r[0]: r for r in (D.get("today_now") or (D.get("brief") or {}).get("today") or [])}
    game = lambda n: bool(n in today and today[n][2])
    out = dict(deck=os.path.relpath(path, root), T=[], O=[], S=[], B=[], M=[], E=None,
               checked=dict(table_rows=0, skipped_gone=0, starters=None, bench_reasons=0, slots="judged",
                            # a page older than a card is not judged on it (Out today 11-02, Start/Sit 11-05)
                            out_today=len(D["out_today"] or []) if "out_today" in D else None,
                            swaps=None))
    has_out, has_swaps = "out_today" in D, "swap_grid" in D

    m = re.search(r"deck_(\d{4}-\d{2}-\d{2})(_pm)?\.html$", path)
    ref, out["E_source"] = status_as_published(path, root, f"data/status/status_{m.group(1)}{m.group(2) or ''}.json")
    out["E"] = (ref == D.get("status")) if ref is not None else out["E_source"]

    R = rendered(path)
    for cells in R["rows"]:
        mm = ROW_RE.match(cells[0]) if len(cells) >= 4 else None
        if not mm:
            continue
        n = mm.group(1)
        if n in gone:
            out["checked"]["skipped_gone"] += 1
            continue
        out["checked"]["table_rows"] += 1
        want = [code(n) or "—", "–" if exp(n) is None else f"{exp(n):.2f}"]
        if [cells[2] or "—", cells[3]] != want:
            out["T"].append(dict(player=n, shown=[cells[2] or "—", cells[3]], status_file=want))

    shown_out = [r["player"] for r in D.get("out_today") or []]
    out["O"] += [dict(player=n, kind="false_out", status_file=exp(n)) for n in shown_out if not out_(n)]

    pairs = list(D.get("swap_grid") or []) + ([D["swap_keep"]] if D.get("swap_keep") else [])
    if has_swaps:
        out["checked"]["swaps"] = len(pairs)
    for r in pairs:
        out["S"] += [dict(player=n, status_file=exp(n), pair=[r["start"], r["sit"]]) for n in (r["start"], r["sit"]) if out_(n)]

    z = re.search(r"today: (.*) — nothing to swap", R["zero"] or "")
    for item in (z.group(1).split(", ") if z else []):
        im = ITEM_RE.match(item.strip())
        if not im:
            continue
        out["checked"]["bench_reasons"] += 1
        n, why = im.group(1), im.group(2)
        if why == "Out" and not out_(n):
            out["B"].append(dict(player=n, kind="false_out", status_file=exp(n)))
        elif why == "fits no open slot" and out_(n):
            out["B"].append(dict(player=n, kind="missing_out", status_file=exp(n)))

    refresh = D.get("refresh")
    lt = (D.get("week_matchup") or {}).get("lineup_today") or {}
    slots = lt.get("slots") or {}
    if refresh and not refresh.get("lineup_refreshed"):
        slots, out["checked"]["slots"] = {}, "skipped: afternoon page without the 3 PM lineup refresh"
    elif not slots:
        out["checked"]["slots"] = "skipped: no Yahoo slots in the record"
    if slots:
        starters = [n for n, s in slots.items() if s not in BENCH and game(n)]
        out["checked"]["starters"] = len(starters)
        if has_out:
            out["O"] += [dict(player=n, kind="missing_out", status_file=exp(n)) for n in starters if out_(n) and n not in shown_out]
        allowed = []
        for starter, row in (lt.get("replacements") or {}).items():
            if slots.get(starter, "BN") in BENCH or not game(starter) or out_(starter):
                continue
            allowed += [[c["player"], starter, c["d_exp"]] for c in row.get("candidates") or []
                        if slots.get(c["player"]) == "BN" and game(c["player"]) and not out_(c["player"])]
        best = lambda xs: max(xs, key=lambda x: x[2]) if xs else None
        ba, bs = best(allowed), best([[r["start"], r["sit"], r["d_exp"]] for r in pairs])
        if has_swaps and ((ba is None) != (bs is None) or (ba and bs and abs(ba[2] - bs[2]) > 1e-9)):
            out["M"].append(dict(best_allowed=ba, best_shown=bs))
    out["contradictions"] = sum(len(out[k]) for k in "TOSBM") + (1 if out["E"] is False else 0)
    return out


def _git(*args, cwd=KIT):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def rebuild(date, records_rev, kit=KIT, deck_repo=None):
    """Re-build the published afternoon page of `date` with this kit's scripts on the records of the season/daily
    commit that published it (a detached worktree, removed afterwards), and judge the published and the re-built page.
    The input hashes of both builds are compared, so the re-build is shown to read the same records."""
    deck_repo = deck_repo or run_attacks.DECK
    rel = f"report/season/deck_{date}_pm.html"
    rev = _git("log", "-1", "--format=%H", records_rev, "--", rel, cwd=kit)
    if not rev:
        raise SystemExit(f"A-12: no commit on {records_rev} publishes {rel}")
    deck_before = _git("status", "--porcelain", cwd=deck_repo) if os.path.isdir(deck_repo) else None
    tmp = tempfile.mkdtemp(prefix="a12_")
    wt, out_dir = os.path.join(tmp, "records"), os.path.join(tmp, "out")
    _git("worktree", "add", "--detach", wt, rev, cwd=kit)
    try:
        shutil.copytree(os.path.join(kit, "scripts"), os.path.join(wt, "scripts"), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))
        p = subprocess.run([sys.executable, os.path.join(wt, "scripts", "season_deck.py"), "--date", date, "--phase", "pm",
                            "--out", out_dir], cwd=wt, capture_output=True, text=True,
                           env=dict(os.environ, DECK_REPO=deck_repo))
        if p.returncode or "SEASON DECK: PASS" not in p.stdout:
            raise SystemExit(f"A-12: the re-build failed (exit {p.returncode}): {(p.stdout + p.stderr)[-600:]}")
        if deck_before is not None and _git("status", "--porcelain", cwd=deck_repo) != deck_before:
            raise SystemExit(f"A-12: the re-build changed files in the deck repo {deck_repo}; stop and inspect")
        pub = json.load(open(os.path.join(wt, "report", "season", f"deck_record_{date}_pm.json"), encoding="utf-8"))
        new = json.load(open(os.path.join(out_dir, f"deck_record_{date}_pm.json"), encoding="utf-8"))
        same = sorted(k for k in new["inputs"] if (pub["inputs"].get(k) or {}).get("sha256") == new["inputs"][k].get("sha256"))
        differ = sorted((set(new["inputs"]) | set(pub["inputs"])) - set(same))
        published = check_deck(os.path.join(wt, rel), wt)
        rebuilt = check_deck(os.path.join(out_dir, f"deck_{date}_pm.html"), wt)
        published["deck"], rebuilt["deck"] = f"{rel} as published ({rev[:7]})", f"{rel} re-built with this kit's scripts"
        return dict(records_rev=records_rev, records_commit=rev[:7], published=published, rebuilt=rebuilt,
                    inputs=dict(same=same, differ=differ,
                                note="week_matchup_<date>_pm is re-computed by the build's 3 PM lineup refresh, so it may differ"))
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=kit, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)


def fingerprint():
    return dict(deck_head=run_attacks.engine_commit(run_attacks.DECK), kit_sha256=run_attacks.kit_fingerprint(KIT_FILES))


def totals(rows):
    return dict(decks=len(rows), decks_with_contradictions=sum(1 for r in rows if r["contradictions"]),
                by_kind={k: sum(len(r[k]) for r in rows) for k in "TOSBM"},
                embedded_status_equals_file=sum(1 for r in rows if r["E"] is True),
                checked={k: sum(r["checked"][k] or 0 for r in rows)
                         for k in ("table_rows", "skipped_gone", "out_today", "starters", "swaps", "bench_reasons")},
                slots_skipped=[r["deck"] for r in rows if r["checked"]["slots"] != "judged"])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", help="a season/daily checkout (published pages and status files)")
    ap.add_argument("--decks", default="report/season/deck_*_pm.html")
    ap.add_argument("--rebuild", metavar="DATE", help="re-build that day's afternoon page with this kit's scripts")
    ap.add_argument("--records-rev", default="origin/season/daily")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if a.rebuild:
        rb = rebuild(a.rebuild, a.records_rev)
        rows = [rb["published"], rb["rebuilt"]]
        verdict = "PASS" if rb["rebuilt"]["contradictions"] == 0 else "FAIL"
        rec = dict(attack="A-12", mode="rebuild", made_utc=now, rule=RULE, fingerprint=fingerprint(), verdict=verdict,
                   records_rev=rb["records_rev"], records_commit=rb["records_commit"], inputs=rb["inputs"],
                   totals=totals(rows), rows=rows)
        line = (f"A-12: {verdict} — {a.rebuild} afternoon page re-built with this kit's scripts: "
                f"{rb['rebuilt']['contradictions']} contradictions (published page: {rb['published']['contradictions']}); "
                f"inputs identical {len(rb['inputs']['same'])}, differ {rb['inputs']['differ']}")
    else:
        if not a.root:
            ap.error("--root is required without --rebuild")
        paths = sorted(p for p in glob.glob(os.path.join(a.root, a.decks)) if not p.endswith(".failed.html"))
        rows = [check_deck(p, a.root) for p in paths]
        verdict = None
        rec = dict(attack="A-12", mode="history", made_utc=now, rule=RULE, fingerprint=fingerprint(),
                   note="each page was built by the engine of its own day; the fingerprint names the checker's kit",
                   window=dict(glob=a.decks, first=rows[0]["deck"] if rows else None, last=rows[-1]["deck"] if rows else None),
                   totals=totals(rows), rows=rows)
        t = rec["totals"]
        line = (f"A-12 history: {t['decks_with_contradictions']} of {t['decks']} pages with contradictions; "
                f"by kind {t['by_kind']}; checked {t['checked']}")
    if not rec["totals"]["checked"]["table_rows"]:
        raise SystemExit("A-12: no Today's games row was read on any page: the checker, not the pages, is broken (rule 9)")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
    print(line)
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())

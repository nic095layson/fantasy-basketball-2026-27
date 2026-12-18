#!/usr/bin/env python3
"""Separate attacker vs attack A-12: exact agreement, or FAIL (red-team skill, step 2: "exact agreement is the only PASS").

The attacker (`attacker_report.json`, this folder) re-implemented A-12's rule from its statement alone, without
reading the code: "a player the build's status file lists has its availability; one it does not list is healthy
(1.0)". This script compares its findings with A-12's own records, one level up:

    ../a12_history_pm.json   A-12 on the 45 published afternoon pages, 2026-10-29 to 2026-12-14
    ../a12.json              A-12 on the 12-14 pair (the page as published, and re-built on the fixed code)

Compared, page by page (the four checks both make):
    table        (player, shown status, shown availability, status-file status, status-file availability)
    out today    players the Out-today card calls Out that the file says are healthy, and Out players it misses
    start/sit    count of contradictions on the start/sit card
    rows         table rows checked, and rows set aside (a player no longer on the roster)
and, for the pair, the three published contradictions and the rebuilt page's zero.
Outside the comparison (A-12 only, not in the attacker's brief): M (missed best swap) and B (bench reasons). The
script reports whether any page is contradicted by M or B alone; none is, so the contradicted-page sets compare like
for like.

    python3 compare_a12.py              # prints ATTACKER VS A-12: PASS|FAIL, exit 0|1
    python3 compare_a12.py --selftest   # one value changed in memory on each side must FAIL
"""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
A12_HISTORY = os.path.join(HERE, "..", "a12_history_pm.json")
A12_PAIR = os.path.join(HERE, "..", "a12.json")
ATTACKER = os.path.join(HERE, "attacker_report.json")


def _date(text):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", text)
    return m.group(1) if m else None


def a12_pages(hist):
    out = {}
    for r in hist["rows"]:
        out[_date(r["deck"])] = {
            "table": sorted((t["player"], t["shown"][0], t["shown"][1], t["status_file"][0], t["status_file"][1])
                            for t in r["T"]),
            "out_false": sorted(o["player"] for o in r["O"] if o.get("kind") == "false_out"),
            "out_missing": sorted(o["player"] for o in r["O"] if o.get("kind") != "false_out"),
            "start_sit": len(r["S"]),
            "rows_checked": r["checked"]["table_rows"],
            "set_aside": r["checked"]["skipped_gone"],
            "m_or_b": len(r["M"]) + len(r["B"]),
        }
    return out


def attacker_pages(att):
    out = {}
    for p in att["pages"]:
        if not p["page"].startswith("published_"):
            continue
        c = p["contradictions"]
        out[_date(p["page"])] = {
            "table": sorted((x["player"], x["shown"]["status"], x["shown"]["avail"], x["rule"]["status"],
                             x["rule"]["avail"]) for x in c if x["check"] == "table"),
            "out_false": sorted(x["player"] for x in c if x["check"] == "out_today_false"),
            "out_missing": sorted(x["player"] for x in c if x["check"] == "out_today_missing"),
            "start_sit": sum(1 for x in c if x["check"] == "start_sit"),
            "rows_checked": p["table_rows_checked"],
            "set_aside": len(p["rows_set_aside"]),
        }
    return out


def compare(hist, pair, att):
    """(ok, lines)."""
    diffs, notes = [], []
    a, b = a12_pages(hist), attacker_pages(att)
    if set(a) != set(b):
        diffs.append(f"page dates differ: A-12 only {sorted(set(a) - set(b))}, attacker only {sorted(set(b) - set(a))}")
    keys = ("table", "out_false", "out_missing", "start_sit", "rows_checked", "set_aside")
    for d in sorted(set(a) & set(b)):
        for k in keys:
            if a[d][k] != b[d][k]:
                diffs.append(f"{d} {k}: A-12 {a[d][k]!r} vs attacker {b[d][k]!r}")
    both = sorted(set(a) & set(b))

    def hit(p):
        return bool(p["table"] or p["out_false"] or p["out_missing"] or p["start_sit"])
    pages_a = [d for d in both if hit(a[d])]
    pages_b = [d for d in both if hit(b[d])]
    if pages_a != pages_b:
        diffs.append(f"contradicted pages differ: A-12 {pages_a} vs attacker {pages_b}")
    m_only = [d for d in both if a[d]["m_or_b"] and not hit(a[d])]
    if m_only:
        notes.append(f"NOTE: pages A-12 marks by M/B alone (outside the comparison): {m_only}")
    # the 12-14 pair
    pub = next(r for r in pair["rows"] if "as published" in r["deck"])
    reb = next(r for r in pair["rows"] if "re-built" in r["deck"])
    ap = att["pair_2026-12-14"]
    pub_a = sorted((t["player"], t["shown"][0], t["shown"][1], t["status_file"][0], t["status_file"][1])
                   for t in pub["T"])
    pub_b = sorted((x["player"], x["shown"]["status"], x["shown"]["avail"], x["rule"]["status"], x["rule"]["avail"])
                   for x in ap["published_contradictions"])
    if pub_a != pub_b:
        diffs.append(f"12-14 published: A-12 {pub_a} vs attacker {pub_b}")
    if pub_b != b.get("2026-12-14", {}).get("table"):
        diffs.append("12-14 published: the attacker's pair record differs from its own page record")
    reb_a = len(reb["T"]) + len(reb["O"]) + len(reb["S"])
    reb_b = len(ap["rebuilt_contradictions"])
    reb_page = next(p for p in att["pages"] if p["page"] == "rebuilt_2026-12-14")
    if reb_a != reb_b or reb_b != len(reb_page["contradictions"]):
        diffs.append(f"12-14 rebuilt: A-12 {reb_a} vs attacker {reb_b} (page list {len(reb_page['contradictions'])})")
    rows_pair = (pub["checked"]["table_rows"], reb["checked"]["table_rows"])
    rows_pair_b = (ap["published_table_rows_checked"], ap["rebuilt_table_rows_checked"])
    if rows_pair != rows_pair_b:
        diffs.append(f"12-14 rows checked: A-12 {rows_pair} vs attacker {rows_pair_b}")
    if hist["totals"]["by_kind"]["T"] != sum(len(a[d]["table"]) for d in a):
        diffs.append("A-12 totals.by_kind.T does not equal its own rows")
    tot = {k: sum(len(b[d][k]) if isinstance(b[d][k], list) else b[d][k] for d in b) for k in keys}
    if diffs:
        return False, [f"ATTACKER VS A-12: FAIL — {len(diffs)} difference(s)"] + ["  " + x for x in diffs] + notes
    return True, [f"ATTACKER VS A-12: PASS — {len(both)} pages, {tot['table']} table, {tot['out_false']} out-today "
                  f"false, {tot['out_missing']} out-today missing, {tot['start_sit']} start/sit, "
                  f"{tot['rows_checked']} rows checked, {tot['set_aside']} set aside, {len(pages_b)} pages "
                  f"contradicted; 12-14 pair {len(pub_a)} -> {reb_b}, identical on both sides"] + notes


def load():
    with open(A12_HISTORY, encoding="utf-8") as f:
        hist = json.load(f)
    with open(A12_PAIR, encoding="utf-8") as f:
        pair = json.load(f)
    with open(ATTACKER, encoding="utf-8") as f:
        att = json.load(f)
    return hist, pair, att


def selftest():
    hist, pair, att = load()
    ok, lines = compare(hist, pair, att)
    if not ok:
        print("SELFTEST: FAIL — the unchanged records do not PASS:\n" + "\n".join(lines))
        return 1
    caught = 0
    # 1: the attacker side, one availability in one table contradiction
    a2 = copy.deepcopy(att)
    page = next(p for p in a2["pages"] if p["page"].startswith("published_") and p["contradictions"])
    page["contradictions"][0]["shown"]["avail"] = "0.99"
    caught += not compare(hist, pair, a2)[0]
    # 2: the A-12 side, one out-today finding dropped
    h2 = copy.deepcopy(hist)
    row = next(r for r in h2["rows"] if r["O"])
    row["O"] = []
    caught += not compare(h2, pair, att)[0]
    # 3: the pair, the rebuilt page given one contradiction
    p2 = copy.deepcopy(pair)
    reb = next(r for r in p2["rows"] if "re-built" in r["deck"])
    reb["T"] = [{"player": "X", "shown": ["O", "0.00"], "status_file": ["—", "1.00"]}]
    caught += not compare(hist, p2, att)[0]
    print(f"SELFTEST: {'PASS' if caught == 3 else 'FAIL'} — {caught} of 3 one-value changes caught")
    return 0 if caught == 3 else 1


def main():
    if "--selftest" in sys.argv[1:]:
        return selftest()
    try:
        hist, pair, att = load()
    except (OSError, ValueError, KeyError) as e:
        print(f"ATTACKER VS A-12: FAIL — cannot read the records: {e}")
        return 1
    try:
        ok, lines = compare(hist, pair, att)
    except (KeyError, StopIteration, TypeError) as e:
        print(f"ATTACKER VS A-12: FAIL — a record lacks a field the comparison needs: {e!r}")
        return 1
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

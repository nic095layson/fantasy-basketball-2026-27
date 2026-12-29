#!/usr/bin/env python3
"""Daily status feed (Session 1 item 4; plan 2026-10-15 §4 A3).

Reads the Yahoo status letters carried in data/league_state.json (the owner's pasted or
uploaded rosters page) and tries ESPN's injury feed; writes data/status/status_<date>.json
with an availability tier per flagged player and the dated receipts behind it. Owner
overrides (data/status_overrides.json) win, and must carry their own dated receipt.

Tiers (stated to the owner 2026-10-15 before the first run): Yahoo O -> out 0.00;
Q -> questionable 0.50 (a coin flip absent better information); no letter -> healthy 1.00.
An unknown letter is refused, never guessed.

Gate (`--check`): a Q/O-flagged row at availability 1.00 with no receipt FAILS, and every
flagged row needs at least one receipt with a date — the draft-night gap (Durant and
Bridges were Q and nothing read it).

    python3 scripts/status_feed.py [--date YYYY-MM-DD]     # build today's file
    python3 scripts/status_feed.py --check [FILE]           # gate the newest (or named) file
"""
import argparse
import datetime
import glob
import json
import os
import sys
import urllib.request

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_ledger  # noqa: E402
STATE = os.path.join(KIT, "data", "league_state.json")
OVERRIDES = os.path.join(KIT, "data", "status_overrides.json")
OUTDIR = os.path.join(KIT, "data", "status")
ESPN_INJURIES = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries"
ESPN_SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={ymd}"
OWNER_SEAT = 10
TIERS = {None: ("healthy", 1.00), "Q": ("questionable", 0.50), "O": ("out", 0.00),
         # 2026-10-19: P (probable) seen on the owner's rosters paste (Curry); 0.75 is a stated default, D-IS-6
         "P": ("probable", 0.75),
         # 2026-10-20: NA (not active) seen on the owner's rosters paste (Kevin Porter Jr.); 0.00 like O, a stated default, D-IS-7
         "NA": ("not active", 0.00),
         # 2026-10-21: D seen on the Flaim available-player list (Isaiah Stewart); the owner: "Stewart's 'D' means
         # 'Doubtful'". 0.25 is a stated default, halfway between Q and O as P sits above Q, D-IS-10
         "D": ("doubtful", 0.25),
         # 2026-12-21: OFS (out for season) seen on Yahoo through Flaim (Goga Bitadze) halted LEAGUE LIVE three runs;
         # the owner's card "OFS = out, 0.0 (Recommended)". 0.00 like O and NA, D-IS-11
         "OFS": ("out for season", 0.00)}


def tier(letter):
    if letter not in TIERS:
        raise ValueError(f"unknown status letter {letter!r}: add it to TIERS on the record, do not guess")
    return TIERS[letter]


def try_espn(timeout=15):
    at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        with urllib.request.urlopen(ESPN_INJURIES, timeout=timeout) as r:
            return json.load(r), {"attempted": at, "ok": True, "url": ESPN_INJURIES}
    except Exception as e:  # recorded, never silent
        return None, {"attempted": at, "ok": False, "url": ESPN_INJURIES, "detail": f"{type(e).__name__}: {e}"}


def espn_rows(feed):
    """One row per listed player from ESPN's injury feed: the fields the waiver scan's status gate reads (owner
    2026-10-28, "Status gate"). Pinned daily as data/status/espn_injuries_<date>.json so the brief re-runs from records."""
    rows = []
    for team in (feed or {}).get("injuries", []):
        for i in team.get("injuries", []):
            a = i.get("athlete") or {}
            if a.get("displayName"):
                rows.append({"player": a["displayName"], "team": (a.get("team") or {}).get("abbreviation"),
                             "status": i.get("status"), "date": i.get("date"), "comment": i.get("shortComment"),
                             # owner 2026-10-28 (item 5): ESPN's expected return splits a one-game Out from a long one
                             "return_date": (i.get("details") or {}).get("returnDate")})
    return rows


def receipt_source(state):
    """(label, file, sha256) of the roster source the letters came from (owner 2026-10-21: Flaim first)."""
    s = state.get("sources", {})
    if "flaim" in s:
        return "Yahoo roster read through Flaim (get_roster, read-only)", s["flaim"].get("pull_file"), s["flaim"].get("pull_sha256")
    if "fantasybot" in s:
        return "FantasyBot roster pull", s["fantasybot"].get("pull_file"), s["fantasybot"].get("pull_sha256")
    src = s.get("pdf", {})
    return "Yahoo Starting Rosters page (owner upload)", src.get("file"), src.get("sha256")


def build(state, espn=None, espn_attempt=None, overrides=None):
    label, src_file, src_sha = receipt_source(state)
    rows = []
    for team in state["teams"]:
        for p in team["players"]:
            if not p.get("status"):
                continue
            name, avail = tier(p["status"])
            rows.append({
                "player": p["player"], "fantasy_team": team.get("name"), "seat": team.get("seat"),
                "slot": p.get("slot"), "yahoo_status": p["status"], "tier": name, "availability": avail,
                "receipts": [{"source": label, "file": src_file,
                              "sha256": src_sha, "captured": state["as_of"],
                              "text": f"{p['status']} beside {p['player']} ({team.get('name')}, {p.get('slot')})"}],
                "espn": espn_attempt or {"ok": False, "detail": "not attempted"},
            })
    for name, ov in (overrides or {}).items():
        for r in rows:
            if r["player"] == name:
                r["availability"] = ov["availability"]
                r["tier"] = ov.get("tier", r["tier"])
                r["receipts"].append(ov["receipt"])
    rows.sort(key=lambda r: (r["seat"] != OWNER_SEAT, r["seat"] or 99, r["player"]))
    return rows


# D-HO-2 (owner 2026-12-15, "Fail under 10 rows"): a status file this thin is a broken pull, not a healthy league. A pull
# that lost the status field would read every player healthy (daily_brief: no row = 1.0) and pass the receipt check.
# Basis: the 104 files on season/daily, 10-15 to 12-14, hold 16 to 53 rows (afternoon 25 to 42).
MIN_ROWS = 10

# owner 2026-12-28 ("1", a warning when ESPN's return dates arrive blank): below this share of dated rows the injury feed has
# lost its dates, and every injured player keeps today's tag all week with nothing to say so. week_matchup._return_dates
# warns; nothing fails and the dates that did arrive are used. Basis: the 121 feeds on season/daily, 10-28 to 12-28, hold a
# date in 98.9% of their rows or more.
RETURN_DATED_MIN = 0.80

# D-RF-1 (owner 2026-12-22, "Build both fixes"): a roster thinner than this is a partly read pull. The missing players
# would be offered as free agents. Basis: 111 Yahoo pulls, 10-22 to 12-21, hold 13 to 15 players a team; 12 leaves room
# for one open spot. A team that lost one to three players can still pass.
MIN_ROSTER = 12


def roster_faults(teams):
    """What is wrong with {team: [player name, ...]}: a team under the floor, or one player on two teams."""
    out = [f"{t} has {len(ps)} player(s), under the floor of {MIN_ROSTER}: a partly read roster" for t, ps in teams.items()
           if len(ps) < MIN_ROSTER]
    on = {}
    for t, ps in teams.items():
        for p in ps:
            on.setdefault(p, []).append(t)
    return out + [f"{p} is on {' and '.join(ts)}" for p, ts in on.items() if len(ts) > 1]


def gate(rows):
    """The status gate: the row floor, then the receipt check."""
    floor = [f"{len(rows)} row(s), under the floor of {MIN_ROWS}: a pull that lost the status field reads every player healthy"] \
        if len(rows) < MIN_ROWS else []
    return floor + check(rows)


def check(rows):
    problems = []
    for r in rows:
        if r.get("yahoo_status") not in ("Q", "O", "P", "NA", "D", "OFS"):
            continue
        dated = [x for x in r.get("receipts", []) if x.get("captured") or x.get("date")]
        if r["availability"] >= 1.0 and not dated:
            problems.append(f"{r['player']}: Yahoo {r['yahoo_status']} at availability 1.00 with no dated receipt")
        elif not dated:
            problems.append(f"{r['player']}: Yahoo {r['yahoo_status']} tiered {r['availability']:.2f} with no dated receipt")
    return problems


def tips_path(outdir, date):
    return os.path.join(outdir, f"tips_{date}_pm.json")


def tips_rows(scoreboard):
    """Today's games off ESPN's scoreboard: teams in the pool's codes, the tip time and where the game stands."""
    import box_pull as BP
    return [dict(away=a, home=h, tip_utc=e.get("date"), state=t.get("state"), status=t.get("name"))
            for e in (scoreboard or {}).get("events", []) for a, h in [BP._sides(e)] for t in [(e.get("status") or {}).get("type") or {}]]


def pin_tips(outdir, date, fetch=None):
    """Owner 2026-12-28 ("1", started games on the 3 PM page): the afternoon run writes today's tip times beside its
    status file (tips_<date>_pm.json), so the page can leave out a pickup or a lineup move whose game has started
    (week_matchup.read_tips). Returns the printed line. A failed read writes nothing; the page then says so."""
    url = ESPN_SCOREBOARD.format(ymd=date.replace("-", ""))
    at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def get(u):
        with urllib.request.urlopen(u, timeout=15) as r:
            return json.load(r)
    try:
        games = tips_rows((fetch or get)(url))
    except Exception as e:  # recorded, never silent
        return f"tip times: NOT READ — {type(e).__name__}: {e}; the page will say so"
    with open(tips_path(outdir, date), "w", encoding="utf-8") as f:
        json.dump({"date": date, "fetched": at, "url": url, "games": games}, f, indent=1, ensure_ascii=False)
    return f"tip times: read, {len(games)} games, {sum(1 for g in games if g['state'] != 'pre')} started or over"


def outputs(outdir, date, phase="am"):
    """The status file and the ESPN pin a run writes. Owner 2026-10-29 (audit F3): the 3 PM run writes
    status_<date>_pm.json and espn_injuries_<date>_pm.json, so the morning's files stay as its brief and deck hashed them."""
    sfx = "_pm" if phase == "pm" else ""
    return (os.path.join(outdir, f"status_{date}{sfx}.json"), os.path.join(outdir, f"espn_injuries_{date}{sfx}.json"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--check", nargs="?", const="__newest__")
    ap.add_argument("--phase", choices=("am", "pm"), default="am", help="pm: the 3 PM run's files (status_<date>_pm.json)")
    ap.add_argument("--ledger", default=run_ledger.LEDGER, help="run-ledger for a standalone run's row ('' to skip)")
    a = ap.parse_args()
    led = (lambda v, d: run_ledger.standalone_record("status_feed --check" if a.check else "status_feed", v, d, ledger=a.ledger)) if a.ledger else (lambda v, d: None)
    if a.check:
        path = a.check if a.check != "__newest__" else (sorted(glob.glob(os.path.join(OUTDIR, "status_*.json"))) or [None])[-1]
        if not path:
            print("STATUS GATE: FAIL — no status file"); led("FAIL", "no status file")
            sys.exit(1)
        rec = json.load(open(path, encoding="utf-8"))
        problems = gate(rec["rows"])
        if problems:
            print(f"STATUS GATE: FAIL — {os.path.basename(path)}")
            for p in problems:
                print("  -", p)
            led("FAIL", f"{os.path.basename(path)}: {len(problems)} problem(s)")
            sys.exit(1)
        print(f"STATUS GATE: PASS — {os.path.basename(path)}: {len(rec['rows'])} flagged row(s), each tiered with a dated receipt")
        led("PASS", f"{os.path.basename(path)}: {len(rec['rows'])} flagged row(s)")
        sys.exit(0)
    state = json.load(open(STATE, encoding="utf-8"))
    espn, attempt = try_espn()
    overrides = json.load(open(OVERRIDES, encoding="utf-8")) if os.path.exists(OVERRIDES) else {}
    rows = build(state, espn, attempt, overrides)
    os.makedirs(OUTDIR, exist_ok=True)
    out, pin = outputs(OUTDIR, a.date, a.phase)
    rec = {"date": a.date, "league_state_as_of": state["as_of"], "tiers": {str(k): v for k, v in TIERS.items()},
           "espn": attempt, "rows": rows}
    json.dump(rec, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if attempt["ok"]:
        json.dump({"date": a.date, "fetched": attempt["attempted"], "url": ESPN_INJURIES, "rows": espn_rows(espn)},
                  open(pin, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    mine = [r for r in rows if r["seat"] == OWNER_SEAT]
    print(f"status: {len(rows)} flagged row(s) league-wide; yours: "
          + ", ".join(f"{r['player']} {r['yahoo_status']}→{r['availability']:.2f}" for r in mine))
    print(f"ESPN injuries: {'read' if attempt['ok'] else 'NOT READ — ' + attempt['detail']}")
    if a.phase == "pm":
        print(pin_tips(OUTDIR, a.date))
    print(f"wrote {os.path.relpath(out, KIT)}")


if __name__ == "__main__":
    main()

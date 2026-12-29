#!/usr/bin/env python3
"""Engine constants: registry vs live engine (post-mortem 2026-10-19, D-PM-1 / D-PM-4; RULES.md rule 5).

The 10/19 red team found that the simulator's judgment constants (the games shock, the per-game CVs, the
availability tiers, 3.5 games a week) were hand-set, had never been tested against anything but themselves,
and moved the owner's title share by ±3 points — more than the ±0.4 the report quoted. Nothing could fail,
because nothing recorded what each constant was FOR or what vouched for it. This check makes that a gate:

  * every constant in scripts/redteam/constants_registry.json must equal the live deck value (drift);
  * every module-level UPPER_CASE constant of arena.py / hoops.py that the engine reads must be registered (and of
    the kit's season_lines, minutes_line, co_gm and status_feed; 2026-10-28 D-WS-1 added the last two);
  * every entry carries a status — settings | structural | measured | declared_band | uncalibrated — with a
    record path for measured/declared_band/settings and a decision id for uncalibrated;
  * the deck commit is recorded (engine fingerprint).

    python3 scripts/redteam/check_constants.py [--deck PATH] [--json OUT]
Prints 'CONSTANTS CHECK: PASS — ...' and exits 0, or 'CONSTANTS CHECK: FAIL' with each problem, exit 1.
"""
import argparse
import importlib
import inspect
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(os.path.dirname(HERE))
DECK = os.path.abspath(os.environ.get("DECK_REPO") or os.path.join(KIT, "..", "yahoo-fantasy-basketball"))
REGISTRY = os.path.join(HERE, "constants_registry.json")
STATUSES = ("settings", "structural", "measured", "declared_band", "uncalibrated")
# Module-level names that are paths, derived aliases or environment, not judgment constants.
# arena.WEEKLY_TIERS (2026-12-15) is the value table behind arena.weekly_availability, which is registered and read
# tier by tier through TIER_NOTES below, so a drift in it fails there; registering it again would count one constant twice.
IGNORE = {"arena": {"ARENA_DIR", "REPO", "DATA", "CATS", "BASE_POS", "STRATEGIES", "DEFAULT", "WEEKLY_TIERS"},
          "hoops": {"DATA_PATH", "FRESH_PATH", "STATE_PATH", "POSITIONAL_SLOTS", "COUNT_COLS", "MUST_HAVE",
                    "NUMERIC_COLS", "DECK_HTML", "NICKNAMES", "NAME_SUFFIXES"},
          # the kit's in-season blend (2026-10-19): paths and column maps are not judgment constants
          # (2026-10-22, D-RR-1: OVERRIDES is a path and OVERRIDE_FIELDS a column list, like ADDITIONS)
          "season_lines": {"HERE", "KIT", "DECK", "KIT_CSV", "DECK_CSV", "ADDITIONS", "ACTUALS", "OUT", "KIT_COLS", "DECK_COLS", "DEC",
                           "OVERRIDES", "OVERRIDE_FIELDS", "STATE", "AVAILABLE_NOTE", "ESPN_POS", "PULLS"},
          # the minutes-trend candidate line (2026-10-27, build 2): paths and column lists are not judgment constants
          "minutes_line": {"HERE", "KIT", "SEASON", "ACTUALS", "POOL", "KIT_CSV", "PRE_KIT", "SCALED", "DEC"},
          # the threes-split candidate line (2026-11-12): paths are not judgment constants
          "threes_line": {"HERE", "KIT", "SEASON", "ACTUALS", "POOL", "KIT_CSV", "PRE_KIT", "PRIOR"},
          # the usage-share candidate line (2026-12-21): paths are not judgment constants
          "usage_line": {"HERE", "KIT", "SEASON", "ACTUALS", "POOL", "KIT_CSV", "PRIOR"},
          # the waiver gate's status tiers (2026-10-28, D-WS-1): paths, the owner's seat, the lines tag, the team-code
          # map and the category alias are identifiers, not judgment constants
          "co_gm": {"KIT", "DECK", "STATE", "SCHEDULE", "GAMES", "OWNER_SEAT", "LINES_TAG", "TEAM_CODE", "CATS"},
          "status_feed": {"KIT", "STATE", "OVERRIDES", "OUTDIR", "ESPN_INJURIES", "ESPN_SCOREBOARD", "OWNER_SEAT"},
          # the decision log's grader (2026-10-31): paths and the stat column list are not judgment constants
          "decision_grade": {"HERE", "KIT", "BOARDS", "ACTUALS", "OUTDIR", "GRADES", "SCORECARD", "STATS"},
          # the IL-return scenarios (2026-10-31): paths, the seeds and the rule's label are not judgment constants
          "il_return": {"HERE", "KIT", "SEEDS", "STATUS_DIR", "OUTDIR", "ROOM_RULE"},
          # the daily fact check (2026-12-29, D-FC-1): paths, the auto rows' note prefix, how many names the status line
          # prints and a sentence are not judgment constants
          "fact_check": {"HERE", "KIT", "SEASON", "STATUS", "AUTO", "TAIL", "UNREAD"}}
TIER_NOTES = {"healthy": "", "mild": "inj-acl-mild", "risk": "inj-knee-risk", "recovery": "inj-achilles-recovery",
              "out": "out-season"}


def load_registry(path=REGISTRY):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _plain(v):
    """JSON-comparable form: tuples -> lists, dict order ignored, floats rounded."""
    if isinstance(v, dict):
        return {str(k): _plain(x) for k, x in sorted(v.items(), key=lambda kv: str(kv[0]))}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if isinstance(v, float):
        return round(v, 9)
    return v


def read_live(deck=DECK):
    """{(module, name): value} from the live deck modules, plus the two tier functions and the 3.5 games/week
    literal read out of team_week_model's source (it is not a module constant)."""
    for d in (os.path.join(deck, "scripts"), os.path.join(deck, "arena")):
        if d not in sys.path:
            sys.path.insert(0, d)
    hoops = importlib.import_module("hoops")
    arena = importlib.import_module("arena")
    kit_scripts = os.path.join(KIT, "scripts")
    if kit_scripts not in sys.path:
        sys.path.insert(0, kit_scripts)
    season_lines = importlib.import_module("season_lines")
    minutes_line = importlib.import_module("minutes_line")
    threes_line = importlib.import_module("threes_line")
    usage_line = importlib.import_module("usage_line")
    co_gm = importlib.import_module("co_gm")
    status_feed = importlib.import_module("status_feed")
    decision_grade = importlib.import_module("decision_grade")
    il_return = importlib.import_module("il_return")
    fact_check = importlib.import_module("fact_check")
    live = {}
    for modname, mod in (("arena", arena), ("hoops", hoops), ("season_lines", season_lines), ("minutes_line", minutes_line), ("threes_line", threes_line), ("usage_line", usage_line),
                         ("co_gm", co_gm), ("status_feed", status_feed), ("decision_grade", decision_grade),
                         ("il_return", il_return), ("fact_check", fact_check)):
        for name, val in vars(mod).items():
            if name.isupper() and not name.startswith("_") and name not in IGNORE[modname] \
                    and not callable(val) and not inspect.ismodule(val):
                live[(modname, name)] = val
    live[("hoops", "CATS")] = hoops.CATS
    live[("hoops", "availability")] = {t: hoops.availability({"note": n}) for t, n in TIER_NOTES.items()}
    live[("arena", "weekly_availability")] = {t: arena.weekly_availability({"note": n}) for t, n in TIER_NOTES.items()}
    src = inspect.getsource(arena.team_week_model)
    m = re.search(r"\bg\s*=\s*([0-9.]+)\s*\*\s*a\b", src)
    live[("arena", "GAMES_PER_WEEK")] = float(m.group(1)) if m else None
    return live


def deck_commit(deck=DECK):
    try:
        return subprocess.run(["git", "-C", deck, "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def check(registry, live):
    """(ok, problems) for a registry dict against a {(module, name): value} map."""
    problems = []
    seen = set()
    for e in registry.get("constants", []):
        key = (e.get("module"), e.get("name"))
        seen.add(key)
        label = f"{key[0]}.{key[1]}"
        if e.get("status") not in STATUSES:
            problems.append(f"{label}: status {e.get('status')!r} is not one of {', '.join(STATUSES)}")
        elif not (e.get("record") or "").strip():
            problems.append(f"{label}: status {e['status']} needs a record path or note")
        # 2026-11-02 (runner finding 1): the sweep raises on a declared_band entry without a band, so the checker that
        # runs at merge time asks for the same thing the Monday sweep will
        if e.get("status") == "declared_band" and not (isinstance(e.get("band"), list) and e["band"]
                                                        and all(isinstance(b, dict) and b.get("label") for b in e["band"])):
            problems.append(f"{label}: declared_band needs a band (a list of labelled variants the sweep can patch)")
        if e.get("status") == "uncalibrated" and not (e.get("decision") or "").strip():
            problems.append(f"{label}: uncalibrated needs a decision id (where the calibration is decided)")
        if not (e.get("role") or "").strip():
            problems.append(f"{label}: no role stated")
        if key not in live:
            problems.append(f"{label}: registered but not found in the live engine")
        elif _plain(live[key]) != _plain(e.get("value")):
            problems.append(f"{label}: registry {e.get('value')!r} != live {live[key]!r}")
    for key in sorted(live, key=str):
        if key not in seen:
            problems.append(f"{key[0]}.{key[1]}: live constant not registered (value {live[key]!r})")
    return not problems, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deck", default=DECK)
    ap.add_argument("--registry", default=REGISTRY)
    ap.add_argument("--json", help="write the check record here")
    a = ap.parse_args()
    reg = load_registry(a.registry)
    live = read_live(os.path.abspath(a.deck))
    ok, problems = check(reg, live)
    commit = deck_commit(os.path.abspath(a.deck))
    counts = {}
    for e in reg["constants"]:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    rec = {"verdict": "PASS" if ok else "FAIL", "engine_commit": commit,
           "registered": len(reg["constants"]), "live": len(live), "by_status": counts,
           "uncalibrated": [f"{e['module']}.{e['name']}" for e in reg["constants"] if e["status"] == "uncalibrated"],
           "declared_band": [f"{e['module']}.{e['name']}" for e in reg["constants"] if e["status"] == "declared_band"],
           "problems": problems}
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=1)
            f.write("\n")
    if ok:
        print(f"CONSTANTS CHECK: PASS — {len(reg['constants'])} registered = {len(live)} live on deck {commit}; "
              + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    else:
        print("CONSTANTS CHECK: FAIL")
        for p in problems:
            print("  " + p)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

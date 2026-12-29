"""The daily fact check (scripts/fact_check.py) run over every saved morning, each on its own files: the season pool, the Board's
file and the rosters as that morning's run committed them, the team changes known that day, the box scores before it and ESPN's
injury feed. No correction of 2026-12-29 is applied, so it shows whom the check would have named and from when.

    python3 report/after-reports/notes-clubs-2026-12-29/replay.py <checkout of season/daily with its history> [ref]
Writes replay.json beside this file and prints a summary."""
import collections
import csv
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(KIT, "scripts"))
import fact_check as FC  # noqa: E402
import season_lines as SL  # noqa: E402
import team_updates as TU  # noqa: E402

ROOT, REF = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "HEAD"
git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, check=True).stdout
WINDOWS = [{}, dict(PLAYED_DAYS=3), dict(PLAYED_DAYS=5), dict(PLAYED_DAYS=10), dict(PLAYED_DAYS=14), dict(IDLE_DAYS=21), dict(IDLE_DAYS=25),
           dict(IDLE_DAYS=40), dict(IDLE_CLUB_GAMES=6), dict(IDLE_CLUB_GAMES=8), dict(IDLE_CLUB_GAMES=12)]


def mornings():
    """{date: commit} of the morning run that first saved each day's season lines."""
    out, commit = {}, None
    for line in git("log", REF, "--reverse", "--diff-filter=A", "--format=@%h", "--name-only", "--", "data/season/").splitlines():
        if line.startswith("@"):
            commit = line[1:]
        elif os.path.basename(line).startswith("season_lines_"):
            out.setdefault(os.path.basename(line)[13:23], commit)
    return out


def inputs():
    acts, led, out = SL.load_actuals(os.path.join(ROOT, "data", "actuals")), TU.read(os.path.join(ROOT, "data", "team_changes.jsonl")), {}
    for date, commit in sorted(mornings().items()):
        show = lambda p: git("show", f"{commit}:{p}")
        rows = lambda p: list(csv.DictReader(io.StringIO(show(p))))
        state = json.loads(show("data/league_state.json"))
        out[date] = dict(pool=rows("data/season/pool_season.csv"), board=rows("data/season/projections_season.csv"), records=acts,
                         standing=TU.standing([r for r in led if r["date"] <= date]),
                         rosters={p["player"]: t["name"] for t in state["teams"] for p in (t.get("players") or []) + (t.get("unpooled") or [])})
    return out


def feed(date, back=True):
    """The names on ESPN's injury feed as the check reads it; back=False reads the day's own file alone."""
    status = os.path.join(ROOT, "data", "status")
    if back:
        return FC.injured(status, date)
    path = os.path.join(status, f"espn_injuries_{date}.json")
    return [r["player"] for r in json.load(open(path, encoding="utf-8"))["rows"]] if os.path.exists(path) else None


def run(days, back=True, **windows):
    keep = {k: getattr(FC, k) for k in ("PLAYED_DAYS", "IDLE_DAYS", "IDLE_CLUB_GAMES")}
    for k, v in windows.items():
        setattr(FC, k, v)
    try:
        got = {d: FC.build(d, listed=feed(d, back), **x) for d, x in days.items()}
    finally:
        for k, v in keep.items():
            setattr(FC, k, v)
    names = {}
    for kind in ("notes", "clubs", "idle"):
        by = collections.OrderedDict()
        for d, r in got.items():
            for x in r[kind] or []:
                by.setdefault(x["player"], []).append(d)
        names[kind] = {n: dict(first=v[0], last=v[-1], mornings=len(v)) for n, v in by.items()}
    return names, got


days = inputs(); built, got = run(days)
rec = dict(what="names the daily fact check would have given, by morning; first / last morning and how many", mornings=len(days),
           first=min(days), last=max(days), feed_missing=[d for d, r in got.items() if r["idle"] is None], windows=got[max(days)]["windows"],
           named=built, other_windows=[])
brief = lambda k: {p: [x["first"], x["mornings"]] for p, x in k.items()}
rec["feed_of_the_day_alone"] = dict(what="the idle check when a player just off ESPN's feed counts as gone", idle=brief(run(days, back=False)[0]["idle"]))
for w in WINDOWS[1:]:
    n, _ = run(days, **w)
    rec["other_windows"].append(dict(windows=w, **{k: brief(n[k]) for k in (("notes",) if "PLAYED_DAYS" in w else ("idle",))}))
with open(os.path.join(HERE, "replay.json"), "w", encoding="utf-8") as f:
    json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
print(f"REPLAY: {rec['mornings']} mornings {rec['first']} to {rec['last']}; injury feed missing on {rec['feed_missing'] or 'none'}")
for k, v in built.items():
    print(k, len(v), {n: (x["first"][5:], x["mornings"]) for n, x in v.items()})

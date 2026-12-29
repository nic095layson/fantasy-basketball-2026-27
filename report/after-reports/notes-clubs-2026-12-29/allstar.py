"""The All-Star games in the season lines, before and after the fix of D-ASG-1 (owner 2026-12-29): ESPN files them as regular
season. (1) Every game ESPN files as regular season in 2025-26 and in this season's schedule through February, and the six
All-Star Sundays since 2021: which type scripts/box_pull.py gives it. (2) The box scores of 2026-02-15, pulled with
scripts/box_pull.py and put into this season as the day 2026-12-29: how scripts/season_lines.py moves the points forecasts for
2026-12-30, with the games typed as ESPN files them (before) and as the pull types them now (after).

    DECK_REPO=<deck> python3 report/after-reports/notes-clubs-2026-12-29/allstar.py <season/daily 7e6dc13 with this branch merged>
Writes allstar.json beside this file."""
import collections
import csv
import datetime
import glob
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.request

OUT, ROOT = os.path.dirname(os.path.abspath(__file__)), os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import box_pull as BP  # noqa: E402

SUNDAYS = ("20210307", "20220220", "20230219", "20240218", "20250216", "20260215")
MONTHS = {"2025-26": ("202510", "202511", "202512", "202601", "202602", "202603", "202604"),
          "2026-27 through February": ("202610", "202611", "202612", "202701", "202702")}
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"); pages = {}


def board(ymd):
    url = BP.ESPN_SB.format(ymd=ymd) + "&limit=1000"; raw = urllib.request.urlopen(url, timeout=60).read()
    pages[ymd] = dict(url=url, sha256=hashlib.sha256(raw).hexdigest()); return json.loads(raw)["events"]


def typed(events):
    """{what the pull calls it: games} for the games ESPN files as regular season."""
    return dict(collections.Counter(str(BP._season_type(e)) for e in events if (e.get("season") or {}).get("type") == 2))


stars = {f"{d[:4]}-{d[4:6]}-{d[6:]}": typed(board(d)) for d in SUNDAYS}
seasons = {s: typed({e["id"]: e for m in months for e in board(m)}.values()) for s, months in MONTHS.items()}
tmp = tempfile.mkdtemp(); run = lambda *a: subprocess.run([sys.executable, "-W", "ignore", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout
pulled = os.path.join(tmp, "pull.json"); said = [ln.split("; written")[0] for ln in run("scripts/box_pull.py", "--date", "2026-02-15", "--out", pulled).splitlines()]
with open(pulled, encoding="utf-8") as f:
    day = json.load(f)
lines = {}
for name in ("without", "before", "after"):
    acts, out = os.path.join(tmp, "acts_" + name), os.path.join(tmp, "out_" + name); os.mkdir(acts); os.mkdir(out)
    for f in glob.glob(os.path.join(ROOT, "data", "actuals", "*.json")):
        os.symlink(f, os.path.join(acts, os.path.basename(f)))
    if name != "without":
        games = [dict(g, season_type=2) if name == "before" else g for g in day["games"]]
        with open(os.path.join(acts, "2026-12-29.json"), "w", encoding="utf-8") as g:
            json.dump(dict(day, date="2026-12-29", games=games), g)
    run("scripts/season_lines.py", "--date", "2026-12-30", "--actuals", acts, "--out", out)
    with open(os.path.join(out, "pool_season.csv"), encoding="utf-8") as f:
        lines[name] = {r["player"]: r for r in csv.DictReader(f)}
base = lines["without"]; pts = {n: {p: float(r["pts"]) for p, r in lines[n].items()} for n in lines}
moved = lambda n: sorted((round(pts[n][p] / x - 1, 3), p, x, pts[n][p]) for p, x in pts["without"].items() if pts[n][p] != x)
m, a = moved("before"), moved("after")
rec = dict(what=__doc__.split("\n\n")[0], fetched=now, pages=pages, all_star_sundays=stars, all_games_filed_as_regular_season=seasons,
           box_pull_of_2026_02_15=said, game_types_saved=sorted({str(g["season_type"]) for g in day["games"]}),
           before=dict(players_moved=len(m), mean_change_in_points=round(sum(x[0] for x in m) / len(m), 3),
                       points_a_game=[dict(player=p, without=x, with_all_star=y, change=c) for c, p, x, y in m]),
           after=dict(players_moved=len(a), rows_that_differ_in_any_column=sum(lines["after"][p] != r for p, r in base.items()), rows=len(base)))
with open(os.path.join(OUT, "allstar.json"), "w", encoding="utf-8") as f:
    json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
print("\n".join(said)); print("All-Star Sundays", stars); print("seasons", seasons)
print("before:", len(m), "players' points move,", rec["before"]["mean_change_in_points"], "on average;", [x for x in m if x[1] in ("Kevin Durant", "Kawhi Leonard")])
print("after:", rec["after"])

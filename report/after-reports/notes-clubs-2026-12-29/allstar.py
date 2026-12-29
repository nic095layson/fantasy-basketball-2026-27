"""What the All-Star games would do to the season lines (found 2026-12-29, not fixed): ESPN types them 2, regular season. Reads
ESPN's scoreboards of the last three, pulls the box scores of 2026-02-15 with scripts/box_pull.py, puts them into this season
as the day 2026-12-29 and runs scripts/season_lines.py for 2026-12-30 with and without that day.

    DECK_REPO=<deck> python3 report/after-reports/notes-clubs-2026-12-29/allstar.py <season/daily 7020b22 with this branch merged>
Writes allstar.json beside this file."""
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

now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"); boards, tmp = [], tempfile.mkdtemp()
for day in ("2024-02-18", "2025-02-16", "2026-02-15"):
    url = BP.ESPN_SB.format(ymd=day.replace("-", "")); raw = urllib.request.urlopen(url, timeout=30).read()
    boards.append(dict(day=day, url=url, fetched=now, sha256=hashlib.sha256(raw).hexdigest(),
                       games=[[e["name"], e["away"], e["home"], "season_type " + str(e["season_type"])] for e in BP.espn_events(json.loads(raw))]))
run = lambda *a: subprocess.run([sys.executable, "-W", "ignore", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout
pulled = os.path.join(tmp, "pull.json"); said = run("scripts/box_pull.py", "--date", "2026-02-15", "--out", pulled).splitlines()[0].split("; written")[0]
lines = {}
for name in ("without", "with"):
    acts, out = os.path.join(tmp, "acts_" + name), os.path.join(tmp, "out_" + name); os.mkdir(acts); os.mkdir(out)
    for f in glob.glob(os.path.join(ROOT, "data", "actuals", "*.json")):
        os.symlink(f, os.path.join(acts, os.path.basename(f)))
    if name == "with":
        with open(pulled, encoding="utf-8") as f, open(os.path.join(acts, "2026-12-29.json"), "w", encoding="utf-8") as g:
            json.dump(dict(json.load(f), date="2026-12-29"), g)
    run("scripts/season_lines.py", "--date", "2026-12-30", "--actuals", acts, "--out", out)
    with open(os.path.join(out, "pool_season.csv"), encoding="utf-8") as f:
        lines[name] = {r["player"]: float(r["pts"]) for r in csv.DictReader(f)}
a, b = lines["without"], lines["with"]; moved = sorted((round(b[n] / a[n] - 1, 3), n, a[n], b[n]) for n in a if a[n] != b[n])
rec = dict(what=__doc__.split("\n\n")[0], scoreboards=boards, box_pull=said, players_moved=len(moved),
           mean_change_in_points=round(sum(m[0] for m in moved) / len(moved), 3), points_a_game=[dict(player=n, without=x, with_all_star=y, change=c) for c, n, x, y in moved])
with open(os.path.join(OUT, "allstar.json"), "w", encoding="utf-8") as f:
    json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
print(said); print(len(moved), "players' points move,", rec["mean_change_in_points"], "on average;", [m for m in moved if m[1] in ("Kevin Durant", "Kawhi Leonard")])

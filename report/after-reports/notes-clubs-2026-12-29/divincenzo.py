"""Donte DiVincenzo on the pickup list of Monday's full set, by the minutes he plays: the 2026-12-29 morning's rosters and status
files, his season line at N minutes a game (his October line is for 30.4) and, first, his line as the tool has it.

    DECK_REPO=<deck at c7d6143> python3 divincenzo.py <season/daily 7020b22 with this branch merged and season_lines.py run for 2026-12-29>
Writes divincenzo.json beside this file. Category wins a week, held all season; no simulator."""
import csv
import json
import os
import sys
import tempfile

OUT, ROOT, DAY, WHO, OCTOBER = os.path.dirname(os.path.abspath(__file__)), os.path.abspath(sys.argv[1]), "2026-12-29", "Donte DiVincenzo", 30.4
COUNTS = ("fga", "fta", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")
os.chdir(ROOT); sys.path.insert(0, os.path.join(ROOT, "scripts"))
rows = lambda f: list(csv.DictReader(open(os.path.join(ROOT, "data", "season", f), encoding="utf-8")))
blend = next(r for r in rows("pool_season_blend.csv") if r["player"] == WHO)
rec = []
for minutes in (None, 22.5, 25.0, 27.0, 28.5, 30.4):
    pool = rows("pool_season.csv")
    if minutes:
        next(r for r in pool if r["player"] == WHO).update({c: f"{float(blend[c]) * minutes / OCTOBER:.2f}" for c in COUNTS})
    os.environ["SEASON_POOL"] = os.path.join(tempfile.mkdtemp(), "pool.csv")
    with open(os.environ["SEASON_POOL"], "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pool[0]), lineterminator="\n"); w.writeheader(); w.writerows(pool)
    import co_gm as CG
    import daily_brief as DB
    state = json.load(open(CG.STATE, encoding="utf-8")); P, by = CG.load_pool(); y, e = DB.status_inputs(DAY)
    st = CG.fa_status(P, y, e, date=DAY, history=CG.espn_history(DAY)); fa, _ = CG.free_agents(P, state, st)
    base, pairs = CG.waiver_pairs(CG.rosters(state, by), fa); best = {}
    for x in pairs:
        best.setdefault(x["add"], (x["drop"], round(x["d_ecw"], 3)))
    order = list(best)
    rec.append(dict(minutes=minutes or "as the tool has him", categories_a_week=best[WHO][1], drop=best[WHO][0], place=order.index(WHO) + 1,
                    first_five=[[n, *best[n]] for n in order[:5]]))
    print(rec[-1])
with open(os.path.join(OUT, "divincenzo.json"), "w", encoding="utf-8") as f:
    json.dump(dict(what=__doc__.split("\n\n")[0], day=DAY, deck=os.environ.get("DECK_REPO", "").rsplit("/", 1)[-1], rows=rec), f, indent=1, ensure_ascii=False); f.write("\n")

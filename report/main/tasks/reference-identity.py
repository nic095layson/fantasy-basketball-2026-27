import json, sys, os
sys.path.insert(0, "scripts")
import co_gm as CG
arena = CG.arena
P, by = CG.load_pool()
state = json.load(open("data/league_state.json"))
OWN = 10
ros = CG.rosters(state, by)
cv = arena.SEASON_CV
CATS = CG.CATS
live = arena.TEAM_WEEK_SHOCK
def pcats(mine, opps, shock):
    return {c: sum(CG._pcat(mine, o, c, shock) for o in opps) / len(opps) for c in CATS}
def p5(mine, opps, shock):
    tot = 0
    for o in opps:
        dist = [1.0]
        for c in CATS:
            p = CG._pcat(mine, o, c, shock); nd = [0.0]*(len(dist)+1)
            for k, q in enumerate(dist): nd[k] += q*(1-p); nd[k+1] += q*p
            dist = nd
        tot += sum(dist[5:])
    return tot/len(opps)
def ranks(mine, opps):
    r = {}
    for c in CATS:
        vals = [o[0][c] for o in opps] + [mine[0][c]]
        rev = c != "TO"
        r[c] = sorted(vals, reverse=rev).index(mine[0][c]) + 1
    return r
opps = [arena.team_week_model(r, cv) for s, r in ros.items() if s != OWN]
own_t = [t for t in state["teams"] if t["seat"] == OWN][0]
full = CG.team_roster(own_t, by, include_il=True)
def without(names): return [p for p in full if p["player"] not in names]
sc = {"now (Haliburton, Kawhi on IL)": ros[OWN],
      "after return, drop Washington + Williams": without({"PJ Washington", "Ziaire Williams"}),
      "after return, drop Washington + Spencer": without({"PJ Washington", "Cam Spencer"})}
out = {"shock_live": live, "scen": {}}
for name, r in sc.items():
    m = arena.team_week_model(r, cv)
    out["scen"][name] = {"players": [p["player"] for p in r], "rank": ranks(m, opps),
        "p": {str(s): pcats(m, opps, s) for s in (0.0, live, 0.107)},
        "ecw": {str(s): sum(pcats(m, opps, s).values()) for s in (0.0, live, 0.107)},
        "p5": {str(s): p5(m, opps, s) for s in (0.0, live, 0.107)}}
# adds on the post-return roster A
A = sc["after return, drop Washington + Williams"]
mA = arena.team_week_model(A, cv); baseA = pcats(mA, opps, live)
adds = {}
for a in ["Julian Champagnie", "Alex Caruso", "Andrew Wiggins"]:
    if a not in by: adds[a] = "not in pool"; continue
    best = None
    for d in A:
        m = arena.team_week_model([x for x in A if x is not d] + [by[a]], cv)
        pc = pcats(m, opps, live); e = sum(pc.values()) - sum(baseA.values())
        if best is None or e > best[1]: best = (d["player"], e, {c: pc[c]-baseA[c] for c in CATS})
    adds[a] = {"drop": best[0], "d_ecw": best[1], "d_p": best[2]}
out["adds_on_A"] = adds
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("ok")

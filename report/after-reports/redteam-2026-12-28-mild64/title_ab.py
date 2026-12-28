"""The owner's title share and reach-the-final share on one morning's rosters, under one set of the simulator's
availability tiers [healthy, risk, mild] (none = the engine's live tiers), the brief's way: co_gm.run_league_sim, every
IL player absent. usage: title_ab.py <kit checkout holding the records> <seasons> <seed> [patch json]"""
import json
import os
import sys
import tempfile
root, seasons, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
patch = json.loads(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "live" else None
os.environ["SEASON_POOL"] = os.path.join(root, "data", "season", "pool_season.csv")
sys.path.insert(0, os.path.join(root, "scripts"))
import co_gm as CG  # noqa: E402
state = json.load(open(CG.STATE)); P, by = CG.load_pool(); ros = CG.rosters(state, by)
r = CG.run_league_sim(ros, seed, seasons, tempfile.mkdtemp(), patch=patch)
print(json.dumps(dict(patch=patch, seed=seed, seasons=seasons, teams={k: [t["champ"], t["final"], t["playoff"]] for k, t in r["teams"].items()})))

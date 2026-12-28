import sys, os, json, tempfile
root = sys.argv[1]; seasons = int(sys.argv[2]); patch = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
os.environ["SEASON_POOL"] = os.path.join(root, "data", "season", "pool_season.csv")
sys.path.insert(0, os.path.join(root, "scripts"))
import co_gm as CG
state = json.load(open(CG.STATE)); P, by = CG.load_pool(); ros = CG.rosters(state, by)
out = {}
for s in (2026, 2027):
    r = CG.run_league_sim(ros, s, seasons, tempfile.mkdtemp(), patch=patch)
    out[s] = r["teams"][str(CG.OWNER_SEAT)]["champ"]
print(json.dumps(dict(root=os.path.basename(root), patch=patch, by_seed=out, mean=round(sum(out.values())/2, 2))))

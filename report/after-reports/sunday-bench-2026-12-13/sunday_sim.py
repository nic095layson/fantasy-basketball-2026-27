import csv, itertools, sys, numpy as np
pool={r["player"]:r for r in csv.DictReader(open(sys.argv[1]))}
ME=dict(fgm=323,fga=646,ftm=121,fta=144,tpm=106,pts=873,reb=289,ast=229,stl=58,blk=25,tov=103)
OP=dict(fgm=275,fga=569,ftm=136,fta=163,tpm=86,pts=772,reb=247,ast=162,stl=48,blk=29,tov=104)
mine=["Derrick White","Tyrese Haliburton","Kevin Durant","John Collins","Neemias Queta"]
opp=["Jared McCain","Paul George","Victor Wembanyama"]
def sim(name,n,rng,disp,avail=1.0):
    r=pool[name]; f=lambda k: float(r[k])
    def cnt(mu):
        if disp<=0: return rng.poisson(mu,n)
        lam=rng.gamma(1/disp, mu*disp, n); return rng.poisson(lam)   # negative binomial, var = mu + disp*mu^2
    play=rng.random(n)<avail
    fga=cnt(f("fga")); fta=cnt(f("fta"))
    out=dict(fga=fga,fgm=rng.binomial(fga,f("fg_pct")),fta=fta,ftm=rng.binomial(fta,f("ft_pct")))
    for k,c in [("tpm","tpm"),("pts","pts"),("reb","reb"),("ast","ast"),("stl","stl"),("blk","blk"),("tov","tov")]: out[k]=cnt(f(c))
    return {k:v*play for k,v in out.items()}
def run(n,seed,disp,oppavail):
    rng=np.random.default_rng(seed)
    M={p:sim(p,n,rng,disp) for p in mine}
    O={p:sim(p,n,rng,disp,oppavail.get(p,1.0)) for p in opp}
    ot={k:OP[k]+sum(O[p][k] for p in opp) for k in OP}
    res=[]
    for mask in itertools.product([0,1],repeat=5):
        mt={k:ME[k]+sum(M[p][k] for p,b in zip(mine,mask) if b) for k in ME}
        w={}
        w["FG%"]=(mt["fgm"]/mt["fga"]>ot["fgm"]/ot["fga"]).mean()
        w["FT%"]=(mt["ftm"]/mt["fta"]>ot["ftm"]/ot["fta"]).mean()
        for c,k in [("3PTM","tpm"),("PTS","pts"),("REB","reb"),("AST","ast"),("ST","stl"),("BLK","blk")]:
            w[c]=(mt[k]>ot[k]).mean()+0.5*(mt[k]==ot[k]).mean()
        w["TO"]=(mt["tov"]<ot["tov"]).mean()+0.5*(mt["tov"]==ot["tov"]).mean()
        res.append((sum(w.values()),mask,w))
    return res
import json
cfg=dict(base=(0.0,{"Paul George":.5,"Victor Wembanyama":.5}),fat=(0.25,{"Paul George":.5,"Victor Wembanyama":.5}),
         opp_all_play=(0.0,{}),fat_all_play=(0.25,{}))
for name,(disp,av) in cfg.items():
    for seed in (1,2):
        res=sorted(run(40000,seed,disp,av),key=lambda x:-x[0])
        d={m:(e,w) for e,m,w in res}
        top=res[0]; allb=d[(0,0,0,0,0)]; alls=d[(1,1,1,1,1)]
        print(f"{name:13s} s{seed} best={''.join(map(str,top[1]))} {top[0]:.3f} | bench-all {allb[0]:.3f} | start-all {alls[0]:.3f}")
        if name=="base" and seed==1:
            for e,m,w in res[:6]+[(alls[0],(1,1,1,1,1),alls[1]),(allb[0],(0,0,0,0,0),allb[1])]:
                print("  ",''.join(map(str,m)),f"{e:.3f}"," ".join(f"{c}:{w[c]:.2f}" for c in ["FG%","FT%","BLK","TO"]))
            # single-player marginal from bench-all
            for i,p in enumerate(mine):
                m=[0]*5; m[i]=1; e,w=d[tuple(m)]
                print("   only",p,f"{e-allb[0]:+.3f}"," ".join(f"{c}:{w[c]:.2f}" for c in ["FG%","FT%","BLK","TO"]))
print("--- exactly two of the five start (bench holds 3) ---")
for name,(disp,av) in cfg.items():
    for seed in (1,2):
        res=run(40000,seed,disp,av); d={m:(e,w) for e,m,w in res}
        pairs=sorted([(e,m,w) for e,m,w in res if sum(m)==2],key=lambda x:-x[0])
        lab=lambda m:"+".join(p.split()[-1] for p,b in zip(mine,m) if b)
        print(f"{name:13s} s{seed} "+" | ".join(f"{lab(m)} {e:.3f}" for e,m,w in pairs[:4]))
        if name=="base" and seed==1:
            for e,m,w in pairs: print("   ",lab(m).ljust(20),f"{e:.3f}"," ".join(f"{c}:{w[c]:.2f}" for c in ["FG%","FT%","BLK","TO"]))

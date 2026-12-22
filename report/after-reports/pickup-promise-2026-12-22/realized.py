# did the kit's pickup estimates come true? every row of every day's "best adds this week" table, weeks 3-8, replayed on the real box scores and the real final score
import json,glob,collections,statistics as st,sys,random
sys.path.insert(0,"scripts"); import draft_check as DC
C=["FG%","FT%","3PTM","PTS","REB","AST","ST","BLK","TO"]; K={"3PTM":"tpm","PTS":"pts","REB":"reb","AST":"ast","ST":"stl","BLK":"blk","TO":"tov"}
KEY="478.l.36464.t.11"
# final makes/attempts for both teams, from Yahoo
fin={}
for f in sorted(glob.glob("data/source/flaim/pull_2026-??-??.json")):
    d=json.load(open(f)); 
    for w,m in (d.get("matchups") or {}).items():
        for x in m.get("matchups") or []:
            S={}
            for side in("home","away"):
                t=x[side]; S[t.get("teamKey") or t.get("team",{}).get("teamKey") or t.get("teamId")]={c["displayName"]:c["value"] for c in t.get("categories") or []}
            k=[z for z in S if str(z).endswith(".t.11") or str(z)=="11"]
            if k and all("FGM/A" in v for v in S.values()): o=[z for z in S if z!=k[0]][0]; fin[int(w)]=(f[-15:-5],S[k[0]],S[o])
wk={w:json.load(open(f"data/weeks/week_{w}.json"))["teams"] for w in range(1,9)}
def tot(v):
    a,b=v["FGM/A"].split("/"); c,d=v["FTM/A"].split("/"); return dict(fgm=float(a),fga=float(b),ftm=float(c),fta=float(d),**{k:float(v[n]) for n,k in K.items()})
box=collections.defaultdict(dict)
for f in glob.glob("data/actuals/20??-??-??.json"):
    d=json.load(open(f)); day=f[-15:-5]
    for p in d["players"]:
        if not p.get("dnp") and p.get("min"): box[DC.fold(p.get("pool_name") or p["name"])][day]=p
END={3:"2026-11-08",4:"2026-11-15",5:"2026-11-22",6:"2026-11-29",7:"2026-12-13",8:"2026-12-20"}
F=("fgm","fga","ftm","fta","tpm","pts","reb","ast","stl","blk","tov")
def score(a,b):
    s=0
    for c in C:
        x,y=(a["fgm"]/a["fga"],b["fgm"]/b["fga"]) if c=="FG%" else (a["ftm"]/a["fta"],b["ftm"]/b["fta"]) if c=="FT%" else (a[K[c]],b[K[c]])
        s+=.5 if abs(x-y)<1e-9 else 1.*((x>y)!=(c=="TO"))
    return s
rows=[]; chk={}
for w,e in END.items():
    if w not in fin: print("week",w,"no final makes/attempts"); continue
    me,op=tot(fin[w][1]),tot(fin[w][2]); base=score(me,op); y=[t for t in wk[w].values() if t["seat"]==10][0]["yahoo_score"]; chk[w]=(fin[w][0],base,y["wins"]+.5*y["ties"])
    for f in sorted(glob.glob("report/briefs/week_matchup_2026-*.json")):
        d=json.load(open(f))
        if d.get("week")!=w or f.endswith("_pm.json"): continue
        for i,q in enumerate(((d.get("pickups") or {}).get("this_week") or {}).get("rows") or []):
            a0=d["date"] if q.get("timing")=="same day" else None
            L=lambda n:[p for day,p in box[DC.fold(n)].items() if day<=e and (day>=a0 if a0 else day>d["date"])]
            add,drop=L(q["add"]),L(q["drop"]); add=add[:max(q["games"],0)] if len(add)>q["games"] else add
            t=dict(me)
            for z in F: t[z]+=sum(p.get(z) or 0 for p in add)-sum(p.get(z) or 0 for p in drop)
            if t["fga"]<=0 or t["fta"]<=0: continue
            rows.append((w,d["date"],i,q["d_exp"],score(t,op)-base,len(add),q["games"],len(drop)))
print("check, final score rebuilt = Yahoo's:",chk)
def show(nm,R):
    if not R: return
    W=sorted({r[0] for r in R}); m=lambda Q,i:st.mean(r[i] for r in Q)
    random.seed(4); B=[]
    for _ in range(2000):
        c=random.choices(W,k=len(W)); q=[r for w in c for r in BY[w] if r in S_]; B.append(m(q,4)) if q else 0
    B.sort(); print("%-26s n %4d | promised %+.2f | happened %+.2f (95%% %.2f to %.2f, by week) | games: promised %.1f played %.1f"%(nm,len(R),m(R,3),m(R,4),B[50],B[1949],m(R,6),m(R,5)),{w:round(m([r for r in R if r[0]==w],4),2) for w in W})
for nm,f in(("the day's top pickup",lambda r:r[2]==0),("top 5",lambda r:r[2]<5),("ranks 6-20",lambda r:5<=r[2]<20),("ranks 40+",lambda r:r[2]>=40)):
    R=[r for r in rows if f(r)]; S_=set(R); BY=collections.defaultdict(list); [BY[r[0]].append(r) for r in R]; show(nm,R)

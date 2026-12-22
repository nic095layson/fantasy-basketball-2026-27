# what would a Monday plan for the week's pickups have earned? all 12 teams, week w, only what was known Monday morning; scored on real box scores and real lineups
import os,sys,json,glob,math,collections,pickle,datetime as dt
S="/tmp/claude-0/s/173003010486/scratchpad/"; os.environ["DECK_REPO"]=S+"deckm"; w=int(sys.argv[1]); os.environ["SEASON_POOL"]=os.path.abspath(f"report/accuracy/lines_week{w}.csv")
sys.path.insert(0,"scripts"); import co_gm as CG, week_matchup as WM, manager_log as ML
C=["FG%","FT%","3PTM","PTS","REB","AST","ST","BLK","TO"]; K={"3PTM":"tpm","PTS":"pts","REB":"reb","AST":"ast","ST":"stl","BLK":"blk","TO":"tov"}
F=("fgm","fga","ftm","fta","tpm","pts","reb","ast","stl","blk","tov")
P,by=CG.load_pool(); D=pickle.load(open(S+(f"audit/wk{w}.pkl" if w!=8 else "audit/w8/wk8.pkl"),"rb")); state=json.load(open(f"report/accuracy/state_week{w}.json")); ws,we=D["win"]
days=[]; d=dt.date.fromisoformat(ws)
while d.isoformat()<=we: days.append(d.isoformat()); d+=dt.timedelta(1)
sched=WM._sched(CG.load_games(),days); pull=json.load(open(f"data/source/flaim/pull_{ws}.json"))
status,sf=WM._status("data/status",ws); avail={r["player"]:r["availability"] for r in status["rows"]}; avail[WM.RETURNS]={"today":ws,"players":WM._return_dates(sf,P)["players"]}
rostered={p["player"] for t in state["teams"] for p in t["players"]}|{u["player"] for t in state["teams"] for u in t.get("unpooled") or []}
fas=[f for f in WM.yahoo_free_agents(pull["free_agents"]["freeAgents"],P)[0] if f["player"] not in rostered and CG.hoops.availability(by[f["player"]])>0]
z=lambda n:sum(by[n]["z"][c] for c in CG.CATS); adj=lambda n:CG.hoops.adj_value(by[n],())
line={n:[WM.per_game(by[n])[k] for k in F] for n in by}; vadd=lambda a,b,m=1:[x+m*y for x,y in zip(a,b)]
def counted(rows,av):
    lu,_=CG.daily_lineup([dict(r,availability=av.get(r["player"],r.get("a",1.0))) for r in rows]); t=[0.]*11
    for _,n in lu: t=vadd(t,line[n],av.get(n,A_.get(n,1.0)))
    return t
A_={f["player"]:f["availability"] for f in fas}
FA=[dict(player=f["player"],team=f["team"],positions=f["positions"] or [x.strip() for x in by[f["player"]]["pos"].split(",")],value=z(f["player"]),a=f["availability"],wd=(f.get("waiver_date") or "")[:10]) for f in fas]
T={}
for t in state["teams"]:
    r=[dict(player=p["player"],team=p["yahoo_nba_team"],positions=p["positions"],value=z(p["player"])) for p in t["players"] if p["slot"]!="IL" and p["player"] in by]
    r+=[dict(player=u["player"],team=u.get("nba_team"),positions=u.get("positions") or [x.strip() for x in by[u["player"]]["pos"].split(",")],value=z(u["player"])) for u in t.get("unpooled") or [] if u.get("slot")!="IL" and u["player"] in by]
    T[t["seat"]]=r
rem={s:WM.remaining(r,sched,avail,by) for s,r in T.items()}
# real results
KS={}; seat={x["name"]:x["seat"] for x in json.load(open("data/league_state.json"))["teams"]}
for x in json.load(open("data/source/flaim/pull_2026-12-22.json"))["standings"]["standings"]: KS[x["teamKey"]]=seat[x["name"]]
fin={}
for f in sorted(glob.glob("data/source/flaim/pull_2026-??-??.json")):
    m=(json.load(open(f)).get("matchups") or {}).get(str(w)) or {}
    for q in m.get("matchups") or []:
        for sd in("home","away"):
            c={x["displayName"]:x["value"] for x in q[sd].get("categories") or []}
            if "/" in str(c.get("FGM/A","")): fin[KS[q[sd].get("teamKey") or q[sd].get("teamId")]]=c
def tot(v): a,b=v["FGM/A"].split("/"); c,d=v["FTM/A"].split("/"); return [float(x) for x in(a,b,c,d,v["3PTM"],v["PTS"],v["REB"],v["AST"],v["ST"],v["BLK"],v["TO"])]
real={s:tot(v) for s,v in fin.items()}
def cats(t): return [t[0]/t[1],t[2]/t[3]]+t[4:]
def score(a,b): return sum(.5 if abs(x-y)<1e-9 else float((x>y)!=(c=="TO")) for c,x,y in zip(C,cats(a),cats(b)))
box={}
for d in days:
    b={}
    for p in json.load(open(f"data/actuals/{d}.json"))["players"]:
        if not p.get("dnp") and p.get("min"):
            for n in {p["name"],p.get("pool_name") or p["name"]}: b[ML._fold(n)]=[float(p.get(k) or 0) for k in F]
    box[d]=b
lus={d:{KS[k]:v for k,v in ML.pinned_lineups(ML.PIN_DIR,d).items()} for d in days}
print("week",w,ws,we,"free agents usable",len(FA),"lineups pinned per day",[len(lus[d]) for d in days],"finals",len(real)); chk=[(s,round(score(real[s],real[D["A"][s][1]]),1)) for s in(10,)]; print("David's real score",chk)
phi=lambda x:math.exp(-x*x/2)/math.sqrt(2*math.pi); Phi=lambda x:.5*(1+math.erf(x/math.sqrt(2)))
from math import sqrt
infl=CG.arena.PCT_MIX_INFL
def side(s): r=rem[s]; t=[r["totals"][k] for k in F]; v=r["var"]; return t,[infl**2*v["fg_mk"]/t[1]**2,infl**2*v["ft_mk"]/t[3]**2]+[v[c] for c in C[2:]]
SD={s:side(s) for s in T}
def exp_c(a,b,va,vb): return sum(Phi((x-y)/sqrt(i+j)*(-1 if c=="TO" else 1)) for c,x,y,i,j in zip(C,cats(a),cats(b),va,vb))
def slopes(a,b,va,vb):
    g=[0.]*11
    for i,(c,x,y,p,q) in enumerate(zip(C,cats(a),cats(b),va,vb)):
        sd=sqrt(p+q); f=phi((x-y)/sd)/sd*(-1 if c=="TO" else 1)
        if i<2: g[2*i]+=f/a[2*i+1]; g[2*i+1]-=f*x/a[2*i+1]
        else: g[i+2]+=f
    return g
dot=lambda a,b:sum(x*y for x,y in zip(a,b)); AVD={d:WM.day_avail(avail,d) for d in days}

OUTD={}
for d in days:
    try:
        q=json.load(open(f"data/source/flaim/pull_{d}.json"))["free_agents"]["freeAgents"]; sc,ou,un,_=WM.yahoo_free_agents(q,P); import league_intake as LI
        res,_=LI.resolve([x["name"] for x in ou+un],P,{}); OUTD[d]={res[x["name"]] for x in ou+un if x["name"] in res}
    except Exception as e: OUTD[d]=set()
print("free agents tagged out by morning",[len(OUTD[d]) for d in days])
def dp(gg,i0,holder,used,Kmax,ban=()):
    # best plan from day i0 on, holder h now (None = the original man), used pickups so far
    V={(used,holder):(0.,())}
    for i in range(i0,len(days)):
        N=dict(V)
        for k in range(used+1,Kmax+1):
            pr=[(v,h) for (kk,_),(v,h) in V.items() if kk==k-1]
            if not pr: continue
            m=max(pr,key=lambda q:q[0])
            for x in gg:
                if x in ban or x==holder or any(x==q[1] for q in m[1]): continue
                if (k,x) not in N or N[k,x][0]<m[0]: N[k,x]=(m[0],m[1]+((i,x),))
        V={(k,x):(v+(gg[x][i] if x else 0.),h) for (k,x),(v,h) in N.items()}
    return max(V.values(),key=lambda q:q[0])
def FB(s,d):
    pl=[dict(r,availability=1.0) for r in T[s] if ML._fold(r["player"]) in box[d]]; lu,_=CG.daily_lineup(pl); on={n for _,n in lu}
    return dict(players=[dict(name=r["player"],position=",".join(r["positions"]),selectedPosition="X" if r["player"] in on else "BN") for r in pl])
out=[]
def settle(s,o,n1,G,h,a,va,b,vb,e0,base,tag):
    t=list(a); rt=list(real[s]); ps=pl=lost=0
    for i,d in enumerate(days):
        x=next((q[1] for q in reversed(h) if q[0]<=i),None)
        if x is None: continue
        t=vadd(t,G[x][d]); lu=lus[d].get(s) or FB(s,d)
        st=[p for p in lu["players"] if (p.get("selectedPosition") or "BN") not in ML.NOT_ACTIVE and ML._fold(p["name"]) in box[d]]; nm={ML._fold(p["name"]) for p in st}
        if ML._fold(n1) in nm: rt=vadd(rt,box[d][ML._fold(n1)],-1); lost+=1; st=[p for p in st if ML._fold(p["name"])!=ML._fold(n1)]
        xr=next(q for q in FA if q["player"]==x)
        if xr["team"] in sched[d] and (not xr["wd"] or xr["wd"]<=d): ps+=1
        fx=ML._fold(x)
        if fx in box[d] and fx not in nm and (not xr["wd"] or xr["wd"]<=d):
            if ML._best([{y.strip() for y in p["position"].split(",")} for p in st]+[set(xr["positions"])])==len(st)+1: rt=vadd(rt,box[d][fx]); pl+=1
    return dict(w=w,s=s,o=o,tag=tag,used=len(h),pred=exp_c(t,b,va,vb)-e0,got=score(rt,real[o])-base,ps=ps,pl=pl,lost=lost,real_opp=D["A"][s][1]==o,plan=[(days[i][5:],x) for i,x in h],drop=n1)
for s,R in T.items():
    low=sorted(R,key=lambda r:adj(r["player"]))[:3]; B0={d:counted([r for r in R if r["team"] in sched[d]],AVD[d]) for d in days}; OPT=[]
    for D1 in low:
        n1=D1["player"]; R1=[r for r in R if r["player"]!=n1]; BD={d:counted([r for r in R1 if r["team"] in sched[d]],AVD[d]) for d in days}; G={}
        for x in FA:
            G[x["player"]]={d:(vadd(counted([r for r in R1 if r["team"] in sched[d]]+[x],AVD[d]),B0[d],-1) if x["team"] in sched[d] and (not x["wd"] or x["wd"]<=d) else vadd(BD[d],B0[d],-1)) for d in days}
        OPT.append((n1,G,{d:vadd(BD[d],B0[d],-1) for d in days}))
    for o in T:
        if o==s: continue
        (a,va),(b,vb)=SD[s],SD[o]; g=slopes(a,b,va,vb); e0=exp_c(a,b,va,vb); base=score(real[s],real[o]); GG=[]
        for n1,G,L0 in OPT: GG.append((n1,G,{x:[dot(g,v[d]) for d in days] for x,v in G.items()},[dot(g,L0[d]) for d in days]))
        def tagged(gg,l0,i): return {x:([v[j] if (j<i or x not in OUTD[days[i]]) else l0[j] for j in range(len(days))]) for x,v in gg.items()}
        for M in(1,2,3,4):
            best=max(((dp(gg,0,None,0,M),n1,G) for n1,G,gg,l0 in GG),key=lambda q:q[0][0]); (v,h),n1,G=best; out.append(settle(s,o,n1,G,h,a,va,b,vb,e0,base,"monday%d"%M))
        # greedy each morning, one spot; the first swap picks the man to drop
        for th in(.05,.10,.15):
            h=();cur=None;pick=None
            for i in range(len(days)):
                if len(h)>=4: break
                c=[]
                for q in (GG if pick is None else [pick]):
                    n1,G,gg,l0=q; tg=tagged(gg,l0,i); now=sum(tg[cur][i:]) if cur else 0.
                    x=max((x for x in tg if x!=cur and all(x!=y for _,y in h)),key=lambda x:sum(tg[x][i:])); c.append((sum(tg[x][i:])-now,x,q))
                m=max(c,key=lambda q:q[0])
                if m[0]>=th: cur=m[1]; h=h+((i,cur),); pick=m[2]
            if h: out.append(settle(s,o,pick[0],pick[1],h,a,va,b,vb,e0,base,"greedy%.2f"%th))
            else: out.append(dict(w=w,s=s,o=o,tag="greedy%.2f"%th,used=0,pred=0,got=0,ps=0,pl=0,lost=0,real_opp=D["A"][s][1]==o,plan=[],drop=None))
        # the plan re-made every morning with that morning's tags
        h=();cur=None;pick=None
        for i in range(len(days)):
            if len(h)>=4: break
            c=[]
            for q in (GG if pick is None else [pick]):
                n1,G,gg,l0=q; tg=tagged(gg,l0,i); c.append((dp(tg,i,cur,len(h),4,tuple(y for _,y in h)),q))
            (v,hh),q=max(c,key=lambda z:z[0][0])
            if hh and hh[0][0]==i: cur=hh[0][1]; h=h+((i,cur),); pick=q
        if h: out.append(settle(s,o,pick[0],pick[1],h,a,va,b,vb,e0,base,"daily"))
        else: out.append(dict(w=w,s=s,o=o,tag="daily",used=0,pred=0,got=0,ps=0,pl=0,lost=0,real_opp=D["A"][s][1]==o,plan=[],drop=None))
pickle.dump(out,open(S+f"audit/plan7_{w}.pkl","wb"))
import statistics as sst
for M in dict.fromkeys(r["tag"] for r in out):
    q=[r for r in out if r["tag"]==M]; print("%-11s used %.1f | promised %+.2f | got %+.3f | scheduled %.1f, started %.1f, dropped man's starts lost %.1f"%((M,)+tuple(sst.mean(r[k] for r in q) for k in("used","pred","got","ps","pl","lost"))))

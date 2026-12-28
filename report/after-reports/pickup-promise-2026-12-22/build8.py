# cache per-week team models and actual lines, weeks 1..8 -> pickle
import os,sys,json,pickle
S="/tmp/claude-0/s/173003010486/scratchpad/"; os.environ["DECK_REPO"]=S+"deckm"; sys.path.insert(0,"scripts")
w=int(sys.argv[1]); os.environ["SEASON_POOL"]='/tmp/claude-0/s/173003010486/scratchpad/audit/w8/lines.csv'
import co_gm as CG, real_games as RG, weekly_preview as WP, week_matchup as WM
P,by=CG.load_pool(); st=json.load(open('/tmp/claude-0/s/173003010486/scratchpad/audit/w8/state.json'))
R={t["seat"]:CG.team_roster(t,by,strict=False) for t in st["teams"]}
g=RG.week_games(w); cv=CG.arena.SEASON_CV
sf=os.path.join("data","status",f"status_{st.get('as_of')}.json")
try: outs,inj=WP.week_outs(st,set(R),w,P)
except Exception as e: outs,inj={},repr(e)[:80]
A={}
d=json.load(open(f"data/weeks/week_{w}.json"))["teams"]
for t,x in d.items(): A[x["seat"]]=(x["line"],d[x["opponent"]]["seat"])
mod={s:RG.team_week_model_games(r,cv,g,by_player=outs) for s,r in R.items()}
mod0={s:RG.team_week_model_games(r,cv,g) for s,r in R.items()}
rost={s:[dict(player=p["player"],team=p["team"],a=CG.arena.weekly_availability(p),n=outs.get(p["player"],g.get(p["team"],3.5)),**{k:p[k] for k in("fg_pct","fga","ft_pct","fta","tpm","pts","reb","ast","stl","blk","tov")}) for p in r] for s,r in R.items()}
lw={s:[CG.arena.daily_fill_weights(r).get(id(p),1.0) for p in r] for s,r in R.items()}
pickle.dump(dict(w=w,mod=mod,mod0=mod0,A=A,rost=rost,lw=lw,outs=outs,inj=inj,win=RG.week_window(w),asof=st.get("as_of"),shock=CG.arena.TEAM_WEEK_SHOCK),open(S+f"audit/w8/wk8.pkl","wb"))
print(w,"seats",len(mod),"outs",len(outs),inj,st.get("as_of"),RG.week_window(w))

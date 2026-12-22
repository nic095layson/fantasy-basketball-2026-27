import pickle,statistics as st,math
S="/tmp/claude-0/s/173003010486/scratchpad/audit/"
W={2:"plan7_2",3:"plan5_3",4:"plan5_4",5:"plan5_5",6:"plan5_6",8:"plan7_8"}; O={w:pickle.load(open(S+f+".pkl","rb")) for w,f in W.items()}
a4=[(r["tag"],r["s"],r["o"],r["got"]) for r in pickle.load(open(S+"plan7_4.pkl","rb"))]; b4=[(r["tag"],r["s"],r["o"],r["got"]) for r in O[4]]; print("week 4 re-run identical:",a4==b4)
def wk(t,f="got",seat=None): return [st.mean(r[f] for r in O[w] if r["tag"]==t and (seat is None or r["s"]==seat)) for w in W]
def ci(x): m,s=st.mean(x),st.stdev(x)/math.sqrt(len(x)); return "%+.2f (95%% %+.2f to %+.2f, six weeks as six results)"%(m,m-2.571*s,m+2.571*s)
for t in("monday1","monday2","monday3","monday4","greedy0.05","greedy0.10","greedy0.15","daily"):
    print("%-11s"%t,"got",ci(wk(t)),"| promised %+.2f, ratio %.2f | pickups %.1f, net starts %+.1f, games scheduled %.1f started %.1f"%(st.mean(wk(t,"pred")),st.mean(wk(t))/st.mean(wk(t,"pred")),st.mean(wk(t,"used")),st.mean(wk(t,"pl"))-st.mean(wk(t,"lost")),st.mean(wk(t,"ps")),st.mean(wk(t,"pl"))),[round(x,2) for x in wk(t)])
for a,b in(("daily","greedy0.05"),("daily","greedy0.10"),("daily","greedy0.15"),("daily","monday1"),("greedy0.10","monday1")): print(a,"-",b,ci([x-y for x,y in zip(wk(a),wk(b))]))
print("David only, against all 11:",{t:[round(x,2) for x in wk(t,seat=10)] for t in("monday1","greedy0.10","daily")},{t:round(st.mean(wk(t,seat=10)),2) for t in("monday1","greedy0.10","daily")})
print("David, his real opponent each week:",{t:[r["got"] for w in W for r in O[w] if r["tag"]==t and r["s"]==10 and r["real_opp"]] for t in("monday1","greedy0.10","daily")})
import collections
for w in W:
    c=collections.Counter(x for r in O[w] if r["tag"]=="daily" for _,x in r["plan"]); print("week",w,"distinct free agents used",len(c),c.most_common(6))

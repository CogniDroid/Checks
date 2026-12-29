# Refers to: Before and Together: Execution Order in Stellar Resolution, section 3 (the tables this cell
# made).
# Kept verbatim from a recorded notebook cell (cell 235 of the session export, 27 Dec 2026).
# NOT standalone: it uses names that earlier cells left in memory. Kept so that the file it
# made (settled_loop_cases (now results/settled_loop_cases.json)) has its code beside it. Paths are as they were then ('.cache/' = results/).

import time, pickle
def self_comp(A,M,B):
    objs=[[r for st in X for r in st if r[0]] for X in (A,M,B)]
    for i in range(3):
        own=objs[i]; others=[q for k in range(3) if k!=i for q in objs[k]]
        for r in own:
            if any(matchable(r,q) for q in own) and any(matchable(r,q) for q in others): return True
    return False
def two_partners(A,M,B):
    allr=[r for X in (A,M,B) for st in X for r in st if r[0]]
    return any(sum(matchable(r,q) for q in allr)>=2 for r in allr)
rng=random.Random(20261225); T=collections.Counter(); t0=time.time(); stored=[]
for n in range(1500):
    A,M,B=rand_star(rng),rand_star(rng),rand_star(rng)
    signal.alarm(3)
    try:
        j,tj,_=run([A,M,B],4); l,tl,_=stage([A,M],B,4); r,tr,_=stage([M,B],A,4); signal.alarm(0)
    except TO: continue
    if not (tj or tl or tr): continue
    try:
        hist=[]
        for k in (4,5,6):
            signal.alarm(10)
            j,_,fj=run([A,M,B],k); s1,_,_=run([A,M],k); s2,_,_=run([M,B],k)
            l,_,fl=stage([A,M],B,k); r,_,fr=stage([M,B],A,k); signal.alarm(0)
            hist.append((frozenset(j),frozenset(s1),frozenset(s2),frozenset(l),frozenset(r),fj+fl+fr))
    except TO: T['too slow']+=1; continue
    if not (hist[0][:5]==hist[1][:5]==hist[2][:5]): T['does not settle']+=1; continue
    j,s1,s2,l,r,f=hist[2]
    cc=competition(A,M,B); sc=self_comp(A,M,B); tp=two_partners(A,M,B)
    kind=("across" if cc else ("with own copies only" if sc else ("other ray with two partners" if tp else "none")))
    key=(kind,"clash" if f else "no clash","plain same" if j==l==r else "plain differs","verdict same" if closed(j)==closed(l)==closed(r) else "verdict differs")
    T[key]+=1; stored.append((A,M,B,key))
pickle.dump(stored,open(os.path.join(os.environ.get("CS_WORKDIR","."),".cache","settled_loop_cases.pkl"),"wb"))
print(f"{time.time()-t0:.0f}s")
for k,v in sorted(T.items(),key=lambda x:str(x[0])): print(v,k)

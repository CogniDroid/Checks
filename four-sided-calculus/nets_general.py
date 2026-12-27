# Refers to: Four-Sided Calculus: First Draft, section 6 (weighted nets).

# General weighted-net checker for the four-sided calculus: formulas as trees, any number of connectives.
# Saved 22 Dec 2026. A formula: ('a', letter) or (conn, left, right), conn in 't','o','p','q'; a sequent: list of (tree, side).
import itertools
KIND = {'t':'aaoo','o':'aooa','p':'ooaa','q':'oaao'}
def flatten(seq):
    atoms=[]; conns=[]   # atoms: (letter, side, node id); conns: (kind, node id, child ids)
    nid=[0]
    def walk(T,s):
        me=nid[0]; nid[0]+=1
        if T[0]=='a': atoms.append((T[1],s,me)); return me
        l=walk(T[1],s); r=walk(T[2],s)
        conns.append((KIND[T[0]][s],me,l,r)); return me
    for T,s in seq: walk(T,s)
    return atoms,conns,nid[0]
def matchings(idx):
    if not idx: yield []; return
    a=idx[0]
    for j in range(1,len(idx)):
        for rest in matchings(idx[1:j]+idx[j+1:]): yield [(a,idx[j])]+rest
def good_nets(seq):
    atoms,conns,V=flatten(seq)
    by={}
    for i,(L,s,n) in enumerate(atoms): by.setdefault(L,[]).append(i)
    if any(len(v)%2 for v in by.values()): return
    ors=[c for c in conns if c[0]=='o']; ands=[c for c in conns if c[0]=='a']
    n=len(atoms)//2
    if len(ands)!=n-1: return
    for combo in itertools.product(*[list(matchings(v)) for v in by.values()]):
        P=[p for part in combo for p in part]
        if any(atoms[a][1]==atoms[b][1] for a,b in P): continue      # own-side chain: weight 0
        ok=True
        for choice in itertools.product((1,2),repeat=len(ors)):
            par=list(range(V))
            def f(x):
                while par[x]!=x: par[x]=par[par[x]]; x=par[x]
                return x
            E=[(atoms[a][2],atoms[b][2]) for a,b in P]
            for k,m,l,r in ands: E+=[(m,l),(m,r)]
            for (k,m,l,r),c in zip(ors,choice): E.append((m,l if c==1 else r))
            for x,y in E:
                rx,ry=f(x),f(y)
                if rx==ry: ok=False; break
                par[rx]=ry
            if not ok or len({f(x) for x in range(V)})!=1: ok=False; break
        if ok: yield [(atoms[a][1],atoms[b][1]) for a,b in P]
def neighbour_profile(seq):
    from collections import Counter
    N=Counter()
    for sides in good_nets(seq): N[sum(1 for x,y in sides if (y-x)%2)]+=1
    return N

# Refers to: Four-Sided Calculus: First Draft, section 6 (weighted nets).

# Weighted nets on the four sides (Four-Sided Calculus, section 6). Saved 21 Dec 2026.
import itertools, random
KIND = {'t':'aaoo','o':'aooa','p':'ooaa','q':'oaao'}   # a = "and", o = "or", sides 0..3
NAME = {'t':'⊗','o':'⊙','p':'⅋','q':'⊙′'}
# Gaussian integers as (re, im); polynomials in lambda as tuple of Gaussians, index = power
def gmul(a,b): return (a[0]*b[0]-a[1]*b[1], a[0]*b[1]+a[1]*b[0])
def gadd(a,b): return (a[0]+b[0], a[1]+b[1])
ZERO=(0,0)
def padd(P,Q):
    n=max(len(P),len(Q)); P=P+(ZERO,)*(n-len(P)); Q=Q+(ZERO,)*(n-len(Q))
    return tuple(gadd(a,b) for a,b in zip(P,Q))
def pmul(P,Q):
    R=[ZERO]*(len(P)+len(Q)-1)
    for i,a in enumerate(P):
        if a==ZERO: continue
        for j,b in enumerate(Q):
            if b!=ZERO: R[i+j]=gadd(R[i+j],gmul(a,b))
    return tuple(R)
def piszero(P): return all(c==ZERO for c in P)
def chain_polys(c1,c2,c3,K=4):
    # S_k(r): total weight of chains of k links with residue r = Delta+2 (mod 4)
    S=[{r:(1,0) if r==0 else ZERO for r in range(4)}]
    for k in range(K):
        prev=S[-1]
        S.append({r: gadd(gadd(gmul(c1,prev[(r+1)%4]), gmul(c2,prev[r])), gmul(c3,prev[(r+3)%4])) for r in range(4)})
    # chain from side s to side s+Delta: sum_k lambda^k S_k(Delta+2), k>=1
    return {d: tuple([ZERO]+[S[k][(d+2)%4] for k in range(1,K+1)]) for d in range(4)}
def occurrences(seq):
    # seq: list of (conn, atomL, atomR, side); occurrence = (formula index, position, atom, side)
    return [(f,pos,(L,R)[pos],s) for f,(c,L,R,s) in enumerate(seq) for pos in (0,1)]
def matchings(idx):
    if not idx: yield []; return
    a=idx[0]
    for j in range(1,len(idx)):
        for rest in matchings(idx[1:j]+idx[j+1:]): yield [(a,idx[j])]+rest
def pairings(occ):
    byatom={}
    for i,o in enumerate(occ): byatom.setdefault(o[2],[]).append(i)
    if any(len(v)%2 for v in byatom.values()): return
    parts=[list(matchings(v)) for v in byatom.values()]
    for combo in itertools.product(*parts): yield [p for part in combo for p in part]
def correct(seq, occ, pairing):
    F=len(seq); kinds=[KIND[c][s] for (c,L,R,s) in seq]
    pars=[f for f in range(F) if kinds[f]=='o']
    if len(pars)!=1 and F>0:
        # tree count: vertices 3F, edges 3F - (#or); a tree needs exactly one "or"
        return False
    V=3*F  # occurrences 0..2F-1, formula nodes 2F..3F-1
    for choice in itertools.product((0,1),repeat=len(pars)):
        parent=list(range(V))
        def find(x):
            while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
            return x
        edges=list(pairing)
        for f in range(F):
            node=2*F+f
            if kinds[f]=='a': edges+= [(2*f,node),(2*f+1,node)]
            else: edges.append((2*f+choice[pars.index(f)],node))
        for a,b in edges:
            ra,rb=find(a),find(b)
            if ra==rb: return False
            parent[ra]=rb
        if len({find(x) for x in range(V)})!=1: return False
    return True
def nets(seq):
    occ=occurrences(seq)
    for P in pairings(occ):
        if correct(seq,occ,P): yield occ,P
def weight(seq, polys, reading='first'):
    total=(ZERO,); detail=[]
    for occ,P in nets(seq):
        w=((1,0),)
        deltas=[]
        for a,b in P:
            if reading=='second': a,b=b,a
            d=(occ[b][3]-occ[a][3])%4
            deltas.append(d)
            w=pmul(w,polys[d])
        total=padd(total,w); detail.append((tuple(sorted(deltas)),deltas,w))
    return total, detail
def show(seq): return ', '.join('(%s%s%s)@%d'%(L,NAME[c],R,s) for c,L,R,s in seq)

# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4; the computer checks
# named in StellarExecution/FusionLoops.lean.

# Conditions (a) no lost partner and (b) no vanished partner, and a comparison of joint and staged runs
# with multiplicities, counting each diagram by its size once expanded (cut at N).
import itertools, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'eng_exec.py')).read())
def skel(t): return '_' if isvar(t) else '('+' '.join([t[0]]+[skel(a) for a in t[1:]])+')'
def canon(rays):
    # sort rays by sign and shape, then try every order inside groups of equal shape; least renamed form
    rs=sorted(rays,key=lambda r:((r[0] or ''),skel(r[1])))
    groups=[list(g) for _,g in itertools.groupby(rs,key=lambda r:((r[0] or ''),skel(r[1])))]
    best=None
    for combo in itertools.product(*[itertools.permutations(g) for g in groups]):
        m={}
        def ts(t):
            if isvar(t):
                if t not in m: m[t]='V%d'%len(m)
                return m[t]
            return t[0] if len(t)==1 else '('+' '.join([t[0]]+[ts(a) for a in t[1:]])+')'
        s=tuple((r[0] or '')+ts(r[1]) for g in combo for r in g)
        if best is None or s<best: best=s
    return best
def enum(PHI, weights, maxw):
    rays=[(i,j) for i,st in enumerate(PHI) for j,_ in enumerate(st)]
    adj={r:[q for q in rays if matchable(PHI[r[0]][r[1]],PHI[q[0]][q[1]])] for r in rays}
    def key(verts,edges):
        best=None
        for perm in itertools.permutations(range(len(verts))):
            mp={p:k for k,p in enumerate(perm)}
            c=(tuple(verts[p] for p in perm),tuple(sorted(tuple(sorted(((mp[a],ja),(mp[b],jb)))) for (a,ja),(b,jb) in edges)))
            if best is None or c<best: best=c
        return best
    def free(verts,edges):
        used={x for e in edges for x in e}
        return [(v,j) for v,i in enumerate(verts) for j in range(len(PHI[i])) if (v,j) not in used]
    def actual(verts,edges):
        s={}
        for (a,ja),(b,jb) in edges:
            s=unify(ren(PHI[verts[a]][ja][1],a),ren(PHI[verts[b]][jb][1],b),s)
            if s is None: return None
        return [((verts[v],j),(PHI[verts[v]][j][0],subst(ren(PHI[verts[v]][j][1],v),s))) for (v,j) in free(verts,edges)]
    seen=set(); out=[]
    stack=[((i,),()) for i in range(len(PHI)) if weights[i]<=maxw]
    while stack:
        verts,edges=stack.pop()
        k=key(verts,edges)
        if k in seen: continue
        seen.add(k); fr=free(verts,edges); ext=False; w=sum(weights[i] for i in verts)
        for (v,j) in fr:
            for (i2,j2) in adj[(verts[v],j)]:
                ext=True
                for (v2,jj) in fr:
                    if verts[v2]==i2 and jj==j2 and (v2,jj)!=(v,j):
                        stack.append((verts,edges+(((v,j),(v2,jj)),)))
                if w+weights[i2]<=maxw: stack.append((verts+(i2,),edges+(((v,j),(len(verts),j2)),)))
        if not ext: out.append(dict(verts=verts,edges=edges,size=w,actual=actual(verts,edges)))
    return out, adj
def multiset(ds):
    m={}
    for d in ds:
        if d['actual'] is not None:
            c=canon([r for _,r in d['actual']]); m[c]=m.get(c,0)+1
    return m
def check(PHI, first, N=6):
    """first: indices of the first-stage stars. Returns (a), (b), joint and staged multisets (cut N)."""
    rest=[i for i in range(len(PHI)) if i not in first]
    joint,adjJ=enum(PHI,[1]*len(PHI),N)
    F=[PHI[i] for i in first]; P,_=enum(F,[1]*len(F),N)
    Pc=[p for p in P if p['actual'] is not None]
    gl=lambda slot:(first[slot[0]],slot[1])            # first-stage slot to whole-constellation slot
    a_ok=True
    for p in Pc:
        for slot,ray in p['actual']:
            for (i2,j2) in adjJ[gl(slot)]:
                if i2 in rest and not matchable(ray,PHI[i2][j2]): a_ok=False
    b_ok=True
    for i in rest:
        for j,_ in enumerate(PHI[i]):
            for (i1,j1) in adjJ[(i,j)]:
                if i1 in first and not any(gl(slot)==(i1,j1) and matchable(ray,PHI[i][j]) for p in Pc for slot,ray in p['actual']):
                    b_ok=False
    Psi=[[r for _,r in p['actual']] for p in Pc]+[PHI[i] for i in rest]
    W=[p['size'] for p in Pc]+[1]*len(rest)
    staged,_=enum(Psi,W,N)
    return dict(a=a_ok,b=b_ok,joint=multiset(joint),staged=multiset(staged))

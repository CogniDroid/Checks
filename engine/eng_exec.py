# Refers to: Eng's execution as read from Eng, An Exegesis of Transcendental Syntax (diagrams, saturation, correctness); used by execution-order/ and mirrors-and-groups/.

import itertools
def isvar(t): return isinstance(t,str)
def walk(t,s):
    while isvar(t) and t in s: t=s[t]
    return t
def occurs(v,t,s):
    t=walk(t,s)
    if isvar(t): return t==v
    return any(occurs(v,a,s) for a in t[1:])
def unify(a,b,s):
    a=walk(a,s); b=walk(b,s)
    if isvar(a) and isvar(b) and a==b: return s
    if isvar(a):
        if occurs(a,b,s): return None
        s=dict(s); s[a]=b; return s
    if isvar(b): return unify(b,a,s)
    if a[0]!=b[0] or len(a)!=len(b): return None
    for x,y in zip(a[1:],b[1:]):
        s=unify(x,y,s)
        if s is None: return None
    return s
def subst(t,s):
    t=walk(t,s)
    if isvar(t): return t
    return (t[0],)+tuple(subst(a,s) for a in t[1:])
def ren(t,k):
    if isvar(t): return f"{t}_{k}"
    return (t[0],)+tuple(ren(a,k) for a in t[1:])
def matchable(r1,r2):
    if r1[0] is None or r2[0] is None or r1[0]==r2[0]: return False
    return unify(ren(r1[1],'L'),ren(r2[1],'R'),{}) is not None
def canon_star(rays):
    # rename variables by first appearance, sort rays
    def tstr(t,m):
        if isvar(t):
            if t not in m: m[t]="V%d"%len(m)
            return m[t]
        return t[0] if len(t)==1 else "("+" ".join([t[0]]+[tstr(a,m) for a in t[1:]])+")"
    best=None
    for perm in itertools.permutations(rays):
        m={}; s=tuple(((p or "")+tstr(t,m)) for p,t in perm)
        if best is None or s<best: best=s
    return best
def execute(PHI,maxv=6):
    PHI=[list(st) for st in PHI]
    rays=[(i,j) for i,st in enumerate(PHI) for j,_ in enumerate(st)]
    adj={r:[q for q in rays if matchable(PHI[r[0]][r[1]],PHI[q[0]][q[1]])] for r in rays}
    res={}; seen=set(); fails=[0]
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
        return [(PHI[verts[v]][j][0],subst(ren(PHI[verts[v]][j][1],v),s)) for (v,j) in free(verts,edges)]
    stack=[((i,),()) for i in range(len(PHI))]
    truncated=False
    while stack:
        verts,edges=stack.pop()
        k=key(verts,edges)
        if k in seen: continue
        seen.add(k); fr=free(verts,edges); ext=False
        for (v,j) in fr:
            for (i2,j2) in adj[(verts[v],j)]:
                ext=True
                for (v2,jj) in fr:
                    if verts[v2]==i2 and jj==j2 and (v2,jj)!=(v,j):
                        stack.append((verts,edges+(((v,j),(v2,jj)),)))
                if len(verts)<maxv: stack.append((verts+(i2,),edges+(((v,j),(len(verts),j2)),)))
                else: truncated=True
        if not ext:
            a=actual(verts,edges)
            if a is None: fails[0]+=1
            if a is not None:
                c=canon_star(a); res[c]=res.get(c,0)+1
    execute.fails=fails[0]
    return res,truncated
def as_constellation(res):
    # turn a normal form back into stars (variables canonical V0.. are fine as variables: uppercase)
    # each distinct star is passed on once: its multiplicity is dropped, so compare later results as sets
    # (to keep counts, repeat each star as often as it occurs; see execution-order/multiplicity_bookkeeping.py)
    out=[]
    for c in res:
        st=[]
        for r in c:
            p=None
            if r[0] in "+-": p=r[0]; r=r[1:]
            st.append((p,parse(r)))
        out.append(st)
    return out
def parse(s):
    s=s.strip()
    if not s.startswith("("): return s if s[0].isupper() else (s,)
    toks=[];depth=0;cur=""
    inner=s[1:-1]
    for ch in inner:
        if ch=="(":depth+=1
        if ch==")":depth-=1
        if ch==" " and depth==0:
            if cur: toks.append(cur); cur=""
        else: cur+=ch
    if cur: toks.append(cur)
    return (toks[0],)+tuple(parse(t) for t in toks[1:])

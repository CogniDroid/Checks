# Refers to: A Cycle and a Direction: Cyclic Linear Logic with Arrows, section 7 (random checks on 6,000 sequents with four levels, seed 122; connectives t, dt, p, dp); the exact paragraph is not settled, possibly "The way round the ring" or section 5's count of crossings.

import itertools, random
def build(seq):
    nodes=[]; parent={}
    def b(F,par):
        i=len(nodes)
        if F[0]=='a': nodes.append(('a',F[1],F[2])); parent[i]=par; return i
        nodes.append(None); parent[i]=par
        l=b(F[1],i); r=b(F[2],i); nodes[i]=(F[0],l,r); return i
    for F in seq: b(F,None)
    return nodes,parent
def ess_cycle2(seq, tie=False):
    """second implementation of Slavnov's condition: a path from the right premise of a directed link back to its left premise"""
    nodes,parent=build(seq)
    by={}
    for i,n in enumerate(nodes):
        if n[0]=='a': by.setdefault(n[1],[]).append(i)
    link={}
    for x,v in by.items():
        if len(v)==2: a,b=v; link[a]=b; link[b]=a
    plain=[i for i,n in enumerate(nodes) if n[0]=='p']
    directed=[i for i,n in enumerate(nodes) if n[0] in ('dt','dp')]
    for sw in itertools.product((1,2),repeat=len(plain)):
        keep={pp:nodes[pp][c] for pp,c in zip(plain,sw)}
        def edge_ok(par,child): return nodes[par][0]!='p' or keep[par]==child
        def nbrs(v,came):
            n=nodes[v]; par=parent[v]
            ups=[par] if par is not None and edge_ok(par,v) else []
            if n[0]=='a': return ([link[v]] if v in link else [])+ups
            c,l,r=n
            kids=[k for k in (l,r) if c!='p' or keep[v]==k]
            if c in ('dt','dp'):
                if came==l: return [r]+ups
                if came==r: return ups
                return kids
            return [k for k in kids if k!=came]+[u for u in ups if u!=came]
        for D in directed:
            c,l,r=nodes[D]
            stack=[(r,D,frozenset([D,r]))]
            while stack:
                v,came,seen=stack.pop()
                for w in nbrs(v,came):
                    if w==l and v!=D: return True
                    if w in seen: continue
                    stack.append((w,v,seen|{w}))
    return False
def corpus122(N=6000):
    rng=random.Random(122)
    def rtree(letters):
        if len(letters)==1: return ('a',letters[0],0)
        k=rng.randint(1,len(letters)-1)
        return (rng.choice(['t','dt','p','dp']),rtree(letters[:k]),rtree(letters[k:]))
    def setlev(T,lev):
        if T[0]=='a': return ('a',T[1],lev[T[1]]%4)
        return (T[0],setlev(T[1],lev),setlev(T[2],lev))
    out=[]
    while len(out)<N:
        n=rng.randint(2,4); L=list('XYZW'[:n]); lev={x:rng.randrange(4) for x in L}
        k=rng.randint(2,3) if n>=3 else 2
        A=L[:]; rng.shuffle(A); B=L[:]; rng.shuffle(B)
        parts=[setlev(rtree(A),lev), setlev(rtree(B),{x:lev[x]+2 for x in L})]
        if k==3 and n>=3:
            cut=rng.randint(1,n-1); parts=[parts[0],setlev(rtree(B[:cut]),{x:lev[x]+2 for x in L}),setlev(rtree(B[cut:]),{x:lev[x]+2 for x in L})]
        out.append(parts)
    return out

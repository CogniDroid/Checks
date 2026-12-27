# Refers to: A Cycle and a Direction: Cyclic Linear Logic with Arrows, section 3 (the cyclic and directed readings).

# Nets of "A Cycle and a Direction" on twice the atoms: cyclic reading + Slavnov's directed reading.
import itertools
CONV={'t':'t','o':'dt','p':'p','q':'dp'}
def conv(F): return F if F[0]=='a' else (CONV[F[0]],conv(F[1]),conv(F[2]))
def neg(F):
    if F[0]=='a': return ('a',F[1],(F[2]+2)%4)
    c,A,B=F
    return {'t':('p',neg(B),neg(A)),'p':('t',neg(B),neg(A)),'dt':('dp',neg(A),neg(B)),'dp':('dt',neg(A),neg(B))}[c]
def hA(F):
    if F[0]=='a': return ('a',F[1],(F[2]+1)%4)
    c,A,B=F
    return {'t':('dt',hA(B),hA(A)),'dt':('p',hA(A),hA(B)),'p':('dp',hA(A),hA(B)),'dp':('t',hA(B),hA(A))}[c]
def hM(F):
    if F[0]=='a': return ('a',F[1],(F[2]+1)%4)
    c,A,B=F
    return {'t':('dt',hM(A),hM(B)),'dt':('p',hM(B),hM(A)),'p':('dp',hM(B),hM(A)),'dp':('t',hM(A),hM(B))}[c]
def hpow(F,k,h):
    for _ in range(k%4): F=h(F)
    return F
def is_net(seq, rule='twist', tie=False, directed=True):
    nodes=[]; atoms=[]
    def build(F):
        i=len(nodes)
        if F[0]=='a':
            nodes.append(('a',F[1],F[2])); atoms.append(i); return i
        nodes.append(None); l=build(F[1]); r=build(F[2]); nodes[i]=(F[0],l,r); return i
    roots=[build(F) for F in seq]
    order=[]
    def draw(i):
        n=nodes[i]
        if n[0]=='a': order.append(i); return
        c,l,r=n
        swap=(rule=='twist' and c=='dp') or (rule=='mirror' and c=='dt')
        for k in ((r,l) if swap else (l,r)): draw(k)
    for r0 in roots: draw(r0)
    by={}
    for i in atoms: by.setdefault(nodes[i][1],[]).append(i)
    links=[]
    for x,occ in by.items():
        if len(occ)!=2: return False
        a,b=occ; la,lb=nodes[a][2],nodes[b][2]
        if (la-lb)%4!=2 and not (tie and {la,lb}=={1,2}): return False
        links.append((a,b))
    pos={v:k for k,v in enumerate(order)}
    L=[tuple(sorted((pos[a],pos[b]))) for a,b in links]
    for (i,j),(k,l) in itertools.combinations(L,2):
        if i<k<j<l or k<i<l<j: return False
    N=len(nodes)
    conns=[i for i,n in enumerate(nodes) if n[0]!='a']
    def ok_tree(edges):
        if len(edges)!=N-1: return False
        par=list(range(N))
        def f(x):
            while par[x]!=x: par[x]=par[par[x]]; x=par[x]
            return x
        for a,b in edges:
            ra,rb=f(a),f(b)
            if ra==rb: return False
            par[ra]=rb
        return True
    pars=[i for i in conns if nodes[i][0] in ('p','dp')]
    for ch in itertools.product((1,2),repeat=len(pars)):
        e=list(links); cmap=dict(zip(pars,ch))
        for i in conns:
            c,l,r=nodes[i]
            if i in cmap: e.append((i,nodes[i][cmap[i]]))
            else: e+= [(i,l),(i,r)]
        if not ok_tree(e): return False
    if not directed: return True
    plain=[i for i in conns if nodes[i][0]=='p']
    for ch in itertools.product((1,2),repeat=len(plain)):
        cmap=dict(zip(plain,ch)); adj={v:set() for v in range(N)}
        def add(a,b): adj[a].add(b); adj[b].add(a)
        for a,b in links: add(a,b)
        for i in conns:
            c,l,r=nodes[i]
            if i in cmap: add(i,nodes[i][cmap[i]])
            else: add(i,l); add(i,r)
        if has_ess_directed_cycle(nodes,adj,N): return False
    return True
def has_ess_directed_cycle(nodes,adj,N):
    seen=set()
    def check(cyc):
        n=len(cyc)
        for orient in (cyc, cyc[::-1]):
            good=True
            for k,v in enumerate(orient):
                nd=nodes[v]
                if nd[0] in ('dt','dp'):
                    prev,nxt=orient[k-1],orient[(k+1)%n]
                    if {prev,nxt}=={nd[1],nd[2]}:
                        if not (prev==nd[1] and nxt==nd[2]): good=False; break
            if good: return True
        return False
    for s in range(N):
        stack=[(s,[s])]
        while stack:
            v,path=stack.pop()
            for w in adj[v]:
                if w==s and len(path)>=3:
                    key=frozenset(path)
                    if (key,min(path)) in seen: pass
                    if check(path): return True
                elif w>s and w not in path:
                    stack.append((w,path+[w]))
    return False

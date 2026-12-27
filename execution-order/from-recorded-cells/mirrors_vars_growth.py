# Refers to: Self-Duality and Half-Duality, section 21 (the tables this cell made).
# Kept verbatim from a recorded notebook cell (cell 243 of the session export, 27 Dec 2026).
# NOT standalone: it uses names that earlier cells left in memory. Kept so that the file it
# made (results/mirrors_vars.json, with cells 244-246 appended) has its code beside it. Paths are as they were then ('.cache/' = results/).

import itertools, collections, time, json
U=nsN['unify']; R=nsN['ren']; M=nsN['matchable']
def growth_correct(PHI,maxv=6,check=True):
    rays=[(i,j) for i,st in enumerate(PHI) for j,_ in enumerate(st)]
    adj={r:[q for q in rays if M(PHI[r[0]][r[1]],PHI[q[0]][q[1]])] for r in rays}
    def key(verts,edges):
        best=None
        for perm in itertools.permutations(range(len(verts))):
            mp={p:k for k,p in enumerate(perm)}
            c=(tuple(verts[p] for p in perm),tuple(sorted(tuple(sorted(((mp[a],ja),(mp[b],jb)))) for (a,ja),(b,jb) in edges)))
            if best is None or c<best: best=c
        return best
    def ok(verts,edges):
        s={}
        for (a,ja),(b,jb) in edges:
            s=U(R(PHI[verts[a]][ja][1],a),R(PHI[verts[b]][jb][1],b),s)
            if s is None: return False
        return True
    seen=set(); stack=[((i,),()) for i in range(len(PHI))]; by=collections.Counter(); fin=collections.Counter(); pruned=0
    while stack:
        verts,edges=stack.pop(); k=key(verts,edges)
        if k in seen: continue
        seen.add(k)
        if check and not ok(verts,edges): pruned+=1; continue
        by[len(verts)]+=1
        used={x for e in edges for x in e}
        fr=[(v,j) for v,i in enumerate(verts) for j in range(len(PHI[i])) if (v,j) not in used]
        if not any(adj[(verts[v],j)] for (v,j) in fr): fin[len(verts)]+=1
        for (v,j) in fr:
            for (i2,j2) in adj[(verts[v],j)]:
                for (v2,jj) in fr:
                    if verts[v2]==i2 and jj==j2 and (v2,jj)!=(v,j): stack.append((verts,edges+(((v,j),(v2,jj)),)))
                if len(verts)<maxv: stack.append((verts+(i2,),edges+(((v,j),(len(verts),j2)),)))
    return [by[n] for n in range(1,maxv+1)],pruned
N=None
T=lambda *a: tuple(a)
cases={
 'C5 two mirrors, vars apart (control = case 5)': [[(N,('m','X')),(N,('n','Y'))]],
 'C7 mirror + step, vars apart (control = case 7)': [[(N,('m','Y')),('-',('nat',('s','N'))),('+',('nat','N'))]],
 'A mirror + step, mirror shares the step variable': [[(N,('m','N')),('-',('nat',('s','N'))),('+',('nat','N'))]],
 'A0 chain step alone': [[('-',('nat',('s','N'))),('+',('nat','N'))]],
 'B two mirrors sharing variables [(m X Y)(n Y X)]': [[(N,('m','X','Y')),(N,('n','Y','X'))]],
 'B3 three mirrors sharing X [(m X)(n X)(k X)]': [[(N,('m','X')),(N,('n','X')),(N,('k','X'))]],
 'D crossed pair [(m X a)(m b X)]': [[(N,('m','X',('a',))),(N,('m',('b',),'X'))]],
 'D0 crossed pair, no data (structure only)': [[(N,('m','X',('a',))),(N,('m',('b',),'X'))]],
}
out={}
for name,PHI in cases.items():
    t=time.time(); g,p=growth_correct(PHI,6,check=not name.startswith('D0')); out[name]=(g,p)
    print(f"{name}: {g}  pruned={p}  ({time.time()-t:.1f}s)")
os.makedirs(os.environ['CS_WORKDIR']+'/.cache',exist_ok=True)
json.dump(out,open(os.environ['CS_WORKDIR']+'/.cache/mirrors_vars.json','w'))

# --- cells 244-246 ---
t=time.time()
gD,pD=growth_correct(cases['D crossed pair [(m X a)(m b X)]'],8); print('D to 8:',gD,pD,f'{time.time()-t:.0f}s')
t=time.time()
gA,pA=growth_correct(cases['A mirror + step, mirror shares the step variable'],7); print('A to 7:',gA,pA,f'{time.time()-t:.0f}s')
out['D8']=gD; out['A7']=gA
json.dump(out,open(os.environ['CS_WORKDIR']+'/.cache/mirrors_vars.json','w'))

import math
names='mnkpqrt'
res={}
for e in range(1,7):
    PHI=[[(N,(names[i],'X%d'%i)) for i in range(e)]]
    mv=6 if e<=5 else 5
    t=time.time(); g,p=growth_correct(PHI,mv,check=False); res[e]=g
    r=math.sqrt(g[mv-1]/g[mv-3]) if g[mv-3] else float('nan')
    print(f"mirrors={e}: {g}  rate~sqrt(a{mv}/a{mv-2})={r:.2f}  ({time.time()-t:.0f}s)",flush=True)
out['mirror_family']=res
json.dump(out,open(os.environ['CS_WORKDIR']+'/.cache/mirrors_vars.json','w'))

res5={}
for e in range(2,7):
    PHI=[[(N,(names[i],'X%d'%i)) for i in range(e)]]
    t=time.time(); g,p=growth_correct(PHI,5,check=False); res5[e]=g
    print(f"mirrors={e}: {g}  rate~sqrt(a5/a3)={math.sqrt(g[4]/g[2]):.2f}  ({time.time()-t:.0f}s)",flush=True)
    out['mirror_family5']=res5; json.dump(out,open(os.environ['CS_WORKDIR']+'/.cache/mirrors_vars.json','w'))
# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3, "Points inside the cube, and pyramids at every size" (signs on the pieces).
# Signs on the split pyramids, fused and attracted, by SAT (pysat, Minisat22); then the triangle
# rule with opposite base corners (Triangle Grid, section 3). Needs: pip install python-sat
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
import numpy as np, itertools, csv
from pysat.solvers import Minisat22
h=np.sqrt(2.0)
P0=('P',np.array([[0,0,0],[2,0,0],[2,2,0],[0,2,0]],float),np.array([1,1,h]))
mid=lambda a,b:(a+b)/2
def split(piece):
    if piece[0]=='P':
        _,B,a=piece; c=B.mean(0); out=[]
        for i in range(4):
            bi,bn,bp=B[i],B[(i+1)%4],B[(i-1)%4]
            out.append(('P',np.array([bi,mid(bi,bn),c,mid(bi,bp)]),mid(bi,a)))
        M=np.array([mid(B[i],a) for i in range(4)])
        out.append(('P',M,a)); out.append(('P',M,c))
        for i in range(4):
            out.append(('T',np.array([mid(B[i],B[(i+1)%4]),mid(B[i],a),mid(B[(i+1)%4],a),c])))
        return out
    _,V=piece; out=[]
    for i in range(4):
        out.append(('T',np.array([V[i]]+[mid(V[i],V[j]) for j in range(4) if j!=i])))
    pairs=[((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2))]
    for (p,q) in pairs:
        A,Bv=mid(V[p[0]],V[p[1]]),mid(V[q[0]],V[q[1]]); d=Bv-A
        if abs(d[0])<1e-9 and abs(d[1])<1e-9:
            top,bot=(A,Bv) if A[2]>Bv[2] else (Bv,A)
            R=np.array([mid(V[x],V[y]) for pr in pairs if pr!=(p,q) for (x,y) in pr]); cen=R.mean(0)
            R=R[np.argsort(np.arctan2(R[:,1]-cen[1],R[:,0]-cen[0]))]
            out.append(('P',R,top)); out.append(('P',R,bot)); return out
    raise ValueError
key=lambda v: tuple(np.round(v,9))
def corners_faces(p):
    """corner points (local list) and faces as tuples of local indices"""
    if p[0]=='P':
        pts=list(p[1])+[p[2]]
        tri=[(4,i,(i+1)%4) for i in range(4)]; sq=[(0,1,2,3)]
        return pts,tri,sq
    pts=list(p[1]); tri=list(itertools.combinations(range(4),3)); return pts,tri,[]
levels=[[P0]]
for k in range(1,4): levels.append([c for p in levels[-1] for c in split(p)])
def nae(cl,lits):  # not all equal
    cl.append(list(lits)); cl.append([-l for l in lits])
def build(L,mode):
    cl=[]; var={}
    def v(x):
        if x not in var: var[x]=len(var)+1
        return var[x]
    faces={}
    for pi,p in enumerate(L):
        pts,tri,sq=corners_faces(p); K=[key(x) for x in pts]
        for f in tri:
            lits=[v(K[i]) if mode=='fused' else v((pi,K[i])) for i in f]
            nae(cl,lits)
        for f in tri+sq:
            faces.setdefault(frozenset(K[i] for i in f),[]).append(pi)
    shared=0
    if mode=='attracted':
        for fk,ps in faces.items():
            if len(ps)==2:
                shared+=1
                A,B=ps
                for pt in fk:
                    a,b=v((A,pt)),v((B,pt)); cl.append([a,b]); cl.append([-a,-b])
            assert len(ps)<=2
    return cl,var,shared
rows=[]
for k in range(1,4):
    for mode in ['fused','attracted']:
        cl,var,shared=build(levels[k],mode)
        with Minisat22(bootstrap_with=cl) as s:
            sat=s.solve(); n=None
            if k==1:  # count all solutions at level 1
                n=0
                while s.solve() and n<100000:
                    m=s.get_model(); n+=1; s.add_clause([-l for l in m])
        npts=len(var) if mode=='fused' else None
        rows.append(dict(level=k,mode=mode,pieces=len(levels[k]),sign_variables=len(var),shared_faces=shared if mode=='attracted' else '',satisfiable=sat,solutions_level1=n))
        print(rows[-1])
with open(os.path.join(OUT, 'pyramid_signs_search.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
rows2=[]
for k in range(0,4):
    L=levels[k] if k>0 else [P0]
    cl,var,_=build(L,'fused')
    for p in L:
        if p[0]=='P':
            K=[key(x) for x in p[1]]
            for a,b in [(0,2),(1,3)]:
                x,y=var[K[a]],var[K[b]]; cl.append([x,y]); cl.append([-x,-y])
    with Minisat22(bootstrap_with=cl) as s: sat=s.solve()
    rows2.append(dict(level=k,rule='fused, triangle rule + opposite base corners of every pyramid',satisfiable=sat)); print(rows2[-1])
# attracted in the documents' sense, on one solid's own surface: every face keeps its own signs,
# faces sharing an edge carry reversed signs at both ends of it, and every face has mixed signs
def attracted_surface(tris):
    cl=[]; var={}
    def v(x):
        if x not in var: var[x]=len(var)+1
        return var[x]
    for fi,f in enumerate(tris): nae(cl,[v((fi,c)) for c in f])
    for (i,f),(j,g) in itertools.combinations(enumerate(tris),2):
        sh=set(f)&set(g)
        if len(sh)==2:
            for c in sh: a,b=v((i,c)),v((j,c)); cl.append([a,b]); cl.append([-a,-b])
    with Minisat22(bootstrap_with=cl) as s: return s.solve()
tet=list(itertools.combinations(range(4),3))
pyr=[(4,i,(i+1)%4) for i in range(4)]   # the four slanted triangles (the square base is no triangle)
print('attracted on its own surface: tetrahedron', attracted_surface(tet), '| square pyramid', attracted_surface(pyr))
with open(os.path.join(OUT, 'pyramid_signs_search.csv'),'a',newline='') as f:
    for r in rows2: f.write(f"{r['level']},{r['rule']},,,,{r['satisfiable']},\n")
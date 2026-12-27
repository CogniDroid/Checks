# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3, "Points inside the cube, and pyramids at every size".
# Splitting the square pyramid: counts of upright and hanging pyramids and tetrahedra per level
# (Triangle Grid, section 3, 'Points inside the cube, and pyramids at every size').
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
import numpy as np, itertools, json
h=np.sqrt(2.0)
P0=('P',np.array([[0,0,0],[2,0,0],[2,2,0],[0,2,0]],float),np.array([1,1,h]))  # base cyclic, apex (all edges 2)
mid=lambda a,b:(a+b)/2
def split(piece):
    kind=piece[0]
    if kind=='P':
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
        A,Bv=mid(V[p[0]],V[p[1]]),mid(V[q[0]],V[q[1]])
        d=Bv-A
        if abs(d[0])<1e-9 and abs(d[1])<1e-9:
            top,bot=(A,Bv) if A[2]>Bv[2] else (Bv,A)
            rest=[mid(V[x],V[y]) for (x,y) in [pp for pr in pairs if pr!=(p,q) for pp in pr]]
            R=np.array(rest); cen=R.mean(0)
            ang=np.arctan2(R[:,1]-cen[1],R[:,0]-cen[0]); R=R[np.argsort(ang)]
            out.append(('P',R,top)); out.append(('P',R,bot)); return out
    raise ValueError('no vertical axis')
def kindof(p):
    if p[0]=='P': return 'P_up' if p[2][2]>p[1][:,2].mean() else 'P_down'
    V=p[1]; z=V[:,2]; lo=V[np.argsort(z)[:2]]; d=lo[1]-lo[0]
    return 'T_x' if abs(d[0])>abs(d[1]) else 'T_y'
def tets_of(p):
    if p[0]=='T': return [p[1]]
    B,a=p[1],p[2]; return [np.array([B[0],B[1],B[2],a]),np.array([B[0],B[2],B[3],a])]
def vol(T): return abs(np.linalg.det(np.array([T[1]-T[0],T[2]-T[0],T[3]-T[0]])))/6
def inside(T,X,eps=1e-12):
    M=np.array([T[1]-T[0],T[2]-T[0],T[3]-T[0]]).T; L=np.linalg.solve(M,(X-T[0]).T).T
    l0=1-L.sum(1); return (L>=-eps).all(1)&(l0>=-eps)
rng=np.random.default_rng(1)
bigT=tets_of(P0); Vbig=sum(vol(t) for t in bigT)
# random points in the big pyramid
pts=[]
while sum(len(p) for p in pts)<20000:
    X=rng.uniform([0,0,0],[2,2,h],(40000,3)); X=X[inside(bigT[0],X,0)|inside(bigT[1],X,0)]; pts.append(X)
X=np.concatenate(pts)[:20000]
levels=[[P0]]; rows=[]
for k in range(1,6): levels.append([c for p in levels[-1] for c in split(p)])
for k,L in enumerate(levels):
    cnt={'P_up':0,'P_down':0,'T_x':0,'T_y':0}
    for p in L: cnt[kindof(p)]+=1
    tv=sum(vol(t) for p in L for t in tets_of(p))
    cover=None
    if k in (1,2,3):
        hits=np.zeros(len(X),int)
        for p in L:
            for t in tets_of(p): hits+=inside(t,X,-1e-12)  # strict interior
        cover=(int((hits==1).sum()),int((hits==0).sum()),int((hits>1).sum()))
    rows.append(dict(level=k,**cnt,volume_ratio=round(tv/Vbig,12),points_in_one_piece=cover))
for r in rows: print(r)
# recurrence check: U'=5U+D+T, D'=U+5D+T, T'=4U+4D+4T
U,D,T=1,0,0; rec=[]
for k in range(6): rec.append((U,D,T)); U,D,T=5*U+D+T,U+5*D+T,4*U+4*D+4*T
print('recurrence', rec)
import csv
with open(os.path.join(OUT, 'pyramid_split_counts.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['level','P_up','P_down','T_x','T_y','volume_ratio']); w.writeheader()
    for r in rows: w.writerow({k:r[k] for k in w.fieldnames})
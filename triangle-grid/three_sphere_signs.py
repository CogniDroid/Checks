# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 (signs on the polytopes of the 3-sphere).
# Signs on the regular polytopes of the 3-sphere (16-cell, 24-cell, 600-cell) under the i-turn,
# by SAT (Triangle Grid, section 3). Needs: pip install python-sat
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
import numpy as np, itertools
from pysat.solvers import Minisat22
def qmul(a,b):
    a1,b1,c1,d1=a; a2,b2,c2,d2=b
    return np.array([a1*a2-b1*b2-c1*c2-d1*d2, a1*b2+b1*a2+c1*d2-d1*c2, a1*c2-b1*d2+c1*a2+d1*b2, a1*d2+b1*c2-c1*b2+d1*a2])
def uniq(V):
    out=[]
    for v in V:
        if not any(np.allclose(v,w) for w in out): out.append(np.array(v,float))
    return out
# 16-cell: ±1, ±i, ±j, ±k
c16=uniq([s*np.eye(4)[i] for i in range(4) for s in (1,-1)])
# 24-cell: the 24 Hurwitz units
c24=uniq(c16+[np.array(s)/2 for s in itertools.product((1,-1),repeat=4)])
# 600-cell: the 120 icosians: Hurwitz units and even permutations of (±φ, ±1, ±1/φ, 0)/2
phi=(1+5**0.5)/2
even=[p for p in itertools.permutations(range(4)) if sum(1 for i in range(4) for j in range(i+1,4) if p[i]>p[j])%2==0]
ico=[]
for p in even:
    for s in itertools.product((1,-1),repeat=3):
        base=[s[0]*phi,s[1]*1,s[2]/phi,0]
        v=np.zeros(4)
        for k in range(4): v[p[k]]=base[k]
        ico.append(v/2)
c600=uniq(c24+ico)
def test(name,V):
    n=len(V); idx=lambda v: next(i for i,w in enumerate(V) if np.allclose(v,w))
    D=np.array([[np.linalg.norm(a-b) for b in V] for a in V]); dmin=min(D[i,j] for i in range(n) for j in range(n) if i!=j)
    adj=(abs(D-dmin)<1e-9)
    tris=[t for t in itertools.combinations(range(n),3) if adj[t[0],t[1]] and adj[t[0],t[2]] and adj[t[1],t[2]]]
    opp=[idx(-v) for v in V]
    J=[idx(qmul(np.array([0,1,0,0.]),v)) for v in V]       # left multiplication by i
    assert all(opp[opp[i]]==i for i in range(n)) and all(J[J[i]]==opp[i] for i in range(n)) and all(J[i]!=i for i in range(n))
    Jkeeps=all(tuple(sorted(J[x] for x in t)) in set(tris) for t in tris)
    base=[]
    for t in tris: base.append([x+1 for x in t]); base.append([-(x+1) for x in t])
    with Minisat22(bootstrap_with=base) as s: plain=s.solve()
    cl=base+[c for i in range(n) for c in ([i+1,opp[i]+1],[-(i+1),-(opp[i]+1)])]
    with Minisat22(bootstrap_with=cl) as s: anti=s.solve(); m=s.get_model() if anti else None
    print(f"{name}: {n} points, {len(tris)} triangles; i-turn keeps the grid: {Jkeeps}, fixes no point, done twice = opposite point; "
          f"triangle rule alone: {'possible' if plain else 'impossible'}; with opposite points reversed: {'possible' if anti else 'impossible'}")
    return dict(grid=name,points=n,triangles=len(tris),triangle_rule_alone=plain,with_opposite_reversed=anti)
res=[test('16-cell',c16),test('24-cell',c24),test('600-cell',c600)]
# for comparison: the octahedron in ordinary space (opposite corners reversed), already in the documents: none
oct_=uniq([s*np.eye(3)[i] for i in range(3) for s in (1,-1)])
import csv
with open(os.path.join(OUT, 'three_sphere_signs.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
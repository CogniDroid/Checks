# Refers to: Self-Duality and Half-Duality, section 21, "A usable measure".
# Growth class of a constellation from walks that enter and leave each star by different rays
# (spectral radius of the walk matrix: 0 spherical, 1 flat, >1 hyperbolic). Used on results/fusion_rerun_draw.json (seed 2026).
import numpy as np
def rho(case, m):
    rays=[(v,j,ray) for v,part in enumerate(case) for st in part for j,ray in enumerate(st)]
    n=len(rays)
    # directed links (a -> b): ray a of one occurrence meets ray b of an occurrence (a copy if same star); a==b allowed for self-dual rays
    L=[(a,b) for a in range(n) for b in range(n) if m(rays[a][2],rays[b][2])]
    idx={l:i for i,l in enumerate(L)}
    B=np.zeros((len(L),len(L)))
    for (a,b) in L:
        for (c,dd) in L:
            if rays[c][0]==rays[b][0] and c!=b: B[idx[(a,b)],idx[(c,dd)]]=1   # leave the entered star by another ray
    if len(L)==0: return 0.0
    return float(max(abs(np.linalg.eigvals(B))))
def cls(r):
    return 'spherical' if r<1e-9 else ('flat' if abs(r-1)<1e-6 else 'hyperbolic')

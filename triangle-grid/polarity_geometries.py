# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1, "What folding allows" (attracted signs need an
# even number of triangles at each corner; where allowed, attracted = fused in disguise; the counts for the tetrahedron,
# octahedron and icosahedron), and the reading of polarity as space: flat, spherical and hyperbolic.
# Written on 31 Dec 2026. Predictions written here before the first run; constructions mine. A test of its own: it shares
# no code or result with curvature_points.py or field_curved_points.py.
#
# Signs as in pyramid_signs.py: triangle rule = no triangle with three equal corner signs; attracted = each triangle keeps
# its own corner signs, reversed at both ends of a shared edge; fused = shared corners carry one sign. Existence by SAT
# (corner signs as the documents define them). Counts: by trying every sign per point (fused), and for attracted by one
# sign per point with the corner signs alternating round it (my reduction; checked against the SAT count in C1).
#
# Part A, patches: a centre point, then layer by layer, each point of layer L made to meet q(L) triangles (the last layer
# stays the edge). Flat: q = 6; hyperbolic: q = 8; mixed: 8 for the centre and first layer then 6; 6 then 8; a 4-point
# centre in 6; a 4-point centre in 8; 6 and 8 in turn. Radius 1 to 4.
# Part B, closed surfaces where every point has an even count: the sphere (octahedron, and the octahedron with each face
# cut into 4 or 9: six 4-points, the rest six), flat tori (the grid modulo a sublattice, every point six; all with 7 to
# 16 points whose triangles are true triangles), and a closed hyperbolic surface with eight triangles at every point:
# 32 of the 64 triangles of the graph with three groups of four points (each triangle one point from each group), found
# by SAT so that every edge lies in two and each point's triangles close round it in one ring (Euler characteristic
# 12 - 48 + 32 = -4; orientable: genus 3).
#
# Predictions.
#  C0. (controls, the document's table) octahedron: fused 18, attracted 18; icosahedron: fused 72, attracted 0;
#      tetrahedron: fused 6, attracted 0.
#  C1. (method) The attracted count by my reduction equals the count of the documents' rule by SAT enumeration, on the
#      octahedron, the stars of radius 1 and the first torus with any.
#  A0. Every inner point of every patch has the count asked for.
#  A1. (by hand: with even counts the triangles of a patch take two alternating colours, and by the four colour theorem
#      the points can be signed with no triangle all one sign) fused and attracted signs exist on every patch, radius 1
#      to 4, flat, hyperbolic and mixed.
#  A2. Where counted (the stars of radius 1, the flat patch of radius 2) the attracted count equals the fused count, as
#      the document's "attracted = fused in disguise" says.
#  B1. Sphere: on the octahedron cut into 4 or 9 per face, both exist, with equal counts where counted.
#  B2. Flat tori: (a) on every torus the attracted count equals the fused count (by hand: a shift keeps up triangles up,
#      so the triangles take two alternating colours); (b) where one of four patterns fits the torus (the field's three
#      kinds, (i - j) mod 3; alternating rows, with j, i or i + j fixed along a row), fused signs exist; (c) on the
#      7-point torus none;
#      (d) a guess: where none of the four fits, none exist (any torus that breaks this is listed).
#  B3. Closed hyperbolic: a surface is found; fused signs exist on it (by hand: colour two groups + and one -, each
#      triangle has one point of each group); if it is orientable, attracted signs exist too, with the count equal to the
#      fused count (by hand: round each triangle the three groups run one way or the other, and neighbours run opposite
#      ways, so the triangles take two alternating colours). For a non-orientable one no prediction.
# Outcome (first run, predictions untouched): all held except the guess B2d. Of the 97 grid tori with 7 to 16 points,
# only the two with 7 points have no signs; 35 tori where none of the four patterns fits still have some (so the four
# patterns are not the only ones). Not predicted: the non-orientable closed surface with eight triangles at every point
# has fused signs (90) but no attracted ones; the orientable one has 90 of each.
# Writes results/polarity_geometries.txt.
import os, itertools, collections
import numpy as np
from pysat.solvers import Minisat22
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))

def surface(T):
    T = [tuple(t) for t in T]
    assert all(len(set(t)) == 3 for t in T)
    E = collections.defaultdict(list)
    for i, t in enumerate(T):
        for u, v in itertools.combinations(t, 2): E[frozenset((u, v))].append(i)
    assert all(len(x) <= 2 for x in E.values())
    V = sorted({u for t in T for u in t}, key=repr)
    bnd = {u for e, x in E.items() if len(x) == 1 for u in e}
    deg = collections.Counter(u for t in T for u in t)
    return {'T': T, 'E': E, 'V': V, 'inner': [u for u in V if u not in bnd], 'deg': deg, 'closed': not bnd}
def nae(cl, lits): cl.append(list(lits)); cl.append([-l for l in lits])
def sat_attracted(S, count=False, limit=200000):
    cl, var = [], {}
    def v(x):
        if x not in var: var[x] = len(var) + 1
        return var[x]
    for i, t in enumerate(S['T']): nae(cl, [v((i, u)) for u in t])
    for e, x in S['E'].items():
        if len(x) == 2:
            i, j = x
            for u in e: a, b = v((i, u)), v((j, u)); cl += [[a, b], [-a, -b]]
    with Minisat22(bootstrap_with=cl) as so:
        if not count: return so.solve()
        n = 0
        while so.solve() and n < limit:
            m = so.get_model(); n += 1; so.add_clause([-l for l in m if abs(l) <= len(var)])
        return n
def sat_fused(S):
    cl, var = [], {}
    def v(x):
        if x not in var: var[x] = len(var) + 1
        return var[x]
    for t in S['T']: nae(cl, [v(u) for u in t])
    with Minisat22(bootstrap_with=cl) as so: return so.solve()
def alternation(S):
    """For each point, its triangles in order round it with signs +1, -1 in turn; None if some ring is odd."""
    eps = {}
    at = collections.defaultdict(list)
    for i, t in enumerate(S['T']):
        for u in t: at[u].append(i)
    for v in S['V']:
        nbr = collections.defaultdict(list)
        for i in at[v]:
            for u in S['T'][i]:
                if u != v: nbr[frozenset((v, u))].append(i)
        adj = collections.defaultdict(list)
        for e, x in nbr.items():
            if len(x) == 2: adj[x[0]].append(x[1]); adj[x[1]].append(x[0])
        start = next((i for i in at[v] if len(adj[i]) < 2), at[v][0])
        seen = {start: 1}; st = [start]
        while st:
            i = st.pop()
            for j in adj[i]:
                if j not in seen: seen[j] = -seen[i]; st.append(j)
                elif seen[j] == seen[i]: return None
        for i, s in seen.items(): eps[(i, v)] = s
    return eps
def counts(S):
    V = S['V']; n = len(V); idx = {u: k for k, u in enumerate(V)}
    X = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.int8) * 2 - 1
    T = S['T']
    good = np.ones(2 ** n, bool)
    for t in T:
        s = X[:, idx[t[0]]] + X[:, idx[t[1]]] + X[:, idx[t[2]]]; good &= np.abs(s) != 3
    fused = int(good.sum())
    eps = alternation(S)
    if eps is None: return fused, 0
    good = np.ones(2 ** n, bool)
    for i, t in enumerate(T):
        s = sum(X[:, idx[u]] * eps[(i, u)] for u in t); good &= np.abs(s) != 3
    return fused, int(good.sum())

# ---- Part A: patches grown layer by layer ----
def grow(target, layers):
    T, nv, layer = [], [0], {}
    def new(L): v = nv[0]; nv[0] += 1; layer[v] = L; return v
    c = new(0); q = target(0); ring = [new(1) for _ in range(q)]
    for i in range(q): T.append((c, ring[i], ring[(i + 1) % q]))
    for L in range(1, layers):
        cnt = collections.Counter(u for t in T for u in t)
        n, q = len(ring), target(L)
        need = [q - cnt[ring[i]] - 2 for i in range(n)]
        if any(k < 0 for k in need): raise ValueError('cannot reach the count')
        w = [new(L + 1) for _ in range(n)]
        par = list(range(n))
        def f(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for i in range(n):
            if need[i] == 0: par[f((i - 1) % n)] = f(i)
        W = [w[f(i)] for i in range(n)]
        for i in range(n): T.append((ring[i], ring[(i + 1) % n], W[i]))
        if all(k == 0 for k in need): return T, layer, True
        newring = []
        for i in range(n):
            k = need[i]
            if k == 0: continue
            chain = [W[(i - 1) % n]] + [new(L + 1) for _ in range(k - 1)] + [W[i]]
            for j in range(k): T.append((ring[i], chain[j], chain[j + 1]))
            newring += chain[:-1]
        ring = newring
    return T, layer, False
PATCHES = {'flat (6)': lambda L: 6, 'hyperbolic (8)': lambda L: 8,
           '8 inside, 6 outside': lambda L: 8 if L <= 1 else 6, '6 inside, 8 outside': lambda L: 6 if L <= 1 else 8,
           'a 4-point in 6': lambda L: 4 if L == 0 else 6, 'a 4-point in 8': lambda L: 4 if L == 0 else 8,
           '6 and 8 in turn': lambda L: 6 if L % 2 == 0 else 8}
for name, tg in PATCHES.items():
    for r in (1, 2, 3, 4):
        T, layer, closed = grow(tg, r); S = surface(T)
        good = all(S['deg'][u] == tg(layer[u]) for u in S['inner'])
        fz, at = sat_fused(S), sat_attracted(S)
        extra = ''
        if r == 1 or (name == 'flat (6)' and r == 2):
            fc, ac = counts(S); extra = '; counts fused %d, attracted %d' % (fc, ac)
            check('A2', fc == ac, '%s r=%d' % (name, r))
        line('A %s, radius %d: %d triangles, %d points; inner counts as asked %s; fused %s, attracted %s%s'
             % (name, r, len(T), len(S['V']), good, fz, at, extra))
        check('A0', good, '%s r=%d' % (name, r)); check('A1', fz and at, '%s r=%d' % (name, r))

# ---- Part B: closed surfaces ----
def closed_by_growth(q):
    T, layer, closed = grow(lambda L: q, 4); assert closed; return surface(T)
tet = surface(list(itertools.combinations(range(4), 3)))
octa, ico = closed_by_growth(4), closed_by_growth(5)
for name, S, want in (('tetrahedron', tet, (6, 0)), ('octahedron', octa, (18, 18)), ('icosahedron', ico, (72, 0))):
    fc, ac = counts(S)
    line('C0 %s: %d points, closed %s; fused %d, attracted %d' % (name, len(S['V']), S['closed'], fc, ac))
    check('C0', (fc, ac) == want, name)
def subdivided_octahedron(f):
    A = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]
    faces = [(a, b, c) for a in (0, 3) for b in (1, 4) for c in (2, 5)]
    def pt(F, i, j):
        a, b, c = (A[x] for x in F); k = f - i - j
        return tuple(i * a[d] + j * b[d] + k * c[d] for d in range(3))
    T = []
    for F in faces:
        for i in range(f):
            for j in range(f - i):
                T.append((pt(F, i, j), pt(F, i + 1, j), pt(F, i, j + 1)))
                if i + j < f - 1: T.append((pt(F, i + 1, j), pt(F, i, j + 1), pt(F, i + 1, j + 1)))
    return surface(T)
for f in (2, 3):
    S = subdivided_octahedron(f); dg = collections.Counter(S['deg'][u] for u in S['V'])
    fz, at = sat_fused(S), sat_attracted(S); extra = ''
    if len(S['V']) <= 20:
        fc, ac = counts(S); extra = '; counts fused %d, attracted %d' % (fc, ac); check('B1', fc == ac, 'f=%d' % f)
    line('B1 octahedron cut %d per face: %d points, counts at the points %s; fused %s, attracted %s%s'
         % (f * f, len(S['V']), dict(dg), fz, at, extra))
    check('B1', S['closed'] and fz and at, 'f=%d' % f)
def torus(n, s, m):
    def red(p):
        i, j = p; jj = j % m; i = i - s * ((j - jj) // m); return (i % n, jj)
    T = []
    for i in range(n):
        for j in range(m):
            z = (i, j)
            T.append(tuple(red(p) for p in (z, (i + 1, j), (i, j + 1))))
            T.append(tuple(red(p) for p in ((i + 1, j), (i, j + 1), (i + 1, j + 1))))
    if any(len(set(t)) < 3 for t in T): return None
    E = collections.Counter(frozenset(e) for t in T for e in itertools.combinations(t, 2))
    if any(c != 2 for c in E.values()): return None
    S = surface(T)
    if not S['closed'] or any(S['deg'][u] != 6 for u in S['V']): return None
    if len({frozenset(e) for e in E if any(u in e for u in [S['V'][0]])}) != 6: return None
    return S
def fits(n, s, m):
    return {'three kinds': n % 3 == 0 and (s - m) % 3 == 0, 'rows with j fixed': m % 2 == 0,
            'rows with i fixed': n % 2 == 0 and s % 2 == 0, 'rows with i + j fixed': n % 2 == 0 and (s + m) % 2 == 0}
first_torus = None; breaks = []
for V in range(7, 17):
    for n in range(1, V + 1):
        if V % n: continue
        m = V // n
        for s in range(n):
            S = torus(n, s, m)
            if S is None: continue
            fc, ac = counts(S); fp = [k for k, x in fits(n, s, m).items() if x]
            line('B2 torus n=%d s=%d m=%d (%d points): fused %d, attracted %d; patterns that fit: %s'
                 % (n, s, m, V, fc, ac, ', '.join(fp) or 'none'))
            check('B2a', fc == ac, (n, s, m))
            if fp: check('B2b', fc > 0, (n, s, m))
            if V == 7: check('B2c', fc == 0, (n, s, m))
            if not fp and fc > 0: breaks.append((n, s, m, fc))
            if first_torus is None and 0 < fc <= 5000: first_torus = S
line('B2d: tori where no pattern fits but fused signs exist: %s' % (breaks or 'none'))
check('B2d', not breaks)

# ---- Part B, closed hyperbolic ----
G = [range(0, 4), range(4, 8), range(8, 12)]
TR = list(itertools.product(*G)); tv = {t: k + 1 for k, t in enumerate(TR)}
cl = []
for (g1, g2) in ((0, 1), (0, 2), (1, 2)):
    for a in G[g1]:
        for b in G[g2]:
            ts = [tv[t] for t in TR if a in t and b in t]
            for tri in itertools.combinations(ts, 3): cl += [[-x for x in tri], list(tri)]
def links_ok(chosen):
    bad = []
    for v in range(12):
        adj = collections.defaultdict(set)
        for t in chosen:
            if v in t:
                a, b = [u for u in t if u != v]; adj[a].add(b); adj[b].add(a)
        start = next(iter(adj)); seen = {start}; st = [start]
        while st:
            x = st.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        if len(seen) != 8: bad.append(v)
    return bad
def orientable(T):
    E = collections.defaultdict(list)
    for i, t in enumerate(T):
        for u, v in itertools.combinations(t, 2): E[frozenset((u, v))].append(i)
    o = {0: T[0]}; st = [0]
    def dirs(t, u, v):
        k = t.index(u); return 1 if t[(k + 1) % 3] == v else -1
    while st:
        i = st.pop()
        for u, v in itertools.combinations(T[i], 2):
            for j in E[frozenset((u, v))]:
                if j == i: continue
                want = -dirs(o[i], u, v)
                tj = T[j] if dirs(T[j], u, v) == want else (T[j][1], T[j][0], T[j][2])
                if j not in o: o[j] = tj; st.append(j)
                elif dirs(o[j], u, v) != want: return False
    return True
found = {}; tries = 0
with Minisat22(bootstrap_with=cl) as so:
    while so.solve() and tries < 5000 and len(found) < 2:
        tries += 1
        chosen = [TR[x - 1] for x in so.get_model() if 0 < x <= 64]
        bad = links_ok(chosen)
        if bad:
            for v in bad: so.add_clause([-tv[t] for t in chosen if v in t])
            continue
        kind = 'orientable' if orientable(chosen) else 'non-orientable'
        if kind not in found: found[kind] = chosen
        so.add_clause([-tv[t] for t in chosen])
line('B3: SAT tries %d; surfaces found: %s' % (tries, ', '.join(sorted(found)) or 'none'))
check('B3', 'orientable' in found)
for kind, chosen in sorted(found.items()):
    S = surface(chosen)
    Echar = len(S['V']) - len(S['E']) + len(S['T'])
    fc, ac = counts(S); fz, at = sat_fused(S), sat_attracted(S)
    line('B3 %s: %d points, %d edges, %d triangles (Euler %d), every point %s; fused %d (SAT %s), attracted %d (SAT %s)'
         % (kind, len(S['V']), len(S['E']), len(S['T']), Echar, sorted(set(S['deg'].values())), fc, fz, ac, at))
    check('B3', S['closed'] and fc > 0 and fz, kind)
    if kind == 'orientable': check('B3', ac == fc and at, kind)

# ---- C1: the reduction against the documents' rule ----
for name, S in (('octahedron', octa), ('star of 4', surface(grow(lambda L: 4, 1)[0])),
                ('star of 6', surface(grow(lambda L: 6, 1)[0])), ('star of 8', surface(grow(lambda L: 8, 1)[0])),
                ('first torus with any', first_torus)):
    if S is None: continue
    red, satn = counts(S)[1], sat_attracted(S, count=True)
    line('C1 %s: attracted by reduction %d, by SAT enumeration %d' % (name, red, satn)); check('C1', red == satn, name)
line()
for n in ('C0', 'C1', 'A0', 'A1', 'A2', 'B1', 'B2a', 'B2b', 'B2c', 'B2d', 'B3'):
    line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
with open(os.path.join(HERE, 'results', 'polarity_geometries.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

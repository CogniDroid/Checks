# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("What folding allows": fused signs with opposite
# corners reversed; "Curved points": what decides attracted signs on a closed surface is open).
# Written on 2 Jan 2027. Predictions written here before the first run; the double cover and the bijection are mine. A
# test of its own: it imports nothing from one_sided.py and reads none of its results; the surfaces are built again.
#
# Double cover (my construction): a closed triangulated surface S with an even number of triangles at every point. Take
# two copies of every triangle, of colour 0 and 1, and glue copies across each shared edge so that the colours
# alternate. Going round a point, the colours alternate and (the count being even) come back, so each point of S has two
# lifts; the result S~ always takes two alternating colours, and the swap (every lift to the other lift of the same
# point) reverses them. S~ falls into two copies of S exactly when S itself takes two alternating colours.
# Bijection (by hand): attracted signs on S with the triangle rule correspond one to one with fused signs on S~ (one
# sign per point) with the triangle rule that the swap reverses (the sign at the other lift is the opposite one): the
# corner sign of a colour-c copy is (-1)^c times its corner's corner sign in S. Where S takes two colours, such signs
# are fused signs on one copy (the disguise of "What folding allows").
# Centrally symmetric spheres (the swap being the opposite-point map): the double pyramid on a 2k-gon, and the
# octahedron and the double pyramids with every face cut into f*f triangles. Folding such a sphere by the opposite-point
# map gives a projective plane (not always one with distinct triangles, so its attracted signs are counted on the
# sphere, through the bijection, where the folded surface has an even count at every point).
# By hand, double pyramid: with N and S = -N, the two triangles on a base edge forbid two equal neighbours on the base,
# so the base alternates; alternation reverses opposite points exactly when k is odd; then 2 * 2 = 4 arrangements.
# Predictions (written before the first run).
#  C0. (method) For every surface built: S~ takes two alternating colours; S~ has twice the points, twice the triangles,
#      Euler number twice that of S; it falls into two parts exactly when S takes two colours.
#  B0. (the bijection) For every surface of one_sided.py's families (tori, octahedra cut 4 and 9 per face, Klein bottles
#      I and II, projective planes from the cut octahedra, the two surfaces on K4,4,4): the attracted signs of S, counted
#      on S, equal the fused signs on S~ reversed by the swap, in number (up to 20 points) and in existence (SAT).
#  B1. Double pyramids on a 2k-gon, k = 2 to 7: fused signs reversed by the opposite-point map exist exactly for k odd,
#      4 of them; so the projective planes folded from the double pyramids with k odd carry attracted signs, 4 of them.
#  B2. Octahedra cut f*f per face, f = 1 to 4: none (so their projective planes carry none, as found before).
#  B3. (a guess, after the zooming of section 1) Double pyramids with faces cut f*f: for f = 2 as for f = 1 (exactly for
#      k odd); for f = 3, none.
# Outcome (first run): B0, B1, B2 held; B3 FAILED; C0 failed by a script error (its colour check looked at one part
# only, so it failed for every cover in two parts, that is for every S that takes two colours). B0: the two counts agree
# on all 21 surfaces (44, 136, 400 on the Klein bottles I; 0 on the projective planes and the one-sided K4,4,4 surface).
# B1: 4 for k = 3, 5, 7, none for k = 2, 4, 6. B2: none for f = 1 to 4. B3: for f = 2 exactly for k odd (104 for k = 3,
# 1,048 for k = 5); for f = 3 they still exist for k = 3 and 5 (the guess was wrong).
# Changed after the first run, before the second: the colour check goes through every part. Nothing else changed.
# Outcome (second run): C0, B0, B1, B2 held; B3 FAILED as in the first run (for f = 3 the reversed signs remain for k = 3
# and 5; for k = 2 and 4 none at f = 2 or 3). So a projective plane folded from the double pyramid on a 2k-gon carries
# attracted signs exactly when k is odd (the six-sided, cube-root stage of section 1 and its like), and keeps them with
# every face cut in 4 or 9; those folded from the octahedron, cut or not, carry none.
# Writes results/double_cover.txt.
import os, itertools, collections
import numpy as np
from pysat.solvers import Minisat22
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))

# ---------- surfaces (written out again) ----------
def closed_surface(tris):
    T = list({frozenset(t) for t in tris})
    if any(len(t) != 3 for t in T): return None
    T = [tuple(sorted(t, key=repr)) for t in T]
    E = collections.defaultdict(list)
    for i, t in enumerate(T):
        for e in itertools.combinations(t, 2): E[frozenset(e)].append(i)
    if any(len(x) != 2 for x in E.values()): return None
    V = sorted({u for t in T for u in t}, key=repr)
    for v in V:
        adj = collections.defaultdict(set)
        for t in T:
            if v in t:
                a, b = [u for u in t if u != v]; adj[a].add(b); adj[b].add(a)
        s0 = next(iter(adj)); seen = {s0}; st = [s0]
        while st:
            x = st.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        if len(seen) != len(adj): return None
    return {'T': T, 'E': E, 'V': V, 'deg': collections.Counter(u for t in T for u in t)}
def two_colours(T, E):
    col = {}
    for s0 in range(len(T)):
        if s0 in col: continue
        col[s0] = 0; st = [s0]
        while st:
            i = st.pop()
            for e in itertools.combinations(T[i], 2):
                for j in E[frozenset(e)]:
                    if j == i: continue
                    if j not in col: col[j] = 1 - col[i]; st.append(j)
                    elif col[j] == col[i]: return False
    return True
def parts(T, E):
    seen = set(); k = 0
    for s in range(len(T)):
        if s in seen: continue
        k += 1; seen.add(s); st = [s]
        while st:
            i = st.pop()
            for e in itertools.combinations(T[i], 2):
                for j in E[frozenset(e)]:
                    if j not in seen: seen.add(j); st.append(j)
    return k
def quotient(rep, span):
    tris = []
    for a in range(-span, span):
        for b in range(-span, span):
            z = (a, b)
            for t in ([z, (a + 1, b), (a, b + 1)], [(a + 1, b), (a, b + 1), (a + 1, b + 1)]):
                tris.append(tuple(rep(p) for p in t))
    return closed_surface(tris)
def torus(n, s, m):
    def rep(p):
        a, b = p; bb = b % m; a = a - s * ((b - bb) // m); return (a % n, bb)
    return quotient(rep, 3 * (n + m + 4))
def klein_along(t, k):
    def red(p):
        a, b = p; q = b // (2 * k); a, b = a + q * k, b - 2 * k * q; return (a % (2 * t), b)
    def g(p): a, b = p; return (a + b + t, -b)
    return quotient(lambda p: min(red(p), red(g(p))), 3 * (2 * t + 2 * k + 4))
def klein_across(n, h):
    def red(p):
        a, b = p; q = b // (4 * h); a, b = a + 2 * h * q, b - 4 * h * q; return (a % n, b)
    def g(p): a, b = p; return (-a - b - h, b + 2 * h)
    return quotient(lambda p: min(red(p), red(g(p))), 3 * (n + 4 * h + 4))
OCT = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]
def cut_octahedron(f, fold):
    faces = [(a, b, c) for a in (0, 3) for b in (1, 4) for c in (2, 5)]
    def pt(F, i, j):
        a, b, c = (OCT[x] for x in F); k = f - i - j
        p = tuple(i * a[d] + j * b[d] + k * c[d] for d in range(3))
        return max(p, tuple(-x for x in p)) if fold else p
    tris = []
    for F in faces:
        for i in range(f):
            for j in range(f - i):
                tris.append((pt(F, i, j), pt(F, i + 1, j), pt(F, i, j + 1)))
                if i + j < f - 1: tris.append((pt(F, i + 1, j), pt(F, i, j + 1), pt(F, i + 1, j + 1)))
    if fold:
        T = list({frozenset(t) for t in tris})
        return closed_surface([tuple(t) for t in T]) if len(T) * 2 == len(tris) else None
    return closed_surface(tris)
def two_sided(S):
    T, E = S['T'], S['E']
    def d(t, u, v):
        k = t.index(u); return 1 if t[(k + 1) % 3] == v else -1
    o = {0: T[0]}; st = [0]
    while st:
        i = st.pop()
        for u, v in itertools.combinations(T[i], 2):
            for j in E[frozenset((u, v))]:
                if j == i: continue
                want = -d(o[i], u, v)
                tj = T[j] if d(T[j], u, v) == want else (T[j][1], T[j][0], T[j][2])
                if j not in o: o[j] = tj; st.append(j)
                elif d(o[j], u, v) != want: return False
    return True
def three_groups():
    G = [range(0, 4), range(4, 8), range(8, 12)]
    TR = list(itertools.product(*G)); tv = {t: k + 1 for k, t in enumerate(TR)}
    cl = []
    for g1, g2 in ((0, 1), (0, 2), (1, 2)):
        for a in G[g1]:
            for b in G[g2]:
                ts = [tv[t] for t in TR if a in t and b in t]
                for tri in itertools.combinations(ts, 3): cl += [[-x for x in tri], list(tri)]
    found = {}
    with Minisat22(bootstrap_with=cl) as so:
        tries = 0
        while so.solve() and tries < 5000 and len(found) < 2:
            tries += 1
            chosen = [TR[x - 1] for x in so.get_model() if 0 < x <= 64]
            S = closed_surface(chosen)
            if S is None: so.add_clause([-tv[t] for t in chosen]); continue
            found.setdefault('two-sided' if two_sided(S) else 'one-sided', S); so.add_clause([-tv[t] for t in chosen])
    return found

# ---------- the double cover and the two counts ----------
def fan_parity(T, E, v):
    """Parity of each triangle round v (alternating); None if the ring is odd."""
    ring = [i for i, t in enumerate(T) if v in t]
    par = {ring[0]: 0}; st = [ring[0]]
    while st:
        i = st.pop()
        for u in T[i]:
            if u == v: continue
            for j in E[frozenset((u, v))]:
                if j == i: continue
                if j not in par: par[j] = 1 - par[i]; st.append(j)
                elif par[j] == par[i]: return None
    return par
def cover(S):
    """Triangles of S~ as triples of lifts (v, s), and the swap."""
    T, E = S['T'], S['E']
    par = {v: fan_parity(T, E, v) for v in S['V']}
    if any(p is None for p in par.values()): return None
    tris = []
    for i, t in enumerate(T):
        for c in (0, 1):
            tris.append(tuple((v, c ^ par[v][i]) for v in t))
    return tris
def tri_struct(tris):
    T = [tuple(t) for t in tris]; E = collections.defaultdict(list)
    for i, t in enumerate(T):
        for e in itertools.combinations(t, 2): E[frozenset(e)].append(i)
    return T, E
def swap(x): return (x[0], 1 - x[1])
def odd_fused(tris, count_too):
    """Fused signs with the triangle rule on a cover, reversed by the swap: (exists, count or None)."""
    reps = sorted({min(x, swap(x)) for t in tris for x in t}, key=repr); idx = {r: k for k, r in enumerate(reps)}
    def lit(x):
        r = min(x, swap(x)); return (idx[r] + 1) * (1 if x == r else -1)
    cl = []
    for t in tris:
        ls = [lit(x) for x in t]; cl.append(ls); cl.append([-l for l in ls])
    with Minisat22(bootstrap_with=cl) as so: ex = so.solve()
    cnt = None
    if count_too and len(reps) <= 22:
        n = len(reps); X = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.int8) * 2 - 1
        good = np.ones(2 ** n, bool)
        for t in tris:
            s = sum(X[:, abs(lit(x)) - 1] * (1 if lit(x) > 0 else -1) for x in t); good &= np.abs(s) != 3
        cnt = int(good.sum())
    return ex, cnt
def attracted_on_S(S, count_too):
    """Attracted signs counted on S itself: one sign per point, corner signs alternating round it (fan parity)."""
    T, E, V = S['T'], S['E'], S['V']; idx = {u: k for k, u in enumerate(V)}
    par = {v: fan_parity(T, E, v) for v in V}
    cl = []
    for i, t in enumerate(T):
        ls = [(idx[u] + 1) * (1 if par[u][i] == 0 else -1) for u in t]; cl.append(ls); cl.append([-l for l in ls])
    with Minisat22(bootstrap_with=cl) as so: ex = so.solve()
    cnt = None
    if count_too and len(V) <= 20:
        n = len(V); X = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.int8) * 2 - 1
        good = np.ones(2 ** n, bool)
        for i, t in enumerate(T):
            s = sum(X[:, idx[u]] * (1 if par[u][i] == 0 else -1) for u in t); good &= np.abs(s) != 3
        cnt = int(good.sum())
    return ex, cnt

# ---------- B0 and C0 on the surfaces of one_sided.py's families ----------
line('B0 the bijection, on surfaces built again')
surfaces = []
for n, s, m in ((3, 0, 3), (4, 1, 2), (3, 1, 3), (5, 1, 2), (4, 2, 4)):
    S = torus(n, s, m)
    if S: surfaces.append(('torus n=%d s=%d m=%d' % (n, s, m), S))
for f in (2, 3): surfaces.append(('octahedron cut %d per face' % (f * f), cut_octahedron(f, False)))
def klein_ok(S, npts):
    return S is not None and len(S['V']) == npts and len(S['V']) - len(S['E']) + len(S['T']) == 0 and not two_sided(S)
for t in (3, 4):
    for k in (2, 3):
        S = klein_along(t, k)
        if klein_ok(S, 2 * t * k): surfaces.append(('Klein (I) t=%d k=%d' % (t, k), S))
for n in (3, 4, 5):
    S = klein_across(n, 2)
    if klein_ok(S, 4 * n): surfaces.append(('Klein (II) n=%d h=2' % n, S))
for f in (2, 3, 4):
    S = cut_octahedron(f, True)
    if S: surfaces.append(('projective plane from the octahedron cut %d per face' % (f * f), S))
for kind, S in sorted(three_groups().items()): surfaces.append(('%s surface on K4,4,4' % kind, S))
for name, S in surfaces:
    V, E, F = len(S['V']), len(S['E']), len(S['T'])
    tris = cover(S); Tc, Ec = tri_struct(tris)
    Vc = len({x for t in tris for x in t}); Ecn = len(Ec)
    col_S = two_colours(S['T'], S['E']); col_c = two_colours(Tc, Ec); k = parts(Tc, Ec)
    check('C0', col_c and Vc == 2 * V and len(Tc) == 2 * F and Vc - Ecn + len(Tc) == 2 * (V - E + F)
          and (k == 2) == col_S and k in (1, 2), name)
    a_ex, a_n = attracted_on_S(S, True); o_ex, o_n = odd_fused(tris, True)
    line('  %s: %d points, Euler %d, two colours %s; cover: %d points, Euler %d, %d part(s); attracted on S %s%s; '
         'reversed fused on the cover %s%s' % (name, V, V - E + F, col_S, Vc, Vc - Ecn + len(Tc), k, a_ex,
         '' if a_n is None else ' (%d)' % a_n, o_ex, '' if o_n is None else ' (%d)' % o_n))
    check('B0', a_ex == o_ex and (a_n is None or o_n is None or a_n == o_n), name)

# ---------- centrally symmetric spheres ----------
def bipyramid(k):
    N, Sp = ('N', 0), ('N', 1)
    B = [(('B', i % k), (i // k) % 2) for i in range(2 * k)]    # B_i and B_{i+k} are the two lifts of one point
    tris = []
    for i in range(2 * k):
        tris.append((N, B[i], B[(i + 1) % (2 * k)])); tris.append((Sp, B[i], B[(i + 1) % (2 * k)]))
    return tris
def octa_sphere(f):
    S = cut_octahedron(f, False)
    def key(p):
        q = max(p, tuple(-x for x in p)); return (q, 0 if p == q else 1)
    return [tuple(key(p) for p in t) for t in S['T']]
def subdivide(tris, f):
    """Every triangle cut into f*f; new points as sorted (vertex, weight) pairs, lifts kept by the swap."""
    def pt(a, b, c, i, j):
        k = f - i - j; w = collections.Counter()
        for v, m in ((a, i), (b, j), (c, k)):
            if m: w[v] += m
        base = tuple(sorted(w.items(), key=repr))
        flip = tuple(sorted(((swap(v), m) for v, m in base), key=repr))
        r = min(base, flip, key=repr)
        return (r, 0 if base == r else 1)
    out_t = []
    for a, b, c in tris:
        for i in range(f):
            for j in range(f - i):
                out_t.append((pt(a, b, c, i, j), pt(a, b, c, i + 1, j), pt(a, b, c, i, j + 1)))
                if i + j < f - 1: out_t.append((pt(a, b, c, i + 1, j), pt(a, b, c, i, j + 1), pt(a, b, c, i + 1, j + 1)))
    return out_t
def sphere_report(name, tris):
    T, E = tri_struct(tris)
    pts = {x for t in tris for x in t}; deg = collections.Counter(x for t in tris for x in t)
    closed = all(len(v) == 2 for v in E.values()); euler = len(pts) - len(E) + len(T)
    sw_ok = all(swap(x) in pts for x in pts) and {frozenset(map(swap, t)) for t in tris} == {frozenset(t) for t in tris}
    even = all(d % 2 == 0 for d in deg.values())
    ex, cnt = odd_fused(tris, True)
    line('  %s: %d points, Euler %d, every edge in two %s, opposite-point map a symmetry %s, counts even %s, two colours %s; '
         'fused signs reversed by it: %s%s' % (name, len(pts), euler, closed, sw_ok, even, two_colours(T, E), ex,
         '' if cnt is None else ' (%d)' % cnt))
    check('C0', closed and euler == 2 and sw_ok, name)
    return ex, cnt, even
line(); line('B1 double pyramids on a 2k-gon')
for k in range(2, 8):
    ex, cnt, even = sphere_report('double pyramid k=%d' % k, bipyramid(k))
    check('B1', ex == (k % 2 == 1) and (cnt is None or cnt == (4 if k % 2 else 0)), 'k=%d' % k)
line(); line('B2 octahedra cut f*f per face')
for f in (1, 2, 3, 4):
    ex, cnt, even = sphere_report('octahedron f=%d' % f, octa_sphere(f))
    check('B2', not ex, 'f=%d' % f)
line(); line('B3 double pyramids with faces cut f*f')
for k in (2, 3, 4, 5):
    for f in (2, 3):
        ex, cnt, even = sphere_report('double pyramid k=%d cut f=%d' % (k, f), subdivide(bipyramid(k), f))
        want = (k % 2 == 1) if f == 2 else False
        check('B3', ex == want, 'k=%d f=%d' % (k, f))
line()
for n in ('C0', 'B0', 'B1', 'B2', 'B3'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'double_cover.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1, "What folding allows" (attracted signs need an
# even number of triangles at each corner; where allowed, attracted = fused in disguise), and the reading of polarity
# as space; follows polarity_geometries.py, where a one-sided surface with eight triangles at every point had fused
# signs but no attracted ones.
# Written on 31 Dec 2026. Predictions written here before the first run; constructions mine. A test of its own: its code
# shares nothing with the earlier scripts.
#
# Question: on a closed surface where every point has an even count, what decides whether attracted signs exist: that
# the surface has two sides, or that its triangles take two alternating colours (neighbours across an edge always
# different)? Signs as in pyramid_signs.py (triangle rule: no triangle with three equal corner signs; attracted: each
# triangle keeps its own corner signs, reversed at both ends of a shared edge; fused: shared corners carry one sign).
# Surfaces (all closed, every point an even count; each checked to be a true triangulation):
#  two-sided: grid tori (the grid modulo two shifts); the octahedron cut into 4 and 9 per face; a genus-3 surface on
#    the graph with three groups of four points (32 triangles, eight at every point, found by SAT);
#  one-sided: flat Klein bottles of two families, the grid modulo a shift and a glide: (I) the glide's mirror runs along
#    a grid line, which turns up triangles into down ones; (II) the mirror runs across the grid lines, which keeps up
#    triangles up; projective planes, the cut octahedra with each point glued to its opposite; a one-sided surface on
#    the same graph of three groups (found by SAT).
# Predictions.
#  O1. (by hand) Wherever the triangles take two alternating colours, attracted signs exist exactly where fused ones
#      do, with equal counts.
#  O2. Klein bottles (I): the triangles cannot take two alternating colours, and there are no attracted signs.
#  O3. Klein bottles (II): one-sided, yet the triangles take two alternating colours (up and down), so attracted signs
#      exist with the count of the fused ones. If so, two sides is not what decides; the alternating colouring is.
#  O4. Projective planes from the cut octahedra: the opposite-point map exchanges the octahedron's two colours of
#      triangles, so no alternating colouring, and no attracted signs.
#  O5. The one-sided surface on the three groups: no alternating colouring.
#  O6. (the guess, over every surface here) Attracted signs exist exactly where the triangles take two alternating
#      colours and fused signs exist.
# Outcome (first run, predictions untouched): O1, O3, O4, O5 held; O2 and O6 failed, and "even" failed.
#  The script: the Klein quotient (I) with t = 2, k = 1 collapsed to a tetrahedron (4 points, Euler 2, two-sided, every
#  point 3), not a Klein bottle; that alone failed "even" and one O2 line.
#  The prediction: the Klein bottles (I) with t = 3 and 4 are one-sided, their triangles cannot take two alternating
#  colours, and still they have attracted signs (counts 44, 136, 400 against fused 116, 836, 306; SAT by the
#  documents' rule agrees). So neither two sides nor the alternating colouring decides; O2 and O6 were wrong.
# Changed after the first run, before the second: a Klein quotient is kept only if it is one-sided with Euler
# characteristic 0 and the expected number of points (2tk, 2nh); the others are listed.
# Outcome (second run): "even", O1, O3, O4, O5 held; O2 and O6 failed as in the first run (the prediction, not the
# script). Wherever the triangles take two alternating colours, attracted = fused in count, one-sided Klein bottles (II)
# included; where they cannot, attracted signs exist on the Klein bottles (I), with counts unlike the fused ones, and
# not on the projective planes or the one-sided surface on the three groups. What decides in that case is Open.
# Writes results/one_sided.txt.
import os, itertools, collections
import numpy as np
from pysat.solvers import Minisat22
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))

def closed_surface(tris):
    """Distinct triangles of distinct points; every edge in two; every point's triangles one ring. Else None."""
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
    deg = collections.Counter(u for t in T for u in t)
    return {'T': T, 'E': E, 'V': V, 'deg': deg}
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
def two_colours(S):
    col = {0: 0}; st = [0]
    while st:
        i = st.pop()
        for e in itertools.combinations(S['T'][i], 2):
            for j in S['E'][frozenset(e)]:
                if j == i: continue
                if j not in col: col[j] = 1 - col[i]; st.append(j)
                elif col[j] == col[i]: return False
    return True
def nae(cl, lits): cl.append(list(lits)); cl.append([-l for l in lits])
def sat(S, mode):
    cl, var = [], {}
    def v(x):
        if x not in var: var[x] = len(var) + 1
        return var[x]
    for i, t in enumerate(S['T']): nae(cl, [v((i, u) if mode == 'attracted' else u) for u in t])
    if mode == 'attracted':
        for e, (i, j) in S['E'].items():
            for u in e: a, b = v((i, u)), v((j, u)); cl += [[a, b], [-a, -b]]
    with Minisat22(bootstrap_with=cl) as so: return so.solve()
def count(S, mode):
    """Fused: every sign per point. Attracted: one sign per point, the corner signs alternating round it."""
    V = S['V']; n = len(V); idx = {u: k for k, u in enumerate(V)}
    X = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.int8) * 2 - 1
    eps = {}
    if mode == 'attracted':
        for v in V:
            ring = [i for i, t in enumerate(S['T']) if v in t]
            nb = collections.defaultdict(list)
            for i in ring:
                for u in S['T'][i]:
                    if u != v: nb[u].append(i)
            seen = {ring[0]: 1}; st = [ring[0]]
            while st:
                i = st.pop()
                for u in S['T'][i]:
                    if u == v: continue
                    for j in nb[u]:
                        if j == i: continue
                        if j not in seen: seen[j] = -seen[i]; st.append(j)
                        elif seen[j] == seen[i]: return 0
            for i, s in seen.items(): eps[(i, v)] = s
    good = np.ones(2 ** n, bool)
    for i, t in enumerate(S['T']):
        s = sum(X[:, idx[u]] * (eps[(i, u)] if mode == 'attracted' else 1) for u in t); good &= np.abs(s) != 3
    return int(good.sum())
def rot60(p): return (-p[1], p[0] + p[1])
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
    """(I) glide: mirror along a grid line (y -> -y), then a shift t along it; shift k*(-1, 2) across it."""
    def red(p):
        a, b = p; q = b // (2 * k); a, b = a + q * k, b - 2 * k * q; return (a % (2 * t), b)
    def g(p): a, b = p; return (a + b + t, -b)
    def rep(p): return min(red(p), red(g(p)))
    return quotient(rep, 3 * (2 * t + 2 * k + 4))
def klein_across(n, h):
    """(II) glide: mirror across the grid lines (x -> -x), then a shift h*(-1, 2) along the mirror; shift (n, 0)."""
    def red(p):
        a, b = p; q = b // (4 * h); a, b = a + 2 * h * q, b - 4 * h * q; return (a % n, b)
    def g(p): a, b = p; return (-a - b - h, b + 2 * h)
    def rep(p): return min(red(p), red(g(p)))
    return quotient(rep, 3 * (n + 4 * h + 4))
def cut_octahedron(f, fold):
    A = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]
    faces = [(a, b, c) for a in (0, 3) for b in (1, 4) for c in (2, 5)]
    def pt(F, i, j):
        a, b, c = (A[x] for x in F); k = f - i - j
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
            if S is None:
                so.add_clause([-tv[t] for t in chosen]); continue
            kind = 'two-sided' if two_sided(S) else 'one-sided'
            found.setdefault(kind, S); so.add_clause([-tv[t] for t in chosen])
    return found
surfaces = []
for n, s, m in ((3, 0, 3), (4, 1, 2), (3, 1, 3), (5, 1, 2), (4, 2, 4)):
    S = torus(n, s, m)
    if S: surfaces.append(('torus n=%d s=%d m=%d' % (n, s, m), 'torus', S))
for f in (2, 3):
    surfaces.append(('octahedron cut %d per face' % (f * f), 'sphere', cut_octahedron(f, False)))
left_out = []
def klein_ok(S, npts):
    return S is not None and len(S['V']) == npts and len(S['V']) - len(S['E']) + len(S['T']) == 0 and not two_sided(S)
for t in (2, 3, 4):
    for k in (1, 2, 3):
        S = klein_along(t, k)
        if klein_ok(S, 2 * t * k): surfaces.append(('Klein (I) t=%d k=%d' % (t, k), 'klein I', S))
        else: left_out.append('Klein (I) t=%d k=%d' % (t, k))
for n in (3, 4, 5, 6, 7):
    for h in (1, 2):
        S = klein_across(n, h)
        if klein_ok(S, 2 * n * h): surfaces.append(('Klein (II) n=%d h=%d' % (n, h), 'klein II', S))
        else: left_out.append('Klein (II) n=%d h=%d' % (n, h))
for f in (2, 3, 4):
    S = cut_octahedron(f, True)
    if S: surfaces.append(('projective plane from the octahedron cut %d per face' % (f * f), 'projective', S))
for kind, S in sorted(three_groups().items()):
    surfaces.append(('%s surface on the three groups' % kind, 'groups ' + kind, S))
for name, fam, S in surfaces:
    V, E, F = len(S['V']), len(S['E']), len(S['T'])
    sides, colours = two_sided(S), two_colours(S)
    even = all(d % 2 == 0 for d in S['deg'].values())
    fz, at = sat(S, 'fused'), sat(S, 'attracted')
    if V <= 20: fc, ac = count(S, 'fused'), count(S, 'attracted'); cnt = '; counts fused %d, attracted %d' % (fc, ac)
    else: fc = ac = None; cnt = ''
    line('%s: %d points, Euler %d, %s, counts at the points %s; two alternating colours %s; fused %s, attracted %s%s'
         % (name, V, V - E + F, 'two-sided' if sides else 'one-sided', sorted(set(S['deg'].values())), colours, fz, at, cnt))
    check('even', even, name)
    if colours:
        check('O1', at == fz and (fc is None or fc == ac), name)
    if fam == 'klein I': check('O2', not sides and not colours and not at, name)
    if fam == 'klein II': check('O3', not sides and colours and at == fz and (fc is None or fc == ac), name)
    if fam == 'projective': check('O4', not sides and not colours and not at, name)
    if fam == 'groups one-sided': check('O5', not colours, name)
    check('O6', at == (colours and fz), name)
line('families built: %s' % dict(collections.Counter(fam for _, fam, _ in surfaces)))
line('Klein quotients left out (no true one-sided triangulation with the expected points): %s' % ', '.join(left_out))
line()
for n in ('even', 'O1', 'O2', 'O3', 'O4', 'O5', 'O6'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
with open(os.path.join(HERE, 'results', 'one_sided.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

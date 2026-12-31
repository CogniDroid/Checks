# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1, "What folding allows" (attracted signs need an even number of triangles at each corner), and the reading of polarity as space.
# Points where more or fewer than six triangles meet inside a flat triangle grid: what going round them does to
# direction, place and sign, and where the document's sign rules can still be laid.
# Construction (Volterra's): a point with 6 - m triangles: m wedges of 60 degrees taken out of the flat grid at it, the
# two edges glued; a point with 6 + m: the grid cut along a ray from it and m extra wedges put in. Patches of radius
# 12 (in steps); wedges run to the edge of the patch.
# Going round: a closed walk of triangles, each step across a shared edge. Laid out in the plane step by step (each new
# triangle the reflection of the last across their edge), the first triangle comes back turned and shifted: the turn
# and the shift are read off from that alone. A walk's sign is (-1)^(steps): under the attracted rule each step
# reverses the signs at the shared corners. A lasso goes from a base triangle to the point, once round it
# counterclockwise, and back the same way.
# Sign rules as in pyramid_signs.py: triangle rule = no triangle with three equal corner signs; attracted = each
# triangle keeps its own corner signs, reversed at both ends of a shared edge; fused = shared corners carry one sign.
# Seam (my construction): along chosen edges the attracted rule keeps the signs instead of reversing them.
# Predictions (written before the first run).
#  G1. Going once round a single point with n triangles, counterclockwise, turns by (n - 6)*60 degrees, with no shift
#      left once read about the point, and multiplies the sign by (-1)^n, for n = 4, 5, 7, 8.
#  G2. Round a 5-point and then a 7-point: no turn, a shift that is not zero, sign kept.
#  G3. Round two 5-points in turn: a turn by -120 degrees, sign kept.
#  G4. Two 5-points passed in the two orders: the same turn, different shifts, the same sign.
#  G5. Two 5-7 pairs passed in the two orders: the same result.
#  G6. A single 5-point and a 5-7 pair passed in the two orders: different results.
#  A1. Attracted signs with the triangle rule exist on the flat patch and round a single 4- or 8-point; on a patch with
#      a point of odd count inside, none, unless a seam is added whose number of edges at each inner point is odd
#      exactly at the odd points; with such a seam (shortest, between two odd points, or from one to the edge) they
#      exist.
#  A2. So the 5-5 pair needs a seam, though its curvature adds up, and the 5-7 pair needs one, though its curvature
#      cancels: the signs follow whether each count is odd or even, not the curvature.
#  F1. Fused signs with the triangle rule exist on every patch.
#  C0. (A check of the method.) The turn and shift of two walks in turn are those of the first composed with the second.
# Outcome (first run): all held. Not predicted: round the 5-7 pair, the shift depends on which of its two points is
# passed first ((0, -6) against (6, -6)), while two pairs passed whole give the same, (0, -12), in either order.
# Writes results/curvature_points.txt.
import os, itertools, collections
from pysat.solvers import Minisat22
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))

# Eisenstein coordinates (a, b) = a + b*w, w = e^(i*pi/3); w^2 = w - 1.
def rot(p, k=1):
    a, b = p
    for _ in range(k % 6): a, b = -b, a + b
    return (a, b)
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def cross(p, q): return p[0] * q[1] - p[1] * q[0]       # sign of the plane cross product
def norm(p): return p[0] * p[0] + p[0] * p[1] + p[1] * p[1]
R = 12
def in_patch(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1])) <= R
def lattice_tris(inside):
    T = []
    for a in range(-2 * R - 2, 2 * R + 2):
        for b in range(-2 * R - 2, 2 * R + 2):
            z = (a, b)
            for t in ([z, add(z, (1, 0)), add(z, (0, 1))], [add(z, (1, 0)), add(z, (0, 1)), add(z, (1, 1))]):
                if all(inside(p) for p in t): T.append(t)
    return T
def in_c1(q): return q[0] >= 0 and q[1] >= 0
def in_sub(pts, c, k):
    return all(in_c1(rot(sub(p, c), -k)) for p in pts)

class Surface:
    def __init__(self):
        self.tris = [{'xy': t, 'lab': [('p', p) for p in t]} for t in lattice_tris(in_patch)]
        self.n = 0
    def remove(self, c, k, m):
        """A point with 6 - m triangles at c: the wedge from direction k*60 to (k+m)*60 taken out, edges glued."""
        self.tris = [t for t in self.tris if not (t['xy'] and any(in_sub(t['xy'], c, k + j) for j in range(m)))]
        mp = {}
        for s in range(1, 3 * R):
            far, near = add(c, rot((s, 0), k + m)), add(c, rot((s, 0), k))
            if in_patch(far) and in_patch(near): mp[('p', far)] = ('p', near)
        for t in self.tris: t['lab'] = [mp.get(l, l) for l in t['lab']]
    def insert(self, c, k, m):
        """A point with 6 + m triangles at c: cut along the ray in direction k*60, m wedges put in."""
        self.n += 1; tag = self.n
        ray = {add(c, rot((s, 0), k)): s for s in range(1, 3 * R) if in_patch(add(c, rot((s, 0), k)))}
        for t in self.tris:
            if t['xy'] and in_sub(t['xy'], c, k):
                t['lab'] = [('q', tag, l[1]) if l[0] == 'p' and l[1] in ray else l for l in t['lab']]
        L = R - max(abs(c[0]), abs(c[1]), abs(c[0] + c[1]))
        def lab(q):
            if q == (0, 0): return ('p', c)
            if q[1] == 0 and q[0] > 0:
                p = add(c, rot(q, k)); return ('p', p) if p in ray else ('i', tag, q)
            r = rot(q, -m)
            if r[1] == 0 and r[0] > 0:
                p = add(c, rot(r, k)); return ('q', tag, p) if p in ray else ('i', tag, q)
            return ('i', tag, q)
        def inside(q): return max(abs(q[0]), abs(q[1]), abs(q[0] + q[1])) <= L
        for tri in lattice_tris(inside):
            if any(all(in_c1(rot(q, -j)) for q in tri) for j in range(m)):
                self.tris.append({'xy': None, 'lab': [lab(q) for q in tri]})
    def finish(self):
        self.T = [tuple(t['lab']) for t in self.tris]
        self.edges = collections.defaultdict(list)
        for i, t in enumerate(self.T):
            assert len(set(t)) == 3
            for u, v in itertools.combinations(t, 2): self.edges[frozenset((u, v))].append(i)
        assert all(len(x) <= 2 for x in self.edges.values())
        self.at = collections.defaultdict(list)
        for i, t in enumerate(self.T):
            for u in t: self.at[u].append(i)
        bnd = {u for e, x in self.edges.items() if len(x) == 1 for u in e}
        self.inner = [u for u in self.at if u not in bnd]
        self.deg = {u: len(self.at[u]) for u in self.at}
        self.nb = collections.defaultdict(set)
        for e, x in self.edges.items():
            if len(x) == 2: a, b = x; self.nb[a].add(b); self.nb[b].add(a)
        return self
    def tri_at(self, xy):
        for i, t in enumerate(self.tris):
            if t['xy'] == xy: return i
    def path(self, s, goal):
        prev = {s: None}; dq = collections.deque([s])
        while dq:
            x = dq.popleft()
            if goal(x):
                p = [x]
                while prev[p[-1]] is not None: p.append(prev[p[-1]])
                return p[::-1]
            for y in self.nb[x]:
                if y not in prev: prev[y] = x; dq.append(y)
    def develop(self, walk, start):
        pos = dict(start)
        for i, j in zip(walk, walk[1:]):
            sh = set(self.T[i]) & set(self.T[j]); assert len(sh) == 2
            x = [u for u in self.T[i] if u not in sh][0]; w = [u for u in self.T[j] if u not in sh][0]
            u, v = sh
            pos = {u: pos[u], v: pos[v], w: sub(add(pos[u], pos[v]), pos[x])}
        return pos
    def holonomy(self, walk, t0):
        start = dict(zip(self.T[t0], self.tris[t0]['xy']))
        end = self.develop(walk, start)
        l1, l2, l3 = self.T[t0]
        es, ee = sub(start[l2], start[l1]), sub(end[l2], end[l1])
        m = [k for k in range(6) if rot(es, k) == ee][0]
        sh = sub(end[l1], rot(start[l1], m))
        assert end[l3] == add(rot(start[l3], m), sh)
        return (m, sh)
    def lasso(self, t0, v):
        p = self.path(t0, lambda x: v in self.T[x])
        s = p[-1]
        start = dict(zip(self.T[t0], self.tris[t0]['xy'])); pos = self.develop(p, start)
        self.pv = pos[v]
        a, b = [u for u in self.T[s] if u != v]
        if cross(sub(pos[a], pos[v]), sub(pos[b], pos[v])) < 0: a, b = b, a
        cyc = [s]; cur, e = s, b
        while True:
            nxt = [y for y in self.edges[frozenset((v, e))] if y != cur][0]
            cyc.append(nxt)
            if nxt == s: break
            e = [u for u in self.T[nxt] if u not in (v, e)][0]; cur = nxt
        return p + cyc[1:] + p[::-1][1:]
def comp(h1, h2):
    (m1, t1), (m2, t2) = h1, h2
    return ((m1 + m2) % 6, add(rot(t2, m1), t1))
def turn(m): return (m if m <= 3 else m - 6) * 60
def sign(walk): return (-1) ** (len(walk) - 1)
def centre(h, p):
    """h read about the point p: the shift left after turning about p."""
    m, t = h
    return sub(add(rot(p, m), t), p)
TL, TR, BL, BR = (-5, 3), (1, 3), (-2, -3), (4, -3)
T0xy = [(0, 0), (1, 0), (0, 1)]

def build(spec):
    S = Surface()
    for kind, c, k, m in spec: (S.remove if kind == 'r' else S.insert)(c, k, m)
    return S.finish()
surfaces = {
    'flat': [], 'single 4': [('r', TR, 1, 2)], 'single 5': [('r', TR, 1, 1)],
    'single 7': [('i', TR, 1, 1)], 'single 8': [('i', TR, 1, 2)],
    '5-5 pair': [('r', TL, 2, 1), ('r', TR, 1, 1)], '5-7 pair': [('r', TL, 2, 1), ('i', TR, 1, 1)],
    'two 5-7 pairs': [('r', TL, 2, 1), ('i', TR, 1, 1), ('r', BL, 4, 1), ('i', BR, 5, 1)],
    '5 and a 5-7 pair': [('r', TL, 2, 1), ('i', TR, 1, 1), ('r', BL, 4, 1)],
}
S = {k: build(v) for k, v in surfaces.items()}
for name, s in S.items():
    odd = sorted(s.deg[u] for u in s.inner if s.deg[u] != 6)
    line('%s: %d triangles; inner points not of six: %s' % (name, len(s.T), odd))

# G1
for name, n in (('single 4', 4), ('single 5', 5), ('single 7', 7), ('single 8', 8)):
    s = S[name]; t0 = s.tri_at(T0xy); v = ('p', TR)
    assert s.deg[v] == n
    w = s.lasso(t0, v); h = s.holonomy(w, t0)
    line('G1 %s: once round counterclockwise: turn %d degrees, shift about the point %s, sign %+d'
         % (name, turn(h[0]), centre(h, s.pv), sign(w)))
    check('G1', turn(h[0]) == (n - 6) * 60 and centre(h, s.pv) == (0, 0) and sign(w) == (-1) ** n, name)
def two(s, a, b):
    t0 = s.tri_at(T0xy); wa, wb = s.lasso(t0, ('p', a)), s.lasso(t0, ('p', b))
    ha, hb = s.holonomy(wa, t0), s.holonomy(wb, t0)
    hab, hba = s.holonomy(wa + wb[1:], t0), s.holonomy(wb + wa[1:], t0)
    check('C0', hab == comp(ha, hb) and hba == comp(hb, ha))
    return wa, wb, ha, hb, hab, hba
s = S['5-7 pair']; wa, wb, ha, hb, hab, hba = two(s, TL, TR)
line('G2 5-7 pair: round the 5 then the 7: turn %d, shift %s (length^2 %d), sign %+d; the other order: turn %d, shift %s'
     % (turn(hab[0]), hab[1], norm(hab[1]), sign(wa + wb[1:]), turn(hba[0]), hba[1]))
check('G2', hab[0] == 0 and hab[1] != (0, 0) and sign(wa + wb[1:]) == 1)
s = S['5-5 pair']; wa, wb, ha, hb, hab, hba = two(s, TL, TR)
line('G3/G4 5-5 pair: first then second: turn %d, shift %s; second then first: turn %d, shift %s; signs %+d, %+d'
     % (turn(hab[0]), hab[1], turn(hba[0]), hba[1], sign(wa + wb[1:]), sign(wb + wa[1:])))
check('G3', turn(hab[0]) == -120 and sign(wa + wb[1:]) == 1)
check('G4', hab[0] == hba[0] and hab[1] != hba[1] and sign(wa + wb[1:]) == sign(wb + wa[1:]))
s = S['two 5-7 pairs']; t0 = s.tri_at(T0xy)
P1 = s.lasso(t0, ('p', TL)) + s.lasso(t0, ('p', TR))[1:]; P2 = s.lasso(t0, ('p', BL)) + s.lasso(t0, ('p', BR))[1:]
h12, h21 = s.holonomy(P1 + P2[1:], t0), s.holonomy(P2 + P1[1:], t0)
line('G5 two 5-7 pairs: upper then lower: turn %d, shift %s; lower then upper: turn %d, shift %s; each pair alone: %s, %s'
     % (turn(h12[0]), h12[1], turn(h21[0]), h21[1], s.holonomy(P1, t0), s.holonomy(P2, t0)))
check('G5', h12 == h21)
s = S['5 and a 5-7 pair']; t0 = s.tri_at(T0xy)
P = s.lasso(t0, ('p', TL)) + s.lasso(t0, ('p', TR))[1:]; L5 = s.lasso(t0, ('p', BL))
hPL, hLP = s.holonomy(P + L5[1:], t0), s.holonomy(L5 + P[1:], t0)
line('G6 a 5-point and a 5-7 pair: pair then point: turn %d, shift %s; point then pair: turn %d, shift %s; signs %+d, %+d'
     % (turn(hPL[0]), hPL[1], turn(hLP[0]), hLP[1], sign(P + L5[1:]), sign(L5 + P[1:])))
check('G6', hPL != hLP)

# A1, A2, F1
def nae(cl, lits): cl.append(list(lits)); cl.append([-l for l in lits])
def attracted(s, seam):
    cl, var = [], {}
    def v(x):
        if x not in var: var[x] = len(var) + 1
        return var[x]
    for i, t in enumerate(s.T): nae(cl, [v((i, u)) for u in t])
    for e, x in s.edges.items():
        if len(x) == 2:
            i, j = x
            for u in e:
                a, b = v((i, u)), v((j, u))
                if e in seam: cl += [[a, -b], [-a, b]]
                else: cl += [[a, b], [-a, -b]]
    with Minisat22(bootstrap_with=cl) as so: return so.solve()
def fused(s):
    cl, var = [], {}
    def v(x):
        if x not in var: var[x] = len(var) + 1
        return var[x]
    for t in s.T: nae(cl, [v(u) for u in t])
    with Minisat22(bootstrap_with=cl) as so: return so.solve()
def vpath(s, a, goal):
    adj = collections.defaultdict(set)
    for e in s.edges:
        u, w = tuple(e); adj[u].add(w); adj[w].add(u)
    prev = {a: None}; dq = collections.deque([a])
    while dq:
        x = dq.popleft()
        if goal(x):
            p = [x]
            while prev[p[-1]] is not None: p.append(prev[p[-1]])
            return p[::-1]
        for y in adj[x]:
            if y not in prev: prev[y] = x; dq.append(y)
for name in ('flat', 'single 4', 'single 8', 'single 5', 'single 7', '5-5 pair', '5-7 pair'):
    s = S[name]; odd = [u for u in s.inner if s.deg[u] % 2]
    inner = set(s.inner)
    if len(odd) == 2: p = vpath(s, odd[0], lambda x: x == odd[1])
    elif len(odd) == 1: p = vpath(s, odd[0], lambda x: x not in inner)
    else: p = [odd[0]] if odd else []
    seam = {frozenset(e) for e in zip(p, p[1:])}
    par = all((sum(1 for e in seam if u in e) % 2) == (s.deg[u] % 2) for u in s.inner)
    a0, a1, f = attracted(s, set()), attracted(s, seam) if seam else None, fused(s)
    line('A1 %s: odd inner points %d; attracted without seam %s; seam of %d edges (odd exactly at the odd points %s), '
         'attracted with it %s; fused %s' % (name, len(odd), a0, len(seam), par, a1, f))
    if odd: check('A1', not a0 and par and a1, name)
    else: check('A1', a0, name)
    if name in ('5-5 pair', '5-7 pair'): check('A2', not a0 and a1, name)
    check('F1', f, name)
line()
for n in ('C0', 'G1', 'G2', 'G3', 'G4', 'G5', 'G6', 'A1', 'A2', 'F1'):
    line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
with open(os.path.join(HERE, 'results', 'curvature_points.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

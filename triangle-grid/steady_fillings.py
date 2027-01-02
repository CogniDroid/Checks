# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 ("Both layers, zoomed in": "Signs as bends",
# and the Open item "whether some filling keeps a triangle's reading steady at every level").
# Written on 2 Jan 2027, following other_fillings.py (steady to two levels). The exact forms are mine. Predictions
# written here before the first run. A test of its own: it shares no code or result with the other scripts.
#
# Set-up (written again). One layer, the solid field: b(i, j) = + unless (i - j) mod 3 = 1, one sign per point, up
# triangles carry it, down ones the flip. Level k: the grid of side 1/2^k, points (A, B) = 2^k (x, y); a filling gives
# each point of level k a sign, keeps the signs of level k - 1 at its points, and leaves no small triangle of level k
# with three equal signs. A torus of L x M grid steps, (x, y) ~ (x + L, y) ~ (x + M, y + M), L a multiple of 3.
# Signs as bends: a triangle's curvature = its corner signs added up (down triangles flipped). The reading R_k(t) of a
# triangle t of level j at level k >= j: its level-k pieces' curvatures added up. By hand (other_fillings.py):
# R_k(t) - R_(k-1)(t) = o_t (the signs of the new level-k points on t's sides added up), o_t = +1 up, -1 down.
# Steady: R_k(t) = R_(j+1)(t) for every k > j + 1, that is, the new points on t's sides add up to nothing at each
# level from j + 2 on. The edge rule: on every edge of level k - 2, the two new points of level k have opposite signs
# (by hand: every side of a triangle of level j <= k - 2 is made of edges of level k - 2, so the edge rule makes every
# such triangle steady at level k).
#
# Predictions (written before the first run), for K = 2, 3, 4 levels on the tori 3 x 3 and 6 x 3:
#  S1. (a guess) Some filling keeps every triangle of level 0 steady up to level K.
#  S2. (a guess) Some filling keeps every triangle of every level steady up to level K.
#  S3. (a guess) Some filling obeys the edge rule at every level up to K; (by hand) each such filling is one of S2.
#  S4. (a guess) Some filling is flat at every scale up to K: every triangle of every level j < K reads nothing one
#      level in, and stays steady.
#  S5. (control) The field of section 3 at every level is none of these: it doubles (R_k = 2^k o_t).
# Outcome (first run): all held. S1 to S4 found on both tori at every K asked (3 x 3 up to 4 levels, 6 x 3 up to 3),
# each recounted from the pieces with nothing off, and each edge-rule filling steady as in S2. S5: the field reads
# 1, 2, 4, 8 at levels 0 to 3.
# Added after the first run, before the second (prediction written before the second run):
#  S6. (a guess) On the torus 3 x 3, S2 and S4 still exist with 5 and 6 levels.
# Outcome (second run): stopped by me after about 7 minutes, the search still at work; no result written, so
# results/steady_fillings.txt is the first run's. S6 is not settled by this search. flat_every_scale.py settles S2
# and S4 at every level by a construction (by hand), checked there to five levels on the 3 x 3 torus.
# Writes results/steady_fillings.txt.
import os, itertools, collections, time
from pysat.solvers import Minisat22
from pysat.card import CardEnc, EncType
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
def b(i, j): return -1 if (i - j) % 3 == 1 else 1

def red(P, L, M, k):
    s = 2 ** k; A, B = P; per = s * M
    q = B // per; A, B = A - q * per, B - q * per
    return (A % (s * L), B)
def tris(L, M, k):
    s = 2 ** k; T = []
    for A in range(s * L):
        for B in range(s * M):
            T.append(('u', ((A, B), (A + 1, B), (A, B + 1))))
            T.append(('d', ((A + 1, B), (A, B + 1), (A + 1, B + 1))))
    return T
def new_side_points(t, j, k):
    """New points of level k on the sides of the level-j triangle t (level-j corners), in level-k coordinates."""
    s = 2 ** (k - j); pts = []
    for p, q in itertools.combinations(t, 2):
        for u in range(1, s, 2):
            pts.append((p[0] * s + (q[0] - p[0]) * u, p[1] * s + (q[1] - p[1]) * u))
    return pts
def midpoints(t):
    return [((p[0] + q[0]), (p[1] + q[1])) for p, q in itertools.combinations(t, 2)]   # level-(j+1) coordinates

class Model:
    def __init__(self, L, M, K):
        self.L, self.M, self.K = L, M, K
        self.var = {}; self.top = 0; self.cl = []
        for k in range(0, K + 1):
            s = 2 ** k
            for A in range(s * L):
                for B in range(s * M):
                    self.v(k, (A, B))
        for A in range(L):
            for B in range(M):
                x = self.v(0, (A, B)); self.cl.append([x] if b(A, B) == 1 else [-x])
        for k in range(1, K + 1):
            s = 2 ** k
            for A in range(s * L):
                for B in range(s * M):
                    if A % 2 == 0 and B % 2 == 0:
                        x, y = self.v(k, (A, B)), self.v(k - 1, red((A // 2, B // 2), L, M, k - 1))
                        self.cl += [[-x, y], [x, -y]]
        for k in range(0, K + 1):
            for o, t in tris(L, M, k):
                a = [self.v(k, red(p, L, M, k)) for p in t]
                self.cl += [a, [-x for x in a]]
    def v(self, k, P):
        key = (k, red(P, self.L, self.M, k))
        if key not in self.var: self.top += 1; self.var[key] = self.top
        return self.var[key]
    def sum_equals(self, lits, target):
        n = len(lits)
        if (n + target) % 2 or not 0 <= (n + target) // 2 <= n: self.cl.append([]); return
        enc = CardEnc.equals(lits=lits, bound=(n + target) // 2, top_id=self.top, encoding=EncType.seqcounter)
        self.top = max(self.top, enc.nv); self.cl += enc.clauses
    def steady(self, j_max):
        for j in range(0, j_max + 1):
            for o, t in tris(self.L, self.M, j):
                for k in range(j + 2, self.K + 1):
                    self.sum_equals([self.v(k, P) for P in new_side_points(t, j, k)], 0)
    def edge_rule(self):
        for k in range(2, self.K + 1):
            seen = set()
            for o, t in tris(self.L, self.M, k - 2):
                for p, q in itertools.combinations(t, 2):
                    e = frozenset((red(p, self.L, self.M, k - 2), red(q, self.L, self.M, k - 2)))
                    if e in seen: continue
                    seen.add(e)
                    a = (p[0] * 4 + (q[0] - p[0]), p[1] * 4 + (q[1] - p[1]))
                    c = (p[0] * 4 + 3 * (q[0] - p[0]), p[1] * 4 + 3 * (q[1] - p[1]))
                    x, y = self.v(k, a), self.v(k, c)
                    self.cl += [[x, y], [-x, -y]]
    def flat(self):
        for j in range(0, self.K):
            for o, t in tris(self.L, self.M, j):
                lits = [self.v(j, p) for p in t] + [self.v(j + 1, m) for m in midpoints(t)]
                self.sum_equals(lits, 0)
    def solve(self):
        s = Minisat22(bootstrap_with=self.cl); r = s.solve(); m = s.get_model() if r else None; s.delete()
        return m
def sign(m, mod, k, P): return 1 if m[mod.v(k, P) - 1] > 0 else -1
def reading(m, mod, t, j, k):
    """R_k(t) for t of level j, by adding up the curvatures of its level-k pieces."""
    s = 2 ** (k - j); tot = 0
    o = 'u' if sorted(p[1] for p in t)[0] == sorted(p[1] for p in t)[1] else 'd'
    if o == 'u':
        (i, jj) = t[0]
        base = (i * s, jj * s)
        for A in range(s):
            for B in range(s - A):
                P = (base[0] + A, base[1] + B)
                tot += sum(sign(m, mod, k, Q) for Q in (P, (P[0] + 1, P[1]), (P[0], P[1] + 1)))
                if A + B <= s - 2:
                    tot -= sum(sign(m, mod, k, Q) for Q in ((P[0] + 1, P[1]), (P[0], P[1] + 1), (P[0] + 1, P[1] + 1)))
    else:
        top = (t[2][0] * s, t[2][1] * s)
        for A in range(s):
            for B in range(s - A):
                P = (top[0] - A, top[1] - B)
                tot -= sum(sign(m, mod, k, Q) for Q in ((P[0], P[1] - 1), (P[0] - 1, P[1]), P))
                if A + B <= s - 2:
                    tot += sum(sign(m, mod, k, Q) for Q in ((P[0] - 1, P[1] - 1), (P[0], P[1] - 1), (P[0] - 1, P[1])))
    return tot
def verify(m, mod, j_max, flat=False):
    bad = 0; seen_vals = collections.Counter()
    for j in range(0, j_max + 1):
        for o, t in tris(mod.L, mod.M, j):
            base = reading(m, mod, t, j, j + 1) if j + 1 <= mod.K else None
            for k in range(j + 1, mod.K + 1):
                r = reading(m, mod, t, j, k); seen_vals[(j, r)] += 1
                if r != base: bad += 1
            if flat and base is not None and base != 0: bad += 1
    return bad, seen_vals

res = {}
for L, M in ((3, 3), (6, 3)):
    for K in (2, 3, 4):
        if (L, M) == (6, 3) and K == 4: continue
        t0 = time.time(); row = []
        for name in ('S1', 'S2', 'S3', 'S4'):
            mod = Model(L, M, K)
            if name == 'S1': mod.steady(0); jm = 0
            elif name == 'S2': mod.steady(K - 2); jm = K - 2
            elif name == 'S3': mod.edge_rule(); jm = K - 2
            else: mod.steady(K - 2); mod.flat(); jm = K - 1
            m = mod.solve()
            found = m is not None
            ver = ''
            if found:
                badv, vals = verify(m, mod, max(jm, 0), flat=(name == 'S4'))
                ver = ', recounted: %d off' % badv
                if badv: check(name, False, 'recount %s' % name)
                if name == 'S3':
                    badv2, _ = verify(m, mod, K - 2)
                    ver += ', steady as S2: %s' % (badv2 == 0)
                    if badv2: check('S3', False, 'not steady')
            res[(L, M, K, name)] = found
            row.append('%s %s%s' % (name, found, ver))
        line('torus %d x %d, levels 1-%d: %s (%.0f s)' % (L, M, K, '; '.join(row), time.time() - t0))
# S5 control: the field at every level
for L, M in ((3, 3),):
    K = 3
    mod = Model(L, M, K)
    for k in range(1, K + 1):
        ck = 1 if k % 2 == 0 else 2; s = 2 ** k
        for A in range(s * L):
            for B in range(s * M):
                x = mod.v(k, (A, B)); mod.cl.append([x] if (A - B) % 3 != ck else [-x])
    m = mod.solve()
    vals = sorted({(k, reading(m, mod, t, 0, k) * (1 if o == 'u' else -1)) for o, t in tris(L, M, 0) for k in range(0, K + 1)})
    line('S5 the field at every level, torus 3 x 3: readings o_t R_k of level-0 triangles by level %s' % vals)
    check('S5', m is not None and vals == [(k, 2 ** k) for k in range(K + 1)])
for name in ('S1', 'S2', 'S3', 'S4'):
    check(name, all(res[key] for key in res if key[3] == name))
# S6 (added after the first run)
for K in (5, 6):
    t0 = time.time(); row = []
    for name in ('S2', 'S4'):
        mod = Model(3, 3, K)
        mod.steady(K - 2); jm = K - 2
        if name == 'S4': mod.flat(); jm = K - 1
        m = mod.solve(); found = m is not None; ver = ''
        if found:
            badv, _ = verify(m, mod, jm, flat=(name == 'S4')); ver = ', recounted: %d off' % badv
            if badv: check('S6', False, 'recount')
        check('S6', found, '%s K=%d' % (name, K))
        row.append('%s %s%s' % (name, found, ver))
    line('S6 torus 3 x 3, levels 1-%d: %s (%.0f s)' % (K, '; '.join(row), time.time() - t0))
line()
for n_ in ('S1', 'S2', 'S3', 'S4', 'S5', 'S6'): line('%s: %s' % (n_, 'held' if ok.get(n_, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'steady_fillings.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

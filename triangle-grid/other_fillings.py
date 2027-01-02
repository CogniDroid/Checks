# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 ("Both layers, zoomed in": "Signs as bends",
# and the Open item "the other fillings of the finer grid").
# Written on 2 Jan 2027. bent_triangles.py found that, read as bends, the curvature inside one triangle doubles at each
# zoom, with the field of section 3 giving the new points their signs. Here every filling is allowed: any signs at the
# new points that keep the triangle rule on every small triangle and keep the signs of the level before. The exact
# forms are mine. Predictions written here before the first run. A test of its own: it shares no code or result with
# the other scripts.
#
# Set-up. One layer, the solid field: b(i, j) = + unless (i - j) mod 3 = 1, one sign per point (up triangles carry it,
# down ones the flip). Level k: the grid of side 1/2^k, points (A, B) = 2^k (x, y); a filling f_k gives each point a
# sign, f_k(2P) = f_(k-1)(P), f_0 = b, and no small triangle of level k has three equal signs. On a torus of L x M grid
# steps, (x, y) ~ (x + L, y) ~ (x + M, y + M), L a multiple of 3, so there are no patch edges. Signs as bends: a small
# triangle's curvature = its corner signs added up (up triangles f, down triangles -f), one amount per level. The
# reading of a triangle T of level 0 at level k: R_k(T) = the curvatures of its level-k pieces added up.
# By hand (mine): R_k(T) = R_0(T) + o_T (the signs of the points on T's sides, of levels 1 to k, added up), o_T = +1
# for up and -1 for down, since the inner points of T cancel (two pieces facing opposite ways meet at each) and each
# new point on a side is a corner of two pieces facing as T and one facing the other way.
#
# Predictions (written before the first run):
#  F1. (by hand) Whatever the filling, R_1(T) - R_0(T) = +1 or -1 for every triangle T: the middle of each side always
#      carries a sign, so each side bends there, and the reading changes at the first zoom. So no filling lets a
#      surface carry two levels with straight sides; the doubling of the field is one case of this.
#  F2. (a guess) R_1 takes only the values -2, 0, 2, and some filling has R_1 = 0 for every T (flat one level in).
#  F3. (a guess) With the field of section 3 at level 1 (R_1 = 2 o_T), some level-2 filling has R_2 = R_1 for every T
#      (the reading stays put from level 1 on); and some two-level filling has R_1 = R_2 = 0 for every T.
# Outcome (first run): all held. F1: torus 3 x 3, all 5,832 level-1 fillings; torus 6 x 3, 20,000 (capped): every
# triangle's reading changed by exactly one. F2: o_T R_1 only 0 or 2 (so R_1 only -2, 0, 2); on 3 x 3 one filling has
# 2 everywhere (the field), 8 have 0 everywhere; on 6 x 3 a filling with 0 everywhere exists. F3: on both tori, with the
# field at level 1 a level-2 filling keeps R_2 = R_1 (2 o_T) everywhere, and a two-level filling has R_1 = R_2 = 0.
# By hand (mine), from F1's reason applied at every level: every triangle of every level changes its reading by one
# at the next zoom, so no two levels fit one surface with straight sides, whatever the filling; only the sums over
# larger triangles can stay steady.
# Writes results/other_fillings.txt.
import os, itertools, collections
from pysat.solvers import Minisat22
from pysat.card import CardEnc, EncType
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
def b(i, j): return -1 if (i - j) % 3 == 1 else 1

class Torus:
    def __init__(self, L, M, k):
        self.L, self.M, self.k, self.s = L, M, k, 2 ** k
    def red(self, P):
        A, B = P; per = self.s * self.M
        q = B // per; A, B = A - q * per, B - q * per
        return (A % (self.s * self.L), B)
    def points(self):
        return [(A, B) for A in range(self.s * self.L) for B in range(self.s * self.M)]
    def tris(self):
        T = []
        for A, B in self.points():
            T.append(('u', tuple(self.red(p) for p in ((A, B), (A + 1, B), (A, B + 1)))))
            T.append(('d', tuple(self.red(p) for p in ((A + 1, B), (A, B + 1), (A + 1, B + 1)))))
        return T
def coarse(L, M):
    C = []
    for i in range(L):
        for j in range(M):
            C.append(('u', ((i, j), (i + 1, j), (i, j + 1))))
            C.append(('d', ((i + 1, j), (i, j + 1), (i + 1, j + 1))))
    return C
def side_points(tri, k):
    """Points of level 1..k on the sides of a level-0 triangle, in level-k coordinates (not reduced)."""
    s = 2 ** k; pts = set()
    for p, q in itertools.combinations(tri, 2):
        for t in range(1, s):
            pts.add((p[0] * s + (q[0] - p[0]) * t, p[1] * s + (q[1] - p[1]) * t))
    return pts
def inner_pieces(tri, o, k):
    """Level-k pieces of the level-0 triangle tri, in level-k coordinates (not reduced)."""
    s = 2 ** k
    res = []
    if o == 'u':
        (i, j) = tri[0]
        for A in range(s):
            for B in range(s - A):
                res.append(('u', ((i * s + A, j * s + B), (i * s + A + 1, j * s + B), (i * s + A, j * s + B + 1))))
                if A + B <= s - 2:
                    res.append(('d', ((i * s + A + 1, j * s + B), (i * s + A, j * s + B + 1), (i * s + A + 1, j * s + B + 1))))
    else:
        (i1, j) = tri[0]; i = i1 - 1                           # down (i+1, j), (i, j+1), (i+1, j+1)
        for A in range(s):
            for B in range(s - A):
                P = ((i + 1) * s - A, (j + 1) * s - B)
                res.append(('d', ((P[0], P[1] - 1), (P[0] - 1, P[1]), P)))
                if A + B <= s - 2:
                    res.append(('u', ((P[0] - 1, P[1] - 1), (P[0], P[1] - 1), (P[0] - 1, P[1]))))
    return res

def build(L, M, levels):
    """SAT model for fillings of levels 1..levels on the torus."""
    var = {}; top = [0]
    def v(k, P):
        key = (k, P)
        if key not in var: top[0] += 1; var[key] = top[0]
        return var[key]
    clauses = []
    for k in range(1, levels + 1):
        Tk = Torus(L, M, k)
        for P in Tk.points():
            if P[0] % 2 == 0 and P[1] % 2 == 0:
                if k == 1:
                    i, j = P[0] // 2, P[1] // 2
                    clauses.append([v(1, P) if b(i, j) == 1 else -v(1, P)])
                else:
                    Tp = Torus(L, M, k - 1)
                    Q = Tp.red((P[0] // 2, P[1] // 2))
                    clauses.append([-v(k, P), v(k - 1, Q)]); clauses.append([v(k, P), -v(k - 1, Q)])
        for o, t in Tk.tris():
            a = [v(k, p) for p in t]
            clauses.append(a); clauses.append([-x for x in a])
    return var, v, clauses, top
def lit_sum_equals(lits_signed, target, top, clauses):
    """sum of f over signed literals (f = +1 when the literal is true) equals target."""
    n = len(lits_signed)
    if (n + target) % 2: clauses.append([]); return
    need = (n + target) // 2
    if need < 0 or need > n: clauses.append([]); return
    enc = CardEnc.equals(lits=lits_signed, bound=need, top_id=top[0], encoding=EncType.seqcounter)
    top[0] = max(top[0], enc.nv); clauses.extend(enc.clauses)
def solve(clauses, count_vars=None, cap=1):
    s = Minisat22(bootstrap_with=clauses); n = 0; models = []
    while n < cap and s.solve():
        m = s.get_model(); n += 1; models.append(m)
        if count_vars is None: break
        s.add_clause([-x if m[x - 1] > 0 else x for x in count_vars])
    s.delete(); return n, models
def reading(model, v, L, M, k, tri, o):
    Tk = Torus(L, M, k); tot = 0
    for oo, t in inner_pieces(tri, o, k):
        sg = sum((1 if model[v(k, Tk.red(p)) - 1] > 0 else -1) for p in t)
        tot += sg if oo == 'u' else -sg
    return tot

for L, M in ((3, 3), (6, 3)):
    C = coarse(L, M)
    # ---------- F1, F2: all level-1 fillings (up to a cap) ----------
    var, v, cl, top = build(L, M, 1)
    free = [v(1, P) for P in Torus(L, M, 1).points() if not (P[0] % 2 == 0 and P[1] % 2 == 0)]
    cap = 20000
    n1, models = solve(cl, free, cap)
    bad1 = 0; vals = collections.Counter(); per_model = collections.Counter()
    for m in models:
        pattern = []
        for o, t in C:
            R0 = 1 if o == 'u' else -1                            # an up triangle's own signs add up to +1
            R1 = reading(m, v, L, M, 1, t, o)
            if abs(R1 - R0) != 1: bad1 += 1
            vals[R1] += 1; pattern.append(R1 * (1 if o == 'u' else -1))
        per_model[tuple(sorted(collections.Counter(pattern).items()))] += 1
    line('F1 torus %d x %d: level-1 fillings %d%s; triangles whose reading did not change by exactly 1: %d'
         % (L, M, n1, ' (capped)' if n1 >= cap else '', bad1))
    line('F2 torus %d x %d: values of R_1 over all triangles and fillings %s; fillings by (o_T R_1: how many T) %s'
         % (L, M, dict(sorted(vals.items())), dict(sorted(per_model.items()))))
    check('F1', n1 > 0 and bad1 == 0)
    # flat one level in: R_1 = 0 for every T
    var, v, cl, top = build(L, M, 1)
    for o, t in C:
        lits = [v(1, Torus(L, M, 1).red(p)) for p in side_points(t, 1)]
        lit_sum_equals(lits, -1, top, cl)                         # R_1 = o_T (1 + sum) = 0  <=>  sum = -1
    nflat, mflat = solve(cl)
    line('F2 torus %d x %d: a level-1 filling with R_1 = 0 for every triangle: %s' % (L, M, nflat > 0))
    if nflat:
        m = mflat[0]
        line('    check: readings %s' % sorted({reading(m, v, L, M, 1, t, o) for o, t in C}))
    check('F2', set(vals) <= {-2, 0, 2} and nflat > 0)
    # ---------- F3 ----------
    # (a) field of section 3 at level 1, level 2 with R_2 = R_1 for every T
    var, v, cl, top = build(L, M, 2)
    T1 = Torus(L, M, 1)
    for P in T1.points():
        val = -1 if (P[0] - P[1]) % 3 == 2 else 1
        cl.append([v(1, P) if val == 1 else -v(1, P)])
    T2 = Torus(L, M, 2)
    for o, t in C:
        lits = [v(2, T2.red(p)) for p in side_points(t, 2) if not (p[0] % 2 == 0 and p[1] % 2 == 0)]
        lit_sum_equals(lits, 0, top, cl)                          # the 6 new side points of level 2 add up to 0
    na, ma = solve(cl)
    if na:
        m = ma[0]
        r1 = sorted({(o, reading(m, v, L, M, 1, t, o)) for o, t in C}); r2 = sorted({(o, reading(m, v, L, M, 2, t, o)) for o, t in C})
        line('F3 torus %d x %d: with the field at level 1, a level-2 filling with R_2 = R_1: True; readings level 1 %s, '
             'level 2 %s' % (L, M, r1, r2))
    else:
        line('F3 torus %d x %d: with the field at level 1, a level-2 filling with R_2 = R_1: False' % (L, M))
    # (b) R_1 = R_2 = 0
    var, v, cl, top = build(L, M, 2)
    T1 = Torus(L, M, 1); T2 = Torus(L, M, 2)
    for o, t in C:
        lit_sum_equals([v(1, T1.red(p)) for p in side_points(t, 1)], -1, top, cl)
        lit_sum_equals([v(2, T2.red(p)) for p in side_points(t, 2) if not (p[0] % 2 == 0 and p[1] % 2 == 0)], 0, top, cl)
    nb, mb = solve(cl)
    if nb:
        m = mb[0]
        line('    a two-level filling with R_1 = R_2 = 0: True; readings level 1 %s, level 2 %s'
             % (sorted({reading(m, v, L, M, 1, t, o) for o, t in C}), sorted({reading(m, v, L, M, 2, t, o) for o, t in C})))
    else:
        line('    a two-level filling with R_1 = R_2 = 0: False')
    check('F3', na > 0 and nb > 0)
line()
for n_ in ('F1', 'F2', 'F3'): line('%s: %s' % (n_, 'held' if ok.get(n_, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'other_fillings.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 ("Both layers, zoomed in": "Signs as bends",
# and the Open item "whether some filling keeps a triangle's reading steady at every level").
# Written on 2 Jan 2027, following steady_fillings.py (steady and flat fillings found to six levels by search). Here a
# reason by hand (mine) that a filling flat at every scale exists at every level, and its check. Predictions written
# here before the first run. A test of its own: it shares no code or result with the other scripts.
#
# Set-up (written again). A filling of level j: a sign per point of the grid of side 1/2^j (up triangles carry it, down
# ones the flip), no triangle with three equal signs. Its step: signs for the new points of level j + 1 (the middles of
# the level-j edges), the old points kept. Read as bends, a triangle t of level j reads, one level in, the sum of its
# corner signs and its three middles' signs (times o_t: +1 up, -1 down); flat one level in when that sum is nothing.
# A wall: an edge whose two ends carry different signs. On a torus of L x M grid steps ((x, y) ~ (x + L, y) ~
# (x + M, y + M), L a multiple of 3), starting from the field b(i, j) = + unless (i - j) mod 3 = 1.
#
# The reason by hand (mine):
#  (i) With its own signs, two equal corners and one odd, a triangle is flat one level in with all four pieces keeping
#      the triangle rule exactly when the middle of its side between the equal corners gets the opposite of their
#      sign, and the two sides at its odd corner get one + and one - at their middles. (For + + -: the sum asks for one
#      + among the middles, the - corner's two pieces ask for a + next to it; for - - + the same with signs flipped.)
#  (ii) A side between equal corners asks the same of both its triangles (in the signs of the points, the opposite of
#      its ends), so those middles are fixed.
#  (iii) The walls: every triangle has exactly two, the two sides at its odd corner, so the walls form chains running
#      from a triangle to its neighbour across a wall; neighbours face opposite ways, so a closed chain has an even
#      number of triangles, and "one + and one -" can be met along each chain by alternating, in exactly two ways.
#  (iv) The step keeps the triangle rule on every small triangle, so it is again a filling, and the same step can be
#      taken at the next level. Since a triangle's reading is its pieces' readings added up, a triangle flat one level
#      in stays flat. So a filling flat at every scale, steady at every level, exists (Proved by hand).
# Predictions (written before the first run):
#  P0. (i) checked on one triangle: for each of the six sign patterns and all eight signs of its middles, flat one
#      level in with all four pieces keeping the rule exactly when (i) holds.
#  P1. The flat steps found by a search are exactly the steps of (i) to (iii), from the field (level 0) and from the
#      field of section 3 at level 1 (torus 3 x 3); from a flat step of the field, where the steps are too many to list,
#      every step the search finds (up to 2,000) is one of (i) to (iii).
#  P2. The walls form closed chains, each of an even number of triangles, and there are exactly 2^(number of chains)
#      flat steps; from the field on the 3 x 3 torus: three chains (one round each star centre), 8 steps, the 8 flat
#      fillings other_fillings.py found.
#  P3. Taking one such step at each level, from the field, up to level 5 on the torus 3 x 3 and level 4 on 6 x 3: every
#      level keeps the triangle rule, and every triangle of every level reads nothing from its first zoom on, recounted
#      from the pieces of the last level.
# Outcome (first run): all held. P0: 48 cases, none off. P1/P2 (torus 3 x 3): from the field, 3 chains of 6, 8 steps
# by the rule and by search, the same (the 8 of other_fillings.py); from the field of section 3 at level 1, 12 chains
# of 6, 4,096 steps, the same; from a flat step of the field, 6 chains (three of 10, three of 14), 64 steps, few enough
# to compare in full, the same. P3: 3 x 3 to level 5 (chains 3, 6, 14, 38, 142), 6 x 3 to level 4 (6, 12, 32, 88),
# every level keeps the rule and is flat one level in; 6,138 and 3,060 triangles of the lower levels all read nothing
# at the last level.
# Writes results/flat_every_scale.txt.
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

class Level:
    def __init__(self, L, M, j):
        self.L, self.M, self.j, self.s = L, M, j, 2 ** j
    def red(self, P):
        A, B = P; per = self.s * self.M
        q = B // per; A, B = A - q * per, B - q * per
        return (A % (self.s * self.L), B)
    def points(self): return [(A, B) for A in range(self.s * self.L) for B in range(self.s * self.M)]
    def tris(self):
        for A, B in self.points():
            yield 'u', ((A, B), (A + 1, B), (A, B + 1))
            yield 'd', ((A + 1, B), (A, B + 1), (A + 1, B + 1))
def valid(f, lv):
    return all(len({f[lv.red(p)] for p in t}) > 1 for o, t in lv.tris())
def own(f, lv, o, P): return f[lv.red(P)] if o == 'u' else -f[lv.red(P)]

def walls_and_fixed(f, lv):
    """Middles fixed by (ii); the chains of walls of (iii), each a list of middles in order round the chain."""
    nxt = Level(lv.L, lv.M, lv.j + 1)
    fixed = {}; link = collections.defaultdict(list)
    for o, t in lv.tris():
        sides = list(itertools.combinations(t, 2))
        wall_mids = []
        for p, q in sides:
            m = nxt.red((p[0] + q[0], p[1] + q[1]))
            if f[lv.red(p)] == f[lv.red(q)]: fixed[m] = -f[lv.red(p)]
            else: wall_mids.append(m)
        assert len(wall_mids) == 2
        link[wall_mids[0]].append(wall_mids[1]); link[wall_mids[1]].append(wall_mids[0])
    chains, seen = [], set()
    for s0 in link:
        if s0 in seen: continue
        chain = [s0]; seen.add(s0); prev, cur = None, s0
        while True:
            a, c = link[cur]
            nx = c if a == prev else a
            if prev is None: nx = a
            if nx == s0: break
            chain.append(nx); seen.add(nx); prev, cur = cur, nx
        chains.append(chain)
    return fixed, chains, link
def step_by_rule(f, lv, fixed, chains, choice):
    nxt = Level(lv.L, lv.M, lv.j + 1); g = {}
    for P in nxt.points():
        if P[0] % 2 == 0 and P[1] % 2 == 0: g[P] = f[lv.red((P[0] // 2, P[1] // 2))]
    g.update(fixed)
    for ch, c0 in zip(chains, choice):
        for k, m in enumerate(ch): g[m] = c0 if k % 2 == 0 else -c0
    return g, nxt
def flat_steps_by_search(f, lv, cap=20000):
    nxt = Level(lv.L, lv.M, lv.j + 1)
    var = {}; top = [0]; cl = []
    def v(P):
        P = nxt.red(P)
        if P not in var: top[0] += 1; var[P] = top[0]
        return var[P]
    for P in nxt.points():
        x = v(P)
        if P[0] % 2 == 0 and P[1] % 2 == 0: cl.append([x] if f[lv.red((P[0] // 2, P[1] // 2))] == 1 else [-x])
    for o, t in nxt.tris():
        a = [v(p) for p in t]; cl += [a, [-x for x in a]]
    for o, t in lv.tris():
        lits = [v((2 * p[0], 2 * p[1])) for p in t] + [v((p[0] + q[0], p[1] + q[1])) for p, q in itertools.combinations(t, 2)]
        enc = CardEnc.equals(lits=lits, bound=3, top_id=top[0], encoding=EncType.seqcounter)
        top[0] = max(top[0], enc.nv); cl += enc.clauses
    free = [var[P] for P in nxt.points() if not (P[0] % 2 == 0 and P[1] % 2 == 0)]
    s = Minisat22(bootstrap_with=cl); sols = set()
    while len(sols) < cap and s.solve():
        m = s.get_model()
        sols.add(tuple(sorted((P, 1 if m[var[P] - 1] > 0 else -1) for P in nxt.points() if not (P[0] % 2 == 0 and P[1] % 2 == 0))))
        s.add_clause([-x if m[x - 1] > 0 else x for x in free])
    s.delete(); return sols
def reading(f_last, lvK, t, j):
    """Reading at the last level of the level-j triangle t: its pieces' curvatures added up."""
    s = 2 ** (lvK.j - j); tot = 0
    ys = sorted(p[1] for p in t)
    if ys[0] == ys[1]:
        base = (t[0][0] * s, t[0][1] * s)
        for A in range(s):
            for B in range(s - A):
                P = (base[0] + A, base[1] + B)
                tot += sum(f_last[lvK.red(Q)] for Q in (P, (P[0] + 1, P[1]), (P[0], P[1] + 1)))
                if A + B <= s - 2:
                    tot -= sum(f_last[lvK.red(Q)] for Q in ((P[0] + 1, P[1]), (P[0], P[1] + 1), (P[0] + 1, P[1] + 1)))
    else:
        top = (t[2][0] * s, t[2][1] * s)
        for A in range(s):
            for B in range(s - A):
                P = (top[0] - A, top[1] - B)
                tot -= sum(f_last[lvK.red(Q)] for Q in ((P[0], P[1] - 1), (P[0] - 1, P[1]), P))
                if A + B <= s - 2:
                    tot += sum(f_last[lvK.red(Q)] for Q in ((P[0] - 1, P[1] - 1), (P[0], P[1] - 1), (P[0] - 1, P[1])))
    return tot

def field(L, M, j):
    lv = Level(L, M, j); c = 1 if j % 2 == 0 else 2
    return {P: (-1 if (P[0] - P[1]) % 3 == c else 1) for P in lv.points()}, lv

# ---------- P0 ----------
bad0 = 0; n0 = 0
for corners in itertools.product((1, -1), repeat=3):
    if len(set(corners)) == 1: continue
    c = list(corners)                                   # own signs at corners 0, 1, 2; middles m01, m02, m12
    odd = next(k for k in range(3) if c.count(c[k]) == 1)
    for mids in itertools.product((1, -1), repeat=3):
        m = dict(zip(((0, 1), (0, 2), (1, 2)), mids)); n0 += 1
        pieces = [(c[0], m[(0, 1)], m[(0, 2)]), (c[1], m[(0, 1)], m[(1, 2)]), (c[2], m[(0, 2)], m[(1, 2)]), tuple(mids)]
        flat_ok = sum(c) + sum(mids) == 0 and all(len(set(pc)) > 1 for pc in pieces)
        eq = tuple(k for k in range(3) if k != odd)
        at_odd = [m[tuple(sorted((odd, k)))] for k in eq]
        rule = m[eq] == -c[eq[0]] and at_odd[0] != at_odd[1]
        if flat_ok != rule: bad0 += 1
line('P0 one triangle: %d cases (6 sign patterns x 8 middles), flat with its pieces keeping the rule not the same as (i): %d'
     % (n0, bad0))
check('P0', n0 == 48 and bad0 == 0)
def is_rule_step(sol, fixed, chains):
    g = dict(sol)
    if any(g[m] != v for m, v in fixed.items()): return False
    for ch in chains:
        for k in range(len(ch)):
            if g[ch[k]] == g[ch[(k + 1) % len(ch)]]: return False
    return True

# ---------- P1, P2 ----------
L, M = 3, 3
f0, lv0 = field(L, M, 0)
f1, lv1 = field(L, M, 1)
fixed0, chains0, _ = walls_and_fixed(f0, lv0)
g_flat, _ = step_by_rule(f0, lv0, fixed0, chains0, [1] * len(chains0))
starts = [('the field, level 0', f0, lv0), ('the field of section 3, level 1', f1, lv1), ('a flat step of the field, level 1', g_flat, lv1)]
for name, f, lv in starts:
    assert valid(f, lv)
    fixed, chains, link = walls_and_fixed(f, lv)
    lengths = sorted(len(ch) for ch in chains)
    even = all(n % 2 == 0 for n in lengths)
    if 2 ** len(chains) <= 20000:
        rule_steps = set()
        for choice in itertools.product((1, -1), repeat=len(chains)):
            g, nxt = step_by_rule(f, lv, fixed, chains, choice)
            rule_steps.add(tuple(sorted((P, g[P]) for P in nxt.points() if not (P[0] % 2 == 0 and P[1] % 2 == 0))))
        found = flat_steps_by_search(f, lv)
        same = found == rule_steps
        line('P1/P2 from %s (torus %d x %d): chains %d, their lengths %s, all even %s; flat steps by the rule %d, by '
             'search %d, the same %s' % (name, L, M, len(chains), dict(sorted(collections.Counter(lengths).items())), even,
                                         len(rule_steps), len(found), same))
        check('P1', same)
        check('P2', even and len(rule_steps) == 2 ** len(chains))
    else:
        found = flat_steps_by_search(f, lv, cap=2000)
        all_rule = all(is_rule_step(sol, fixed, chains) for sol in found)
        line('P1/P2 from %s (torus %d x %d): chains %d, their lengths %s, all even %s; 2^%d steps by the rule; of %d '
             'found by search, all of (i) to (iii): %s' % (name, L, M, len(chains), dict(sorted(collections.Counter(lengths).items())),
                                                          even, len(chains), len(found), all_rule))
        check('P1', all_rule and len(found) > 0)
        check('P2', even)
check('P2', len(chains0) == 3 and 2 ** len(chains0) == 8)

# ---------- P3 ----------
for (L, M, K) in ((3, 3, 5), (6, 3, 4)):
    f, lv = field(L, M, 0); fills = [(f, lv)]; notes = []
    for j in range(K):
        fixed, chains, _ = walls_and_fixed(f, lv)
        g, nxt = step_by_rule(f, lv, fixed, chains, [1] * len(chains))
        ok_rule = valid(g, nxt)
        flat = all(sum(own(g, nxt, o, (2 * p[0], 2 * p[1])) for p in t) +
                   sum(own(g, nxt, o, (p[0] + q[0], p[1] + q[1])) for p, q in itertools.combinations(t, 2)) == 0
                   for o, t in lv.tris())
        notes.append('level %d: chains %d, rule kept %s, flat one level in %s' % (j + 1, len(chains), ok_rule, flat))
        check('P3', ok_rule and flat, 'level %d' % (j + 1))
        f, lv = g, nxt; fills.append((f, lv))
    fK, lvK = fills[-1]
    nonzero = 0; count = 0
    for j in range(K):
        for o, t in Level(L, M, j).tris():
            count += 1
            if reading(fK, lvK, t, j) != 0: nonzero += 1
    line('P3 torus %d x %d to level %d: %s; triangles of levels 0-%d read at level %d: %d, not nothing %d'
         % (L, M, K, '; '.join(notes), K - 1, K, count, nonzero))
    check('P3', nonzero == 0 and count > 0)
line()
for n_ in ('P0', 'P1', 'P2', 'P3'): line('%s: %s' % (n_, 'held' if ok.get(n_, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'flat_every_scale.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

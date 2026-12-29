# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 ("The same intuition, zooming inward": "Each
# split adds the midpoints as new corners. The triangle rule above gives a base corner the sign opposite to its
# apex, but it does not say what sign a midpoint gets, nor whether some choice keeps the rule at every level").
# Written on 29 Dec 2026. Predictions written here before the first run; the exact forms are mine.
#
# Set-up. Level k: the triangle of side n = 2^k on the points (i, j), i, j >= 0, i + j <= n; up triangles (i, j),
# (i+1, j), (i, j+1) with apex (i, j+1) on top; down triangles (i+1, j), (i, j+1), (i+1, j+1) with apex (i+1, j) at
# the bottom; row = j. Level 0: one up triangle, apex +, base corners -.
# Two rules. The apex rule (this passage): the two base corners equal, the apex opposite. The triangle rule of
# section 1: two equal and one odd, anywhere.
# Two readings. Fused: one sign per point. Attracted: each triangle its own three signs, and two triangles that share
# an edge carry opposite signs at both its ends (section 1).
# Nested: level k+1 keeps level k: fused, the point 2P keeps the sign of P; attracted, each corner child of a
# triangle keeps that triangle's sign at the shared corner.
# Apex-rule constraints are all equalities or inequalities of signs, so they are solved exactly over two values
# (union-find with parity), and the number of solutions is 2^(number of free classes).
#
# Predictions (levels 1 to 5):
#  M1. Apex rule, one level alone: fused, exactly 2 solutions at each level, the two alternating rows; attracted,
#      exactly 2, up triangles carrying alternating rows and down triangles the flipped signs.
#  M2. Apex rule, nested: no solution from level 1 on, fused or attracted (the parent's apex and base corners are two
#      rows apart at the next level, and alternating rows give them the same sign).
#  M3. Triangle rule, nested: the field of section 1, + unless the kind (i - j) mod 3 equals c_k, with c_k = 1 at even
#      levels and 2 at odd ones (doubling a point doubles its kind), keeps the rule on every triangle of every level,
#      attracted (up b, down flipped), and keeps the signs of the level before at every old point.
#  M4. Triangle rule, fused, level 1 by brute force (6 points, 64 arrangements): some arrangements keep the rule on the
#      four small triangles and the level-0 signs at the three old corners (count printed).
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in ('M1', 'M2', 'M3', 'M4')}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL %s: %s' % (k, m))
    ok[k] = False
class Parity:
    def __init__(self): self.p = {}; self.r = {}; self.bad = False
    def find(self, x):
        if x not in self.p: self.p[x] = x; self.r[x] = 0
        if self.p[x] == x: return x, 0
        root, par = self.find(self.p[x]); self.p[x] = root; self.r[x] ^= par; return root, self.r[x]
    def rel(self, x, y, d):          # sign(x) xor sign(y) = d
        rx, px = self.find(x); ry, py = self.find(y)
        if rx == ry:
            if px ^ py != d: self.bad = True
        else: self.p[rx] = ry; self.r[rx] = px ^ py ^ d
    def classes(self, items): return len({self.find(x)[0] for x in items})
def tris(n):
    T = []
    for i in range(n + 1):
        for j in range(n + 1 - i):
            if i + j <= n - 1: T.append(('up', (i, j + 1), (i, j), (i + 1, j)))       # apex, base, base
            if i + j <= n - 2: T.append(('dn', (i + 1, j), (i, j + 1), (i + 1, j + 1)))
    return T
def edges(T):
    E = {}
    for t in T:
        c = t[1:]
        for a, b2 in itertools.combinations(c, 2):
            E.setdefault(frozenset((a, b2)), []).append(t)
    return {e: ts for e, ts in E.items() if len(ts) == 2}
def solve(k, reading, nested):
    """apex rule at levels 0..k (nested) or level k alone; returns number of solutions (0 if none) at level k"""
    P = Parity(); items = []
    levels = range(0, k + 1) if nested else [k]
    for lv in levels:
        n = 2 ** lv; T = tris(n)
        if reading == 'fused':
            V = lambda pt: (lv, pt)
            for t in T:
                a, b1, b2 = t[1:]; P.rel(V(b1), V(b2), 0); P.rel(V(a), V(b1), 1)
            if lv == k: items = [(lv, (i, j)) for i in range(n + 1) for j in range(n + 1 - i)]
            if nested and lv > 0:
                for i in range(n // 2 + 1):
                    for j in range(n // 2 + 1 - i): P.rel((lv - 1, (i, j)), (lv, (2 * i, 2 * j)), 0)
        else:
            V = lambda t, pt: (lv, t, pt)
            for t in T:
                a, b1, b2 = t[1:]; P.rel(V(t, b1), V(t, b2), 0); P.rel(V(t, a), V(t, b1), 1)
            for e, (t1, t2) in edges(T).items():
                for pt in e: P.rel(V(t1, pt), V(t2, pt), 1)
            if lv == k: items = [V(t, pt) for t in T for pt in t[1:]]
            if nested and lv > 0:
                Tc = tris(n); Tp = tris(n // 2)
                for tp in Tp:
                    for c in tp[1:]:
                        # the corner child of tp at c: the level-lv triangle of the same kind holding 2c
                        cc = (2 * c[0], 2 * c[1])
                        kids = [t for t in Tc if t[0] == tp[0] and cc in t[1:] and all(
                            abs(x[0] - cc[0]) + abs(x[1] - cc[1]) <= 2 for x in t[1:]) and
                            all(2 * min(q[0] for q in tp[1:]) <= x[0] <= 2 * max(q[0] for q in tp[1:]) and 2 * min(q[1] for q in tp[1:]) <= x[1] <= 2 * max(q[1] for q in tp[1:]) for x in t[1:])]
                        if len(kids) != 1: raise RuntimeError('corner child')
                        P.rel((lv - 1, tp, c), (lv, kids[0], cc), 0)
    if nested:
        P.rel((0, (0, 1)) if reading == 'fused' else (0, tris(1)[0], (0, 1)), 'PLUS', 0)
    if P.bad: return 0
    return 2 ** P.classes(items + (['PLUS'] if nested else []) ) if not nested else 2 ** (P.classes(items + ['PLUS']) - 1)
for k in range(1, 6):
    f1, a1 = solve(k, 'fused', False), solve(k, 'attracted', False)
    f2, a2 = solve(k, 'fused', True), solve(k, 'attracted', True)
    line('level %d (side %d): apex rule alone: fused %d, attracted %d; nested: fused %d, attracted %d' % (k, 2 ** k, f1, a1, f2, a2))
    if f1 != 2 or a1 != 2: fail('M1', 'level %d' % k)
    if f2 or a2: fail('M2', 'level %d' % k)
# M1, the shape of the fused solutions: alternating rows
n = 8; T = tris(n)
alt = lambda pt: (pt[1] % 2 == 1)   # + on odd rows (the apex of level 0 at row 1 is +)
okalt = all(alt(t[2]) == alt(t[3]) and alt(t[1]) != alt(t[2]) for t in T)
line('M1. alternating rows keep the apex rule on every triangle at level 3: %s' % okalt)
if not okalt: fail('M1', 'rows')
# M3
def kind(pt): return (pt[0] - pt[1]) % 3
def field(lv): c = 1 if lv % 2 == 0 else 2; return lambda pt: kind(pt) != c
good = True; keeps = True
for lv in range(0, 6):
    b = field(lv); n = 2 ** lv
    for t in tris(n):
        s = [b(x) if t[0] == 'up' else not b(x) for x in t[1:]]
        if len(set(s)) == 1: good = False
    if lv > 0:
        bp = field(lv - 1)
        for i in range(n // 2 + 1):
            for j in range(n // 2 + 1 - i):
                if bp((i, j)) != b((2 * i, 2 * j)): keeps = False
line('M3. the field with star kind 1, 2, 1, ...: triangle rule on every triangle, levels 0-5: %s; keeps the signs of the level before: %s' % (good, keeps))
if not (good and keeps): fail('M3', 'field')
# M4
pts = [(i, j) for i in range(3) for j in range(3 - i)]
b0 = field(0)
cnt = 0
for bits in itertools.product((0, 1), repeat=len(pts)):
    s = dict(zip(pts, bits))
    if any(s[(2 * i, 2 * j)] != b0((i, j)) for (i, j) in [(0, 0), (1, 0), (0, 1)]): continue
    if all(len({s[x] for x in t[1:]}) > 1 for t in tris(2)): cnt += 1
line('M4. triangle rule, fused, level 1 nested: %d of 64 arrangements' % cnt)
if cnt == 0: fail('M4', 'none')
line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'midpoint_signs.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Duality"; "Mirror lines, polarity lines and
# zooming") and section 3 ("The same intuition, zooming inward").
# Written on 2 Jan 2027, after Dries's reading of that day: it goes both ways; a triangle and the dual triangle phasing
# through it both influence the curvature of both of them: what each inflicts on itself, on its own smaller triangles,
# and on the smaller triangles of the phasing dual. The exact form tested here is mine. Predictions written here before
# the first run. A test of its own: it shares no code or result with the other scripts.
#
# Set-up (written again). Point (x, y) = x*(1, 0) + y*(1/2, sqrt3/2); b(i, j) = + unless (i - j) mod 3 = 1. Solid: up
# (i, j), (i+1, j), (i, j+1) with b, down (i+1, j), (i, j+1), (i+1, j+1) with b flipped. Dotted: the grid moved by
# (1/2, 0), up (i+1/2, j), (i+3/2, j), (i+1/2, j+1) with the flipped b of (i, j+1), (i+1, j+1), (i+1, j), down (i+1/2,
# j+1), (i+3/2, j+1), (i+3/2, j) with b of (i+1, j), (i+2, j), (i+1, j+1). Level k: the grid of side 1/2^k, points
# (A, B) = 2^k (x, y). A sign per point: what up triangles carry there; down triangles carry the flip.
# Each layer zoomed k times by the field of section 3's form that keeps its signs at every level before: for the solid
# layer f_k = + unless (A - B) mod 3 = c_k (c_k = 1 at even k, 2 at odd k); for the dotted layer g_k = -f_k, the flip
# (zoomed_layers.py found the flip is what fits the dotted corners one level in). Both fields live on the same grid
# from level 1 on (zoomed_layers.py).
# Signs read as bends (bent_triangles.py, an added assumption): + a corner a little over 60 degrees, - a little under,
# one amount per level; a small triangle's curvature = the sum of its corner signs (+1 or -1 in units of that amount).
# A layer's reading of a small triangle: the curvature that layer's field gives it. "What a triangle inflicts": its
# layer's reading of the small triangles inside it; "what the dual inflicts": the other layer's reading of them.
#
# Predictions (written before the first run; the reasons by hand are mine):
#  W0. (method) f_k keeps f_(k-1) at the old points, g_k keeps g_(k-1), for k = 1 to 5; f_1 gives every solid corner
#      its sign and g_1 every dotted corner its sign.
#  W1. On every small triangle of every level 1 to 5, the two layers read every corner angle the opposite way, so each
#      small triangle is bent one way by one layer and the other way by the other (+1 and -1), both ways alike.
#  W2. For every solid and every dotted triangle and every level 1 to 4: its own layer reads the small triangles inside
#      it as 2^k times its own curvature (bent_triangles.py, B4), the other layer reads the same small triangles as
#      the exact opposite, so the two add up to nothing; solid and dotted alike.
#  W3. On the two small triangles an overlapping pair shares (level 1), each layer's reading adds up to nothing (one +1,
#      one -1): the pair's curvature lies wholly in the pieces it does not share.
#  W4. At level 1, each side of either layer bends at its middle one way in its own reading and the other way in the
#      other's; taken together (both readings added) every angle is exactly 60 degrees, every side straight and every
#      point flat: the ideal grid, at every level from 1 to 5.
#  W5. (contrast) With one field for both layers (f_k everywhere), the dotted triangles' own reading turns over: each
#      dotted triangle reads as -2^k times its own curvature.
# Outcome (first run): all held. W0: no nesting failure, every corner given its sign. W1: 47,008 small triangles
# (levels 1-5), each read +1 by one layer and -1 by the other. W2: 272 coarse triangles (levels 1-4): own reading
# 2^k times its curvature, the other layer's reading the exact opposite. W3: 216 pairs; on the two shared pieces each
# reading adds up to nothing. W4: 1,224 sides at level 1 bent oppositely by the two readings; with both readings
# added every angle is 60 degrees at levels 1-5. W5: with one field, every dotted triangle reads -2^k times its own
# curvature.
# Writes results/both_ways.txt.
import os, itertools, collections, math
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
H = Fr(1, 2)
def b(i, j): return -1 if (i - j) % 3 == 1 else 1
N = 10
def orient(tri):
    ys = sorted(p[1] for p in tri)
    return 'u' if ys[0] == ys[1] else 'd'
SOLID, DOTTED = [], []
for i in range(-N, N):
    for j in range(-N, N):
        I, J = Fr(i), Fr(j)
        SOLID.append((((I, J), (I + 1, J), (I, J + 1)), (b(i, j), b(i + 1, j), b(i, j + 1))))
        SOLID.append((((I + 1, J), (I, J + 1), (I + 1, J + 1)), (-b(i + 1, j), -b(i, j + 1), -b(i + 1, j + 1))))
        DOTTED.append((((I + H, J), (I + 1 + H, J), (I + H, J + 1)), (-b(i, j + 1), -b(i + 1, j + 1), -b(i + 1, j))))
        DOTTED.append((((I + H, J + 1), (I + 1 + H, J + 1), (I + 1 + H, J)), (b(i + 1, j), b(i + 2, j), b(i + 1, j + 1))))
def nrm(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1]))
def inside(tri, r): return all(nrm(p) <= r for p in tri)
def c_of(k): return 1 if k % 2 == 0 else 2
def f(k, P): return -1 if (P[0] - P[1]) % 3 == c_of(k) else 1
def g(k, P): return -f(k, P)
def lvl(k, p): return (int(p[0] * 2 ** k), int(p[1] * 2 ** k))

# ---------- W0 ----------
bad0 = 0
for k in range(1, 6):
    for A in range(-20, 21):
        for B in range(-20, 21):
            if f(k, (2 * A, 2 * B)) != f(k - 1, (A, B)): bad0 += 1
            if g(k, (2 * A, 2 * B)) != g(k - 1, (A, B)): bad0 += 1
corner_bad = 0
for name, T, F in (('solid', SOLID, f), ('dotted', DOTTED, g)):
    for tri, sg in T:
        if not inside(tri, 6): continue
        o = 1 if orient(tri) == 'u' else -1
        for p, s in zip(tri, sg):
            if o * F(1, lvl(1, p)) != s: corner_bad += 1
line('W0 nesting failures (levels 1-5, both fields) %d; corners not given their sign at level 1 %d' % (bad0, corner_bad))
check('W0', bad0 == 0 and corner_bad == 0)

# small triangles at level k in a window, and which coarse triangle of each layer holds each
def small_tris(k, R):
    n = 2 ** k; res = []
    for A in range(-R * n, R * n):
        for B in range(-R * n, R * n):
            res.append(('u', ((A, B), (A + 1, B), (A, B + 1)), (Fr(3 * A + 1, 3 * n), Fr(3 * B + 1, 3 * n))))
            res.append(('d', ((A + 1, B), (A, B + 1), (A + 1, B + 1)), (Fr(3 * A + 2, 3 * n), Fr(3 * B + 2, 3 * n))))
    return res
def holder(cen, layer):
    x, y = cen
    if layer == 'dotted': x = x - H
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    if layer == 'solid':
        return ('u', (i, j)) if u + v < 1 else ('d', (i, j))
    return ('u', (i, j)) if u + v < 1 else ('d', (i, j))
def reading(k, t, F):
    o, pts = t[0], t[1]
    return sum((1 if o == 'u' else -1) * F(k, P) for P in pts)
def reading_at(k, t, F, P):
    return (1 if t[0] == 'u' else -1) * F(k, P)

# ---------- W1, W4 (angles) ----------
bad1 = 0; n1 = 0; sums = collections.Counter(); combined_bad = 0
for k in range(1, 6):
    R = 3 if k <= 3 else 2
    for t in small_tris(k, R):
        rs, rd = reading(k, t, f), reading(k, t, g)
        sums[(k, t[0], rs, rd)] += 1; n1 += 1
        if rs != -rd or abs(rs) != 1: bad1 += 1
        for P in t[1]:
            if reading_at(k, t, f, P) + reading_at(k, t, g, P) != 0: combined_bad += 1
line('W1 small triangles checked (levels 1-5) %d; not read opposite by the two layers %d' % (n1, bad1))
line('W1 by (level, facing, solid reading, dotted reading): %s' % dict(sorted(sums.items())))
check('W1', n1 > 0 and bad1 == 0)

# ---------- W2, W5 ----------
bad2 = 0; bad5 = 0; n2 = 0; table2 = collections.Counter()
for k in range(1, 5):
    R = 4 if k <= 2 else 3
    own = collections.defaultdict(lambda: [0, 0, 0])              # coarse triangle -> [own reading, other, one field]
    for t in small_tris(k, R + 1):
        for layer, F, G in (('solid', f, g), ('dotted', g, f)):
            key = (layer,) + holder(t[2], layer)
            own[key][0] += reading(k, t, F); own[key][1] += reading(k, t, G); own[key][2] += reading(k, t, f)
    for layer, T in (('solid', SOLID), ('dotted', DOTTED)):
        for tri, sg in T:
            if not inside(tri, R - 1): continue
            o = orient(tri)
            lo = min(tri); base = (math.floor(min(p[0] for p in tri) - (H if layer == 'dotted' else 0)),
                                   min(p[1] for p in tri))
            i, j = base
            key = (layer, o, (int(i), int(j)))
            a, c, one = own[key]
            curv = sum(sg); n2 += 1
            table2[(k, layer, o, curv, a, c, one)] += 1
            if a != curv * 2 ** k or c != -a: bad2 += 1
            if layer == 'dotted' and one != -curv * 2 ** k: bad5 += 1
            if layer == 'solid' and one != curv * 2 ** k: bad5 += 1
line('W2 coarse triangles checked (levels 1-4) %d; not as predicted %d' % (n2, bad2))
line('W2 by (level, layer, facing, own curvature, own reading, other reading, one field): %s'
     % dict(sorted(table2.items())))
check('W2', n2 > 0 and bad2 == 0)

# ---------- W3 ----------
def X(p): return p[0] + p[1] / 2
def box(tri): return (min(X(p) for p in tri), max(X(p) for p in tri), min(p[1] for p in tri), max(p[1] for p in tri))
def mid(p, q): return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
def pieces1(tri):
    p, q, r = tri
    m = lambda a, c: lvl(1, mid(a, c))
    o = orient(tri); oo = 'd' if o == 'u' else 'u'
    return [(o, (lvl(1, p), m(p, q), m(p, r))), (o, (lvl(1, q), m(p, q), m(q, r))), (o, (lvl(1, r), m(p, r), m(q, r))),
            (oo, (m(p, q), m(q, r), m(p, r)))]
DB = {box(t): (t, s) for t, s in DOTTED}
bad3 = 0; n3 = 0
for tri, sg in SOLID:
    if not inside(tri, 6): continue
    dtri, dsg = DB[box(tri)]
    sp = {frozenset(pc[1]): pc for pc in pieces1(tri)}; dp = {frozenset(pc[1]): pc for pc in pieces1(dtri)}
    shared = [sp[x] for x in sp if x in dp]
    n3 += 1
    if len(shared) != 2: bad3 += 1; continue
    if sum(reading(1, t, f) for t in shared) != 0 or sum(reading(1, t, g) for t in shared) != 0: bad3 += 1
    if sum(reading(1, t, f) for t in sp.values()) != 2 * sum(sg): bad3 += 1
    if sum(reading(1, t, g) for t in dp.values()) != 2 * sum(dsg): bad3 += 1
line('W3 overlapping pairs %d; shared pieces not adding up to nothing in each reading, or totals off, %d' % (n3, bad3))
check('W3', n3 > 0 and bad3 == 0)

# ---------- W4 (bends at level 1) ----------
bad4 = 0; n4 = 0
for layer, T, F, G in (('solid', SOLID, f, g), ('dotted', DOTTED, g, f)):
    for tri, sg in T:
        if not inside(tri, 6): continue
        pcs = pieces1(tri)
        for p, q in itertools.combinations(tri, 2):
            M = lvl(1, mid(p, q))
            at = [pc for pc in pcs if M in pc[1]]
            own_b = sum(reading_at(1, pc, F, M) for pc in at); oth_b = sum(reading_at(1, pc, G, M) for pc in at)
            n4 += 1
            if len(at) != 3 or abs(own_b) != 1 or own_b + oth_b != 0: bad4 += 1
line('W4 sides checked at level 1 %d; not bent oppositely by the two readings %d; angles not 60 degrees with both '
     'readings added (levels 1-5) %d' % (n4, bad4, combined_bad))
check('W4', n4 > 0 and bad4 == 0 and combined_bad == 0)
check('W5', bad5 == 0)
line('W5 coarse triangles whose one-field reading is not as predicted %d' % bad5)
line()
for n in ('W0', 'W1', 'W2', 'W3', 'W4', 'W5'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'both_ways.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Duality"; "Curved points"; "Mirror lines,
# polarity lines and zooming") and section 3 ("The same intuition, zooming inward").
# Written on 2 Jan 2027, after Dries's reading of that day: assuming polarity is the curvature of space (spherical,
# hyperbolic, flat), and since one can zoom in without end, where points lie on a line of a triangle influences the
# reading of the curvature; we see the ideal triangle grid, but in reality every triangle itself would be bent in ways
# we cannot comprehend. The exact form tested here is mine. Predictions written here before the first run. A test of
# its own: it shares no code or result with the other scripts.
#
# Exact form (mine). A sign at a corner says how the triangle's angle there differs from 60 degrees: + a little more,
# - a little less, by the same small amount e at every corner of one level (an added assumption). The sides are the
# straightest lines of the bent triangle (geodesics), so the angle sum minus 180 degrees is the curvature inside it
# (Gauss-Bonnet for a geodesic triangle). A point is flat when its angles add up to 360 degrees.
# The field and the dotted layer as the figure of section 1 draws them (written again): point (x, y) = x*(1, 0) +
# y*(1/2, sqrt3/2); b(i, j) = + unless (i - j) mod 3 = 1; solid up (i, j), (i+1, j), (i, j+1) with b, down (i+1, j),
# (i, j+1), (i+1, j+1) with b flipped; dotted = the grid moved by (1/2, 0), up (i+1/2, j), (i+3/2, j), (i+1/2, j+1) with
# the flipped b of (i, j+1), (i+1, j+1), (i+1, j), down (i+1/2, j+1), (i+3/2, j+1), (i+3/2, j) with b of (i+1, j),
# (i+2, j), (i+1, j+1). Zoomed in k times: the grid of side 1/2^k, with the field of section 3 that keeps the signs of
# the level before, + unless (A - B) mod 3 = c_k, c_k = 1 at even k and 2 at odd k (up triangles carry it, down ones
# the flip). All angles below are counted in units of e beyond 60 degrees.
#
# Predictions (written before the first run; the reasons by hand are mine):
#  B1. Every solid up triangle is bent spherically (angle sum 180 + e), every solid down triangle hyperbolically
#      (180 - e); the dotted layer the other way round (dotted up 180 - e, dotted down 180 + e), so the two triangles
#      of an overlapping pair are bent the same way. Every point of either layer is flat (three corners + and three -).
#  B2. Zoomed in once, the middle of each side of a triangle is a corner of three of its pieces, and their angles there
#      add up to 180 + e' or 180 - e': the side bends at its middle, by the sign of the finer field there (for a down
#      triangle, the flip). The two triangles on a side bend it the same way (their two sums add up to 360). In each
#      triangle two sides bend one way and one the other, the bends adding up to the triangle's own curvature (+1 for
#      solid up and dotted down, -1 for the others). The pieces' curvature adds up to the corners' plus the sides'
#      bends (Gauss-Bonnet for the triangle with bent sides). So the sides of the level before are not straight.
#  B3. At the middle of each triangle's horizontal side sits the tip of its overlapping partner (zoomed_layers.py
#      found this); the side bends there by the sign the partner carries at its tip, for solid and dotted triangles
#      alike (the dotted layer zoomed with the finer field flipped, as zoomed_layers.py found).
#  B4. Zoomed in k times (k = 0 to 5), a solid up triangle holds small triangles whose curvature adds up to 2^k e_k
#      (section 3's count: 2^k more pieces face its way), 4^k e_k taken without sign, every inner point flat, its
#      corners keeping their signs. By hand: a corner of the triangle is the corner of its corner piece at every
#      level, with the same angle, so e_k = e_0 at every level (one amount per level, my assumption), and the
#      curvature read inside one and the same triangle doubles at each zoom, 2^k e_0, without bound.
#  B5. Whether pieces of constant curvature can carry the field (each triangle a piece of a sphere, a plane or a
#      hyperbolic plane, of any size: in such a triangle a larger angle faces a longer side, equal angles equal sides).
#      (a) With equal e: no side lengths fit, on any patch of radius 3 or more around any point (by hand: all six
#      sides at a star centre c are equal, L(c); each up triangle at c has a shorter third side, the down triangle
#      across it a longer one, so L(c) > L(c + v) for v = (1, 1), (-2, 1), (1, -2), and these add up to nothing).
#      (b) (a guess) With only "more or less than 60 degrees", the amounts free: no side lengths fit either, on any
#      patch of radius 3 or more. (c, control) With e = 0 (all 60 degrees): lengths fit on every patch.
# Outcome (first run): all held. B1: 192 solid up triangles 180 + e, 192 down 180 - e, dotted 176 and 176 the other
# way; 169 and 154 full points, all flat; 216 overlapping pairs, all bent the same way. B2: every triangle's bends are
# two one way and one the other, adding up to its own curvature; 577 sides, both triangles always bend them alike;
# pieces = corners + bends everywhere. B3: 408 triangles, each side bent by the partner's tip sign. B4: curvature of
# the pieces 1, 2, 4, 8, 16, 32 e_k, without sign 1, 4, 16, 64, 256, 1024 e_k; all inner points flat; corners kept.
# B5: (a) and (b) no fit from radius 3 on, as predicted; not predicted: already none at radius 1 around points of
# kinds 0 and 2 (a cycle of six sides round one point, in both readings), and at radius 2 around star centres;
# (c) fits everywhere. Reason for the six-cycle (by hand): round a point that is not a star centre, the triangles
# alternate up and down and each has a star centre as its other odd corner, so the six sides going out from the point
# would each have to be shorter than the one before, all the way round.
# Writes results/bent_triangles.txt.
import os, itertools, collections, sys
from fractions import Fraction as Fr
sys.setrecursionlimit(100000)
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
H = Fr(1, 2)
def b(i, j): return -1 if (i - j) % 3 == 1 else 1
N = 12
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
def inside(tri, r, c=(0, 0)): return all(nrm((p[0] - c[0], p[1] - c[1])) <= r for p in tri)
def mid(p, q): return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
def fine(p): return (int(2 * p[0]), int(2 * p[1]))

# ---------- B1 ----------
bad1 = 0; sums = collections.Counter()
for name, T in (('solid', SOLID), ('dotted', DOTTED)):
    for tri, sg in T:
        if not inside(tri, 8): continue
        o = orient(tri); sums[(name, o, sum(sg))] += 1
        want = (1 if o == 'u' else -1) * (1 if name == 'solid' else -1)
        if sum(sg) != want: bad1 += 1
    at = collections.defaultdict(list)
    for tri, sg in T:
        if not inside(tri, 8): continue
        for p, s in zip(tri, sg): at[p].append(s)
    full = [p for p, v in at.items() if len(v) == 6]
    notflat = sum(1 for p in full if sum(at[p]) != 0)
    line('B1 %s: points with all six triangles %d, not flat %d' % (name, len(full), notflat))
    if notflat or not full: bad1 += 1
line('B1 triangles by (layer, facing, angle sum - 180 in units of e): %s' % dict(sorted(sums.items())))
BOX = {}
def X(p): return p[0] + p[1] / 2
def box(tri): return (min(X(p) for p in tri), max(X(p) for p in tri), min(p[1] for p in tri), max(p[1] for p in tri))
for tri, sg in DOTTED: BOX[box(tri)] = (tri, sg)
pairs = same_bend = 0
for tri, sg in SOLID:
    if not inside(tri, 6): continue
    dtri, dsg = BOX[box(tri)]; pairs += 1; same_bend += (sum(sg) == sum(dsg))
line('B1 overlapping pairs %d, bent the same way %d' % (pairs, same_bend))
check('B1', bad1 == 0 and pairs and same_bend == pairs)

# ---------- B2, B3 ----------
def f1(P): return -1 if (P[0] - P[1]) % 3 == 2 else 1          # the finer field, one level in (kind 2)
def bend(tri, layer, p, q):
    """Angles of tri's three pieces at the middle of side pq, beyond 180, in units of e'."""
    o = 1 if orient(tri) == 'u' else -1
    m = fine(mid(p, q))
    f = f1(m) if layer == 'solid' else -f1(m)                   # the dotted layer zoomed: the finer field flipped
    return 2 * (o * f) + (-o * f)                                # two corner pieces face as tri, the middle one not
def piece_sum(tri, layer):
    o = 1 if orient(tri) == 'u' else -1
    p, q, r = tri
    ff = (lambda P: f1(P)) if layer == 'solid' else (lambda P: -f1(P))
    m = {frozenset((p, q)): fine(mid(p, q)), frozenset((q, r)): fine(mid(q, r)), frozenset((p, r)): fine(mid(p, r))}
    tot = 0
    for c in tri:                                                # corner piece at c: c and the middles of its sides
        others = [x for x in tri if x != c]
        pts = [fine(c), m[frozenset((c, others[0]))], m[frozenset((c, others[1]))]]
        tot += sum(o * ff(P) for P in pts)
    tot += sum(-o * ff(P) for P in m.values())                  # middle piece faces the other way
    return tot
bad2 = 0; bends = collections.Counter(); sides_checked = 0
side_of = collections.defaultdict(list)
for layer, T in (('solid', SOLID), ('dotted', DOTTED)):
    for tri, sg in T:
        if not inside(tri, 6): continue
        bs = [bend(tri, layer, p, q) for p, q in itertools.combinations(tri, 2)]
        o = 1 if orient(tri) == 'u' else -1
        bends[(layer, orient(tri), tuple(sorted(bs)))] += 1
        if any(abs(x) != 1 for x in bs): bad2 += 1
        if layer == 'solid' and sum(bs) != o: bad2 += 1
        if layer == 'dotted' and sum(bs) != -o: bad2 += 1
        corners = sum(sg) if layer == 'solid' else sum(sg)
        # corners one level in keep their signs (zoomed_layers.py, Z4), so the corner angles are the same signs
        if piece_sum(tri, layer) != sum(sg) + sum(bs): bad2 += 1
        for p, q in itertools.combinations(tri, 2):
            side_of[(layer, frozenset((p, q)))].append(bend(tri, layer, p, q))
for k, v in side_of.items():
    if len(v) == 2:
        sides_checked += 1
        if v[0] + v[1] != 0: bad2 += 1                          # one side's angles 180 + x, the other's 180 - x
line('B2 bends (beyond 180, units of e\') of the three sides, by (layer, facing, bends): %s' % dict(sorted(bends.items())))
line('B2 sides with both triangles in the patch %d; anything not as predicted %d' % (sides_checked, bad2))
check('B2', bad2 == 0 and sides_checked > 0)
bad3 = 0; n3 = 0
for layer, T, OT in (('solid', SOLID, DOTTED), ('dotted', DOTTED, SOLID)):
    OB = {box(t): (t, s) for t, s in OT}
    for tri, sg in T:
        if not inside(tri, 6): continue
        ptri, psg = OB[box(tri)]
        ys = [p[1] for p in ptri]; tip = next(i for i in range(3) if ys.count(ptri[i][1]) == 1)
        flat_side = [p for p in tri if [x[1] for x in tri].count(p[1]) == 2]
        if fine(mid(*flat_side)) != fine(ptri[tip]): bad3 += 1; continue
        n3 += 1
        if bend(tri, layer, *flat_side) != psg[tip]: bad3 += 1
line('B3 triangles with their partner\'s tip at the middle of their horizontal side %d; side not bent by the tip\'s '
     'sign %d' % (n3, bad3))
check('B3', n3 > 0 and bad3 == 0)

# ---------- B4 ----------
bad4 = 0
for k in range(6):
    n = 2 ** k; c = 1 if k % 2 == 0 else 2
    def fk(P): return -1 if (P[0] - P[1]) % 3 == c else 1
    ups = [((A, B), (A + 1, B), (A, B + 1)) for A in range(n) for B in range(n) if A + B <= n - 1]
    dns = [((A + 1, B), (A, B + 1), (A + 1, B + 1)) for A in range(n) for B in range(n) if A + B <= n - 2]
    net = sum(sum(fk(P) for P in t) for t in ups) + sum(sum(-fk(P) for P in t) for t in dns)
    absolute = sum(abs(sum(fk(P) for P in t)) for t in ups) + sum(abs(sum(-fk(P) for P in t)) for t in dns)
    at = collections.defaultdict(int); cnt = collections.Counter()
    for t in ups:
        for P in t: at[P] += fk(P); cnt[P] += 1
    for t in dns:
        for P in t: at[P] -= fk(P); cnt[P] += 1
    inner = [P for P in cnt if cnt[P] == 6]
    notflat = sum(1 for P in inner if at[P] != 0)
    corners_kept = [fk((0, 0)) == b(0, 0), fk((n, 0)) == b(1, 0), fk((0, n)) == b(0, 1)]
    line('B4 level %d: pieces up %d, down %d; curvature of the pieces %d e_k (predicted %d), without sign %d e_k '
         '(predicted %d); inner points %d, not flat %d; corners keep their signs %s'
         % (k, len(ups), len(dns), net, n, absolute, 4 ** k, len(inner), notflat, all(corners_kept)))
    if net != n or absolute != 4 ** k or notflat or not all(corners_kept): bad4 += 1
check('B4', bad4 == 0)

# ---------- B5 ----------
def lengths_fit(centre, r, mode):
    """Is there an order of side lengths with a larger angle facing a longer side (and equal angles equal sides)?
    Returns (fits, length of a cycle found)."""
    tris = [(t, s) for t, s in SOLID if inside(t, r, centre)]
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    less = []                                                    # (shorter side, longer side)
    for t, s in tris:
        opp = [frozenset(x for x in t if x != t[i]) for i in range(3)]
        for i, j in itertools.permutations(range(3), 2):
            if mode == 'equal':
                if s[i] == s[j]: parent[find(opp[i])] = find(opp[j])
                elif s[i] < s[j]: less.append((opp[i], opp[j]))
            elif mode == 'free':
                if s[i] < s[j]: less.append((opp[i], opp[j]))    # a - corner has a smaller angle than a + corner
            elif mode == 'zero':
                parent[find(opp[i])] = find(opp[j])
    g = collections.defaultdict(set)
    for a, c in less:
        a, c = find(a), find(c)
        if a == c: return False, 1
        g[a].add(c)
    colour = {}; stack_len = [0]
    for s0 in list(g):
        if s0 in colour: continue
        st = [(s0, iter(g[s0]))]; colour[s0] = 1; path = [s0]
        while st:
            v, it = st[-1]
            nxt = next(it, None)
            if nxt is None:
                colour[v] = 2; st.pop(); path.pop(); continue
            if colour.get(nxt) == 1: return False, len(path) - path.index(nxt)
            if nxt not in colour:
                colour[nxt] = 1; st.append((nxt, iter(g[nxt]))); path.append(nxt)
    return True, 0
res5 = {}
for mode in ('equal', 'free', 'zero'):
    for centre in ((0, 0), (1, 0), (2, 0)):
        row = []
        for r in range(1, 7):
            fits, cyc = lengths_fit(centre, r, mode); row.append((r, fits, cyc)); res5[(mode, centre, r)] = fits
        line('B5 %s, patch around %s (kind %d): radius: fits (cycle length) %s'
             % (mode, centre, (centre[0] - centre[1]) % 3, ['%d: %s%s' % (r, f, '' if f else ' (%d)' % c) for r, f, c in row]))
check('B5', all(not res5[(m, c, r)] for m in ('equal', 'free') for c in ((0, 0), (1, 0), (2, 0)) for r in range(3, 7))
      and all(res5[('zero', c, r)] for c in ((0, 0), (1, 0), (2, 0)) for r in range(1, 7)))
for sub, cond in (('B5a', all(not res5[('equal', c, r)] for c in ((0, 0), (1, 0), (2, 0)) for r in range(3, 7))),
                  ('B5b', all(not res5[('free', c, r)] for c in ((0, 0), (1, 0), (2, 0)) for r in range(3, 7))),
                  ('B5c', all(res5[('zero', c, r)] for c in ((0, 0), (1, 0), (2, 0)) for r in range(1, 7)))):
    line('%s: %s' % (sub, 'held' if cond else 'FAILED'))
line()
for n in ('B1', 'B2', 'B3', 'B4', 'B5'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'bent_triangles.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

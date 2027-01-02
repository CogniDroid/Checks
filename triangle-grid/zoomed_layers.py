# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Duality"; "From the same drawing: zooming
# and folding"; "Mirror lines, polarity lines and zooming") and section 3 ("The same intuition, zooming inward"):
# the solid and the dotted layer zoomed in once, each triangle cut into four by the midpoints of its sides.
# Written on 2 Jan 2027, after Dries's observation of that day (a guess of his): both the solid and the dotted
# overlapping triangles can be made of four smaller triangles; the point where two smaller triangles meet is then the
# middle of the dual overlapping triangle, so a polarized point is the exact middle of the dual triangle. The exact
# forms tested here are mine. Predictions written here before the first run. A test of its own: it shares no code or
# result with the other scripts.
#
# Set-up (the layers as the figure of section 1 draws them, written again): point (x, y) = x*(1, 0) + y*(1/2, sqrt3/2)
# in grid steps; b(i, j) = + unless (i - j) mod 3 = 1. Solid: up (i, j), (i+1, j), (i, j+1) with b, down (i+1, j),
# (i, j+1), (i+1, j+1) with b flipped. Dotted, the same grid moved by (1/2, 0): up (i+1/2, j), (i+3/2, j), (i+1/2, j+1)
# with the flipped b of (i, j+1), (i+1, j+1), (i+1, j); down (i+1/2, j+1), (i+3/2, j+1), (i+3/2, j) with b of (i+1, j),
# (i+2, j), (i+1, j+1). Zooming in once: every triangle cut into four by the midpoints of its sides, three corner
# pieces facing as it does and a middle piece facing the other way. The finer grid: points (A, B) = (2x, 2y), whole
# numbers. A sign per point of a grid means the sign its up triangles carry there, its down triangles carrying the
# flip (the attracted joining). The triangle rule: no triangle with three equal signs. The finer field of kind c:
# + unless (A - B) mod 3 = c. A kind of point: (i - j) mod 3 for the solid point (i, j) and for the dotted point
# (i + 1/2, j).
#
# Predictions (written before the first run; the reasons by hand are mine):
#  Z0. (method) Each layer has one up sign per point, its down triangles the flip; both layers keep the rule.
#  Z1. Both layers, zoomed in once, lie on one finer grid: every piece of a solid or dotted triangle is a triangle of
#      the finer grid, corner pieces facing as their triangle, middle pieces the other way, and every triangle of the
#      finer grid is a piece of exactly one solid and exactly one dotted triangle. (By hand: the half step (1/2, 0) is
#      one step of the finer grid.)
#  Z2. The finer grid's points fall in four quarters by (A mod 2, B mod 2): (0, 0) the solid corners, (1, 0) the
#      dotted corners, (0, 1) and (1, 1) corners of neither layer, each the middle of exactly one solid and one dotted
#      edge, both slanted and of different slants, crossing there. Each solid corner is the middle of exactly one
#      dotted edge, horizontal, and each dotted corner the middle of exactly one solid edge, horizontal: the point where
#      two corner pieces of that edge's triangles meet. A turn by 60 degrees about a solid point keeps the quarter
#      (0, 0) and moves the other three round, (1, 0) to (0, 1) to (1, 1); a half-turn keeps every quarter. So the
#      dotted layer turned by 60 degrees is the layer shifted half a step along another grid direction (the reason, in
#      two_layers.py's terms, why such turns keep the solid grid only).
#  Z3. In each overlapping pair (a solid triangle and the dotted one over the same stretch of the same band, facing
#      the other way, corner above corner): the signs are the same, corner above corner; the tip of each is the
#      middle of the other's horizontal side; the other two corners of each lie off the other triangle; the two share
#      exactly two small triangles: the solid one's middle piece is the dotted one's tip piece, and the solid one's tip
#      piece is the dotted one's middle piece. No corner of either layer is the centre of a triangle of the other (the
#      middle of a side, not of the triangle).
#  Z4. Signs. Of the three finer fields, exactly one (kind 2; section 3 has the kind switch at each level) gives every
#      solid corner piece its triangle's sign at that corner, and it gives every dotted corner piece the opposite of
#      its triangle's sign: the dotted layer carries the finer field's signs of the small triangles facing the other
#      way, that is, mirrored. The other two kinds agree with the solid layer at the corners of exactly one kind of
#      point (none at the other two) and with the dotted layer at the corners of exactly two kinds (none at the third).
#  Z5. Fills. On a patch of the finer grid, fix the signs of the solid corners, and of the dotted corners either as
#      the dotted corner pieces inherit them (same) or flipped (mirrored), and fill the other half of the points so
#      that every small triangle keeps the rule. (a, control) Solid corners alone: fills exist on every patch. (b) Same:
#      no fill on any patch of radius 2 or more, whatever point it is centred on (by hand: near every point there is a
#      free point that one small triangle forces to + and another to -). (c) Mirrored: fills exist on every patch, the
#      finer field of kind 2 among them, and (a guess) more than one from radius 2 on.
# A first run was started by mistake in the cloud shell, not on Dries's computer, and cut off after Z2 (no results
# written; Z0 to Z2 printed as predicted). The run recorded in results/ is the next one, with the script unchanged.
# Outcome (first recorded run): all held. Z0: 625 points each, one up sign per point, no triangle breaks the rule.
# Z1: no piece off the finer grid or facing the wrong way; the 600 finer triangles within radius 10 are each a piece of
# exactly one solid and one dotted triangle. Z2: quarters 91, 80, 80, 80 of 331 points, all as predicted; the 60-degree
# turn moves the quarters as predicted, the half-turn keeps them. Z3: 216 pairs, all as predicted; no corner at a
# centre. Z4: kind 2 agrees at every solid corner (3 x 384) and at no dotted corner (3 x 352); kinds 0 and 1 agree at
# the solid corners of one kind and the dotted corners of two. Z5: solid alone, a fill at every centre and radius 1-6;
# same, fills at radius 1 for 8 of the 12 centres, none at radius 2-6 for any; mirrored, fills everywhere, the finer
# field of kind 2 always one, 12 to 144 at radius 2, 648 to 3,888 at radius 3, at least 34,992 at radius 4.
# Writes results/zoomed_layers.txt.
import os, itertools, collections, sys
from fractions import Fraction as Fr
sys.setrecursionlimit(20000)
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
def nrmF(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1]))
def inside(tri, r): return all(nrm(p) <= r for p in tri)
def fine(p):
    A, B = 2 * p[0], 2 * p[1]
    assert A.denominator == 1 and B.denominator == 1
    return (int(A), int(B))
def mid(p, q): return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
def kind(p): return int((p[0] - (p[0] % 1) - p[1]) % 3)      # (i - j) mod 3, i the whole part of x
FUP = lambda A, B: frozenset(((A, B), (A + 1, B), (A, B + 1)))
FDN = lambda A, B: frozenset(((A + 1, B), (A, B + 1), (A + 1, B + 1)))
FINE_UP = {FUP(A, B) for A in range(-60, 60) for B in range(-60, 60)}
FINE_DN = {FDN(A, B) for A in range(-60, 60) for B in range(-60, 60)}
def pieces(tri):
    p, q, r = tri
    mpq, mqr, mpr = mid(p, q), mid(q, r), mid(p, r)
    corner = {p: frozenset((fine(p), fine(mpq), fine(mpr))), q: frozenset((fine(q), fine(mpq), fine(mqr))),
              r: frozenset((fine(r), fine(mpr), fine(mqr)))}
    middle = frozenset((fine(mpq), fine(mqr), fine(mpr)))
    return corner, middle

# ---------- Z0 ----------
UP = {}
for name, T in (('solid', SOLID), ('dotted', DOTTED)):
    up, bad, rule = {}, 0, 0
    for tri, sg in T:
        o = orient(tri)
        if len(set(sg)) == 1: rule += 1
        for p, s in zip(tri, sg):
            u = s if o == 'u' else -s
            if up.setdefault(p, u) != u: bad += 1
    UP[name] = up
    line('Z0 %s layer: points %d, points with two up signs %d, triangles breaking the rule %d' % (name, len(up), bad, rule))
    check('Z0', bad == 0 and rule == 0, name)
SUP = {fine(p): s for p, s in UP['solid'].items()}
DUP = {fine(p): s for p, s in UP['dotted'].items()}

# ---------- Z1 ----------
R = 7
cnt = {'solid': collections.Counter(), 'dotted': collections.Counter()}
off_grid = wrong_face = 0
for name, T in (('solid', SOLID), ('dotted', DOTTED)):
    for tri, sg in T:
        if not inside(tri, R): continue
        o = orient(tri)
        corner, middle = pieces(tri)
        for pc in corner.values():
            if pc not in FINE_UP and pc not in FINE_DN: off_grid += 1
            elif (pc in FINE_UP) != (o == 'u'): wrong_face += 1
            cnt[name][pc] += 1
        if middle not in FINE_UP and middle not in FINE_DN: off_grid += 1
        elif (middle in FINE_UP) == (o == 'u'): wrong_face += 1
        cnt[name][middle] += 1
RF = 10
fine_tris = [t for t in FINE_UP | FINE_DN if all(nrmF(p) <= RF for p in t)]
not_once = sum(1 for t in fine_tris if cnt['solid'][t] != 1 or cnt['dotted'][t] != 1)
line('Z1 pieces off the finer grid %d, facing the wrong way %d; finer triangles within radius %d: %d, of which not a '
     'piece of exactly one solid and one dotted triangle: %d' % (off_grid, wrong_face, RF, len(fine_tris), not_once))
check('Z1', off_grid == 0 and wrong_face == 0 and not_once == 0 and fine_tris)

# ---------- Z2 ----------
SP = set(SUP); DP = set(DUP)
EDGES = collections.defaultdict(list)          # fine midpoint -> (layer, slant)
for name, T in (('solid', SOLID), ('dotted', DOTTED)):
    seen = set()
    for tri, sg in T:
        for p, q in itertools.combinations(tri, 2):
            e = frozenset((p, q))
            if e in seen: continue
            seen.add(e)
            d = (q[0] - p[0], q[1] - p[1])
            if d[1] < 0 or (d[1] == 0 and d[0] < 0): d = (-d[0], -d[1])
            slant = {(1, 0): 'horizontal', (0, 1): '60', (-1, 1): '120'}[d]
            EDGES[fine(mid(p, q))].append((name, slant))
pts = [(A, B) for A in range(-RF, RF + 1) for B in range(-RF, RF + 1) if nrmF((A, B)) <= RF]
quarter_bad = mid_bad = 0
qc = collections.Counter()
for P in pts:
    q = (P[0] % 2, P[1] % 2); qc[q] += 1
    where = 'solid' if P in SP else 'dotted' if P in DP else 'neither'
    if {(0, 0): 'solid', (1, 0): 'dotted'}.get(q, 'neither') != where: quarter_bad += 1
    es = sorted(EDGES.get(P, []))
    if where == 'solid': good = es == [('dotted', 'horizontal')]
    elif where == 'dotted': good = es == [('solid', 'horizontal')]
    else: good = len(es) == 2 and es[0][0] == 'dotted' and es[1][0] == 'solid' and \
                 es[0][1] != 'horizontal' and es[1][1] != 'horizontal' and es[0][1] != es[1][1]
    if not good: mid_bad += 1
# two corner pieces meet at the middle of a horizontal edge
meet_bad = 0
for name, T, other in (('solid', SOLID, DP), ('dotted', DOTTED, SP)):
    for tri, sg in T:
        if not inside(tri, 6): continue
        corner, middle = pieces(tri)
        for p, q in itertools.combinations(tri, 2):
            if p[1] != q[1]: continue
            m = fine(mid(p, q))
            if m not in other or not (m in corner[p] and m in corner[q]): meet_bad += 1
def rotF(P): return (-P[1], P[0] + P[1])
sigma = {(0, 0): (0, 0), (1, 0): (0, 1), (0, 1): (1, 1), (1, 1): (1, 0)}
rot_bad = sum(1 for P in pts if (rotF(P)[0] % 2, rotF(P)[1] % 2) != sigma[(P[0] % 2, P[1] % 2)])
half_bad = sum(1 for P in pts if ((-P[0]) % 2, (-P[1]) % 2) != (P[0] % 2, P[1] % 2))
dp_turned = {rotF(P) for P in DP if nrmF(P) <= RF}
q01 = {P for P in pts if (P[0] % 2, P[1] % 2) == (0, 1)}
line('Z2 finer points within radius %d: %d, by quarter %s; quarter not as predicted %d; middles not as predicted %d; '
     'horizontal middles not where two corner pieces meet %d' % (RF, len(pts), dict(sorted(qc.items())), quarter_bad,
                                                                   mid_bad, meet_bad))
line('  60-degree turn about a solid point: quarters not moved as predicted %d; half-turn: quarters moved %d; dotted '
     'corners turned by 60 degrees = quarter (0, 1): %s' % (rot_bad, half_bad, dp_turned == q01))
check('Z2', quarter_bad == 0 and mid_bad == 0 and meet_bad == 0 and rot_bad == 0 and half_bad == 0 and dp_turned == q01)

# ---------- Z3 ----------
def X(p): return p[0] + p[1] / 2
def box(tri): return (min(X(p) for p in tri), max(X(p) for p in tri), min(p[1] for p in tri), max(p[1] for p in tri))
BOX = collections.defaultdict(list)
for tri, sg in DOTTED: BOX[box(tri)].append((tri, sg))
def lone(tri):
    ys = [p[1] for p in tri]
    return next(p for p in tri if ys.count(p[1]) == 1)
pairs = bad3 = 0
for tri, sg in SOLID:
    if not inside(tri, 6): continue
    cand = BOX[box(tri)]
    if len(cand) != 1: bad3 += 1; continue
    dtri, dsg = cand[0]; pairs += 1
    if orient(dtri) == orient(tri): bad3 += 1; continue
    sx = {X(p): s for p, s in zip(tri, sg)}; dx = {X(p): s for p, s in zip(dtri, dsg)}
    if sx != dx: bad3 += 1; continue
    a, t = lone(tri), lone(dtri)
    s_side = [p for p in tri if p != a]; d_side = [p for p in dtri if p != t]
    if fine(t) != fine(mid(*s_side)) or fine(a) != fine(mid(*d_side)): bad3 += 1; continue
    sc, sm = pieces(tri); dc, dm = pieces(dtri)
    s_pts = set().union(*sc.values()); d_pts = set().union(*dc.values())
    if any(fine(p) in s_pts for p in d_side) or any(fine(p) in d_pts for p in s_side): bad3 += 1; continue
    shared = (set(sc.values()) | {sm}) & (set(dc.values()) | {dm})
    if len(shared) != 2 or sm != dc[t] or sc[a] != dm: bad3 += 1; continue
centres_hit = 0
for T, otherP in ((SOLID, set(UP['dotted'])), (DOTTED, set(UP['solid']))):
    for tri, sg in T:
        if not inside(tri, 6): continue
        c = (sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3)
        if c in otherP: centres_hit += 1
line('Z3 solid triangles within radius 6 with their dotted partner: %d; pairs not as predicted %d; corners of one '
     'layer at the centre of a triangle of the other %d' % (pairs, bad3, centres_hit))
check('Z3', pairs > 0 and bad3 == 0 and centres_hit == 0)

# ---------- Z4 ----------
def fb(c):
    return lambda P: -1 if (P[0] - P[1]) % 3 == c else 1
res4 = {}
for c in range(3):
    f = fb(c)
    for name, T in (('solid', SOLID), ('dotted', DOTTED)):
        by_kind = collections.defaultdict(lambda: [0, 0])
        for tri, sg in T:
            if not inside(tri, 8): continue
            o = orient(tri)
            for p, s in zip(tri, sg):
                ps = f(fine(p)) if o == 'u' else -f(fine(p))
                by_kind[kind(p)][0] += (ps == s); by_kind[kind(p)][1] += 1
        res4[(c, name)] = {k: tuple(v) for k, v in sorted(by_kind.items())}
        line('Z4 finer field of kind %d, %s corner pieces: agree / corners, by kind of point %s' % (c, name, res4[(c, name)]))
def all_kinds(d, v): return [k for k, (a, n) in d.items() if (a == n if v else a == 0)]
good4 = True
for c in range(3):
    s, d = res4[(c, 'solid')], res4[(c, 'dotted')]
    if c == 2:
        good4 &= len(all_kinds(s, True)) == 3 and len(all_kinds(d, False)) == 3
    else:
        good4 &= len(all_kinds(s, True)) == 1 and len(all_kinds(s, False)) == 2
        good4 &= len(all_kinds(d, True)) == 2 and len(all_kinds(d, False)) == 1
check('Z4', good4)

# ---------- Z5 ----------
def search(centre, r, mode, cap):
    cA, cB = centre
    P = [(A, B) for A in range(cA - r, cA + r + 1) for B in range(cB - r, cB + r + 1) if nrmF((A - cA, B - cB)) <= r]
    S = set(P)
    tris = [tuple(t) for A, B in P for t in (FUP(A, B), FDN(A, B)) if all(p in S for p in t)]
    fixed = {}
    for p in P:
        if p[0] % 2 == 0 and p[1] % 2 == 0: fixed[p] = SUP[p]
        elif p[0] % 2 == 1 and p[1] % 2 == 0 and mode != 'solid': fixed[p] = DUP[p] if mode == 'same' else -DUP[p]
    free = [p for p in P if p not in fixed]
    f2 = fb(2)
    f2_fills = all(f2(p) == v for p, v in fixed.items()) and all(len({f2(p) for p in t}) > 1 for t in tris)
    for t in tris:
        if all(p in fixed for p in t) and len({fixed[p] for p in t}) == 1: return 0, 0, len(free), f2_fills
    dom = {p: {1, -1} for p in free}
    def val(p):
        if p in fixed: return fixed[p]
        return next(iter(dom[p])) if len(dom[p]) == 1 else None
    changed = True
    while changed:
        changed = False
        for t in tris:
            vs = [val(p) for p in t]
            unk = [p for p, v in zip(t, vs) if v is None]
            kn = [v for v in vs if v is not None]
            if not unk and len(set(kn)) == 1: return 0, sum(len(dom[p]) == 1 for p in free), len(free), f2_fills
            if len(unk) == 1 and len(kn) == 2 and kn[0] == kn[1] and kn[0] in dom[unk[0]]:
                dom[unk[0]].discard(kn[0]); changed = True
                if not dom[unk[0]]: return 0, sum(len(dom[p]) == 1 for p in free), len(free), f2_fills
    forced = sum(len(dom[p]) == 1 for p in free)
    order = sorted(free, key=lambda p: (len(dom[p]), nrmF((p[0] - cA, p[1] - cB)), p))
    tris_of = collections.defaultdict(list)
    for t in tris:
        for p in t: tris_of[p].append(t)
    asg = dict(fixed); count = [0]
    def fits(p):
        for t in tris_of[p]:
            if all(q in asg for q in t) and asg[t[0]] == asg[t[1]] == asg[t[2]]: return False
        return True
    def dfs(k):
        if count[0] >= cap: return
        if k == len(order): count[0] += 1; return
        p = order[k]
        for s in sorted(dom[p]):
            asg[p] = s
            if fits(p): dfs(k + 1)
            del asg[p]
            if count[0] >= cap: return
    dfs(0)
    return count[0], forced, len(free), f2_fills
CENTRES = [(A, B) for B in (0, 1) for A in range(6)]
CAP = {1: 10 ** 7, 2: 10 ** 7, 3: 10 ** 7, 4: 100000, 5: 1, 6: 1}
z5 = {'solid': True, 'same': True, 'mirrored': True}
for mode in ('solid', 'same', 'mirrored'):
    for r in range(1, 7):
        row = []
        for c in CENTRES:
            n, forced, nfree, f2ok = search(c, r, mode, 1 if mode == 'solid' else CAP[r])
            row.append((c, n, forced, nfree, f2ok))
            if mode == 'solid' and (n == 0 or not f2ok): z5['solid'] = False
            if mode == 'same' and r >= 2 and n != 0: z5['same'] = False
            if mode == 'mirrored' and (n == 0 or not f2ok or (r >= 2 and CAP[r] > 1 and n < 2)): z5['mirrored'] = False
        cp = 1 if mode == 'solid' else CAP[r]
        capped = ' (counts capped at %d)' % cp if cp < 10 ** 7 else ''
        line('Z5 %s, radius %d%s: fills per centre %s' % (mode, r, capped, [n for c, n, fo, nf, f2 in row]))
        line('    free points %s; forced by one small triangle (after propagation) %s; finer field of kind 2 a fill %s'
             % ([nf for c, n, fo, nf, f2 in row], [fo for c, n, fo, nf, f2 in row], [f2 for c, n, fo, nf, f2 in row]))
line('  centres, in order: %s' % CENTRES)
check('Z5', all(z5.values()), str(z5))
line()
for n in ('Z0', 'Z1', 'Z2', 'Z3', 'Z4', 'Z5'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'zoomed_layers.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

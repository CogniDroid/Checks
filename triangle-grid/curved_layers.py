# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Curved points") and section 3 ("Both layers,
# zoomed in"): a curved point made in the finer grid that both layers share, and what happens to each layer and its
# signs across the seam.
# Written on 2 Jan 2027 (test 3 of that day with both layers; seam_schemas.py and field_curved_points.py used the solid
# layer only). The construction is mine. Predictions written here before the first run. A test of its own: it shares no
# code or result with the other scripts.
#
# Set-up (written again). The finer grid: points (A, B) = 2(x, y), x, y in grid steps, point = x*(1, 0) + y*(1/2,
# sqrt3/2). Solid corners (2i, 2j), dotted corners (2i + 1, 2j); the other points are where a slanted solid side and a
# slanted dotted side cross. b(i, j) = + unless (i - j) mod 3 = 1. Solid up triangle (i, j), (i+1, j), (i, j+1) with
# b, down (i+1, j), (i, j+1), (i+1, j+1) with b flipped. Dotted (rule 1 of section 1's table): up (i+1/2, j),
# (i+3/2, j), (i+1/2, j+1) with the flipped b of (i, j+1), (i+1, j+1), (i+1, j), down (i+1/2, j+1), (i+3/2, j+1),
# (i+3/2, j) with b of (i+1, j), (i+2, j), (i+1, j+1); rule 5: every dotted sign flipped.
# A curved point at a point C of the finer grid: a wedge of k x 60 degrees taken out at C (n = 6 - k small triangles
# left round it) or put in (n = 6 + k), the edges glued by the turn of k x 60 degrees about C (Volterra's construction).
# Seam: a ray from C along one of the six grid directions; the triangle on the right of each edge on the ray is glued
# to the triangle on the left of the turned edge (a wedge put in is the same gluing with the turn the other way, from
# the turned ray). A layer crosses the seam whole when the turn maps its triangles onto its triangles. A glued edge of a
# layer: kept (the attracted joining holds across it), turned over (equal signs at both ends), or neither.
# Kind of a point: (i - j) mod 3 for the solid corner (i, j) and for the dotted corner (i + 1/2, j).
#
# Predictions (written before the first run; the reasons by hand are mine):
#  C1. Grids. For n = 4, 5, 7, 8 a layer crosses the seam whole exactly when C is a corner of that layer: at a solid
#      corner the dotted layer breaks along the seam (it comes back as the layer shifted half a step along another
#      grid line), at a dotted corner the solid layer breaks, at a crossing point both break. For n = 3 and 9 (a
#      half-turn) both layers cross whole at every point of the finer grid; where C is not a corner of a layer, that
#      layer has a side with C as its middle, folded onto itself.
#  C2. Signs at a corner of the layer, n = 4, 5, 7, 8 (the solid case as section 1 states it): n = 4 and 8 keep every
#      glued edge; n = 5 and 7 turn every glued edge over at the layer's own odd-sign points (solid: star centres, kind
#      1; dotted: kind 2, where its up triangles carry their odd +), and leave a mixture at the other two kinds. The
#      same for the dotted layer under rule 1 and rule 5.
#  C3. Signs for n = 3 and 9, both layers, every point of the finer grid in one period (twelve), full glued edges only:
#      every glued edge of both layers turned over exactly at the four points where the half-turn flips every sign
#      (two_layers.py: in grid steps (0, 1/2), (1, 0), (3/2, 1/2), (5/2, 0)), a mixture at the other eight. Rule 5
#      the same.
# Outcome (first run): all held, for the dotted layer by rule 1 and by rule 5 alike. C1: at n = 4, 5, 7, 8 each layer
# crosses whole exactly at its own corners, both break at the crossing points; at n = 3 and 9 both cross whole at all
# twelve points. C2: at a layer's corner, n = 4 and 8 keep all 54 glued edges; n = 5 and 7 turn all 54 over at the
# layer's odd-sign points (solid kind 1, dotted kind 2) and keep 18 of 54 (the other 36 neither) at the other kinds.
# C3: n = 3 and 9 turn every full glued edge of both layers over at the four predicted points (54 at a corner of the
# layer, 16 otherwise), and leave 18 kept / 36 neither (at a corner) or 4 kept / 12 neither (otherwise) at the other
# eight. The folded side at a point that is not a corner of the layer is by hand only (not checked here).
# Writes results/curved_layers.txt.
import os, itertools, collections
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
def b(i, j): return -1 if (i - j) % 3 == 1 else 1
N = 14
def layers(rule5):
    S, D = {}, {}
    for i in range(-N, N):
        for j in range(-N, N):
            for cs, sg in ((((2 * i, 2 * j), (2 * i + 2, 2 * j), (2 * i, 2 * j + 2)), (b(i, j), b(i + 1, j), b(i, j + 1))),
                           (((2 * i + 2, 2 * j), (2 * i, 2 * j + 2), (2 * i + 2, 2 * j + 2)),
                            (-b(i + 1, j), -b(i, j + 1), -b(i + 1, j + 1)))):
                S[frozenset(cs)] = dict(zip(cs, sg))
            f = -1 if rule5 else 1
            for cs, sg in ((((2 * i + 1, 2 * j), (2 * i + 3, 2 * j), (2 * i + 1, 2 * j + 2)),
                            (-b(i, j + 1), -b(i + 1, j + 1), -b(i + 1, j))),
                           (((2 * i + 1, 2 * j + 2), (2 * i + 3, 2 * j + 2), (2 * i + 3, 2 * j)),
                            (b(i + 1, j), b(i + 2, j), b(i + 1, j + 1)))):
                D[frozenset(cs)] = {p: f * s for p, s in zip(cs, sg)}
    return {'solid': S, 'dotted': D}
def nrm(P): return max(abs(P[0]), abs(P[1]), abs(P[0] + P[1]))
def rot(P, C, k):
    x, y = P[0] - C[0], P[1] - C[1]
    for _ in range(k % 6): x, y = -y, x + y
    return (C[0] + x, C[1] + y)
DIRS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
def cart(P): return (Fr(P[0]) + Fr(P[1], 2), Fr(P[1]))       # y up to the factor sqrt3/2, which keeps the sign
def cross(u, v): return u[0] * v[1] - u[1] * v[0]
def whole(L, C, k, R=16):
    bad = 0; n = 0
    for t in L:
        if any(nrm((p[0] - C[0], p[1] - C[1])) > R for p in t): continue
        n += 1
        if frozenset(rot(p, C, k) for p in t) not in L: bad += 1
    return n > 0 and bad == 0
def edges_on_ray(L, C, u, T=18):
    es = set()
    for t in L:
        for p, q in itertools.combinations(sorted(t), 2):
            ps = []
            for P in (p, q):
                d = (P[0] - C[0], P[1] - C[1])
                if cross(d, u) != 0: break
                # parameter along u (u a unit step of the finer grid)
                par = d[0] // u[0] if u[0] else d[1] // u[1]
                if (u[0] and d[0] % u[0]) or (u[1] and d[1] % u[1]): break
                if par < 0 or par > T: break
                ps.append((par, P))
            else:
                ps.sort(); es.add((ps[0][1], ps[1][1]))
    return sorted(es)
def side_tri(L, p, q, want_right):
    """The triangle of L on the right (or left) of the directed edge p -> q."""
    res = []
    for t in L:
        if p in t and q in t:
            r = next(x for x in t if x != p and x != q)
            c = cross((cart(q)[0] - cart(p)[0], cart(q)[1] - cart(p)[1]), (cart(r)[0] - cart(p)[0], cart(r)[1] - cart(p)[1]))
            if (c < 0) == want_right: res.append(t)
    return res[0] if res else None
def glue(L, C, k, u):
    """Classify every glued full edge of L on the seam along u (turn k x 60 degrees)."""
    tally = collections.Counter()
    for p, q in edges_on_ray(L, C, u):
        t1 = side_tri(L, p, q, True)
        p2, q2 = rot(p, C, k), rot(q, C, k)
        t2 = side_tri(L, p2, q2, False)
        if t1 is None or t2 is None: tally['missing'] += 1; continue
        s1, s2 = L[t1], L[t2]
        a, c = (s1[p], s2[p2]), (s1[q], s2[q2])
        if a[0] == -a[1] and c[0] == -c[1]: tally['kept'] += 1
        elif a[0] == a[1] and c[0] == c[1]: tally['turned over'] += 1
        else: tally['neither'] += 1
    return tally
def what(C):
    if C[0] % 2 == 0 and C[1] % 2 == 0: return 'solid', (C[0] // 2 - C[1] // 2) % 3
    if C[0] % 2 == 1 and C[1] % 2 == 0: return 'dotted', ((C[0] - 1) // 2 - C[1] // 2) % 3
    return 'crossing', None
CENTRES = [(A, B) for B in (0, 1) for A in range(6)]
TURNS = [(1, 5), (2, 4), (3, 3), (-1, 7), (-2, 8), (-3, 9)]           # (k, n)
FLIP_ALL = {(0, 1), (2, 0), (3, 1), (5, 0)}                             # in the finer grid: (0,1/2), (1,0), (3/2,1/2), (5/2,0)
bad1 = bad2 = bad3 = 0
for rule5 in (False, True):
    LY = layers(rule5)
    rule = 5 if rule5 else 1
    line('Dotted layer by rule %d' % rule)
    for C in CENTRES:
        kindC = what(C)
        for k, n in TURNS:
            row = []
            for lname in ('solid', 'dotted'):
                L = LY[lname]
                w = whole(L, C, k)
                corner = kindC[0] == lname
                pred_whole = corner or abs(k) == 3
                if w != pred_whole: bad1 += 1
                if not w:
                    row.append('%s breaks' % lname); continue
                tallies = [glue(L, C, k, u) for u in DIRS]
                tot = sum(tallies, collections.Counter())
                row.append('%s whole %s' % (lname, dict(sorted(tot.items()))))
                if tot.get('missing'): bad2 += 1
                if abs(k) == 3:
                    all_turned = tot.get('turned over', 0) > 0 and set(tot) == {'turned over'}
                    if all_turned != (C in FLIP_ALL): bad3 += 1
                    if C not in FLIP_ALL and set(tot) <= {'kept'}: bad3 += 1
                elif corner:
                    odd_kind = 1 if lname == 'solid' else 2
                    if abs(k) == 2:
                        if set(tot) != {'kept'}: bad2 += 1
                    elif kindC[1] == odd_kind:
                        if set(tot) != {'turned over'}: bad2 += 1
                    else:
                        if len(set(tot)) < 2: bad2 += 1
            line('  C = %s (%s%s), n = %d: %s' % (C, kindC[0], '' if kindC[1] is None else ' kind %d' % kindC[1], n,
                                                  '; '.join(row)))
line('C1 grids not as predicted %d; C2 signs at corners not as predicted %d; C3 half-turn signs not as predicted %d'
     % (bad1, bad2, bad3))
check('C1', bad1 == 0); check('C2', bad2 == 0); check('C3', bad3 == 0)
line()
for n_ in ('C1', 'C2', 'C3'): line('%s: %s' % (n_, 'held' if ok.get(n_, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'curved_layers.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

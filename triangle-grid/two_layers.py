# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Duality": the dotted triangle is the solid one
# mirrored, half a step along the strip, with the same signs; "The whole field": a solid grid with a dotted one over it,
# shifted by half a step) and section 2 ("The field read as stars"); prepares a test of curved points with both layers
# (seam_schemas.py used the solid layer only).
# Written on 2 Jan 2027. Predictions written here before the first run; the readings are mine. A test of its own: it
# shares no code or result with the other scripts.
#
# The two layers as the figure of section 1 draws them (field-canvas in triangle-figures.typ): point (i, j) =
# i*(1, 0) + j*(1/2, sqrt3/2); b(i, j) = + unless (i - j) mod 3 = 1. Solid: the up triangle (i, j), (i+1, j), (i, j+1)
# with the signs b, the down triangle (i+1, j), (i, j+1), (i+1, j+1) with the flipped signs. Dotted: the same grid moved
# by (1/2, 0); its up triangle (i+1/2, j), (i+3/2, j), (i+1/2, j+1) carries, in that order, the flipped signs of (i, j+1),
# (i+1, j+1), (i+1, j) (the solid down triangle of the same band, mirrored top to bottom); its down triangle (i+1/2, j+1),
# (i+3/2, j+1), (i+3/2, j) carries b at (i+1, j), (i+2, j), (i+1, j+1) (the solid up triangle, mirrored).
# Read as stars (section 2): a corner is a ray, its sign the ray's sign, its place the ray's term.
# Predictions (written before the first run).
#  T0. (method) Both layers keep the triangle rule and join the attracted way (as section 1 says for the first duality
#      rule).
#  T1. No dotted corner is a solid corner; each dotted corner is the midpoint of a horizontal solid edge. So read as
#      stars the two layers share no term: no dotted ray ever meets a solid ray.
#  T2. A turn by 60 or 120 degrees about a solid point keeps the solid grid but not the dotted one (by hand: it moves the
#      half-step (1/2, 0) to (0, 1/2) or (-1/2, 1/2), which differ from it by no grid step).
#  T3. (a guess, by searching every centre on a grid of sixths and every turn by 60k degrees) the turns that keep both
#      grids are the half-turns only, about the solid points, the dotted points and the midpoints between them; and the
#      half-turns that also keep both layers' signs (or flip them all) are fewer still.
#  T4. So a wedge cut with both layers kept is possible only for half-turns: a point with 3 or 9 triangles, not 5 or 7.
# Outcome (first run): all held. T0: both layers keep the rule and join the attracted way (870 and 811 shared edges
# within radius 10). T1: 841 dotted points, none of them solid, all midpoints of horizontal solid edges. T2: 60 and 120
# degrees about a solid point keep the solid grid only. T3/T4: on one cell, only half-turns keep both grids, about four
# centres: a solid point (0, 0), a dotted point (1/2, 0), and (0, 1/2), (1/2, 1/2); the half-turn about (0, 1/2) flips
# every sign of both layers, the others mix them.
# Added after the first run, before the second (predictions written before the second run): the signs repeat only every
# three steps, so the sign part of T3 is searched again over a whole period (three cells along a row), and:
#  T5. (by hand) no centre of a half-turn found is a point of both layers (T1); each is a point of at most one layer and
#      the midpoint of an edge in the other, or an edge midpoint in both; a half-turn about an edge's midpoint swaps the
#      edge's two ends, so a wedge of 180 degrees cut there and glued would join the edge's ends into one point. So no
#      curved point keeps both layers as grids of triangles: at 60 or 120 degrees the dotted grid no longer matches
#      across the cut (T2); at 180 degrees one layer at least has an edge folded onto itself.
#  T6. (a guess) over the whole period, the half-turns that flip every sign of both layers lie at (0, 1/2) and its
#      shifts by the field's period only, and none keeps every sign.
# Outcome (second run): T0 to T5 held as in the first run; T6 failed. Over the whole period (three cells along a row)
# 12 half-turns keep both grids: about the solid points (0, 0), (1, 0), (2, 0), the dotted points (1/2, 0), (3/2, 0),
# (5/2, 0), and the six points (a, 1/2), a = 0, 1/2, ..., 5/2, which are midpoints of edges in both grids. None keeps
# every sign; four flip every sign of both layers: (0, 1/2), (3/2, 1/2), (1, 0), (5/2, 0). The script was checked
# first: its T6 test is the prediction as written (shifts of (0, 1/2) by the period only). The prediction missed that a
# half-turn followed by a shift is a half-turn about a centre moved by half that shift (by hand), so the centres that
# flip every sign are (0, 1/2) plus half of the field's period steps; within the strip these are exactly the four
# found. Two of them are points of one layer only: (1, 0), a solid point and a star centre, and (5/2, 0), a dotted
# point. T3's wording ("the midpoints between them") was looser than its test, which checked only that every turn
# found is a half-turn; the centres found are the ones listed here.
# Writes results/two_layers.txt.
import os, itertools, collections
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
H = Fr(1, 2)
def b(i, j): return -1 if (i - j) % 3 == 1 else 1
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def rot(p, k=1):
    a, c = p
    for _ in range(k % 6): a, c = -c, a + c
    return (a, c)
N = 14
SOLID, DOTTED = [], []
for i in range(-N, N):
    for j in range(-N, N):
        SOLID.append(('S', ((i, j), (i + 1, j), (i, j + 1)), (b(i, j), b(i + 1, j), b(i, j + 1))))
        SOLID.append(('S', ((i + 1, j), (i, j + 1), (i + 1, j + 1)), (-b(i + 1, j), -b(i, j + 1), -b(i + 1, j + 1))))
        DOTTED.append(('D', ((i + H, j), (i + 1 + H, j), (i + H, j + 1)), (-b(i, j + 1), -b(i + 1, j + 1), -b(i + 1, j))))
        DOTTED.append(('D', ((i + H, j + 1), (i + 1 + H, j + 1), (i + 1 + H, j)), (b(i + 1, j), b(i + 2, j), b(i + 1, j + 1))))
def nrm(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1]))
def inner(tri, r): return all(nrm(p) <= r for p in tri[1])

# ---------- T0 ----------
def rules(T, r):
    bad_rule = sum(1 for t in T if inner(t, r) and len(set(t[2])) == 1)
    E = collections.defaultdict(list)
    for t in T:
        if not inner(t, r): continue
        for (p, s), (q, u) in itertools.combinations(zip(t[1], t[2]), 2):
            E[frozenset((p, q))].append({p: s, q: u})
    bad_join = sum(1 for e, x in E.items() if len(x) == 2 and not all(x[0][p] == -x[1][p] for p in e))
    shared = sum(1 for x in E.values() if len(x) == 2)
    return bad_rule, bad_join, shared
for name, T in (('solid', SOLID), ('dotted', DOTTED)):
    br, bj, sh = rules(T, 10)
    line('T0 %s layer (radius 10): triangles breaking the rule %d; shared edges %d, not joined the attracted way %d'
         % (name, br, sh, bj))
    check('T0', br == 0 and bj == 0 and sh > 0, name)

# ---------- T1 ----------
sp = {p for t in SOLID for p in t[1]}; dp = {p for t in DOTTED for p in t[1]}
mids = {(Fr(a) + H, Fr(c)) for (a, c) in sp}          # midpoints of horizontal solid edges
line('T1 solid points %d, dotted points %d, in common %d; dotted points that are midpoints of horizontal solid edges: '
     '%d of %d' % (len(sp), len(dp), len(sp & dp), sum(1 for p in dp if p in mids), len(dp)))
check('T1', not (sp & dp) and all(p in mids for p in dp))

# ---------- T2, T3 ----------
def turn_about(c, k):
    def f(p): return add(c, rot(sub(p, c), k))
    return f
def keeps(T, f, r, allT):
    """Does f map every triangle of T within r to a triangle of allT; and how are the signs: kept, flipped, or neither."""
    index = {frozenset(t[1]): t for t in allT}
    how = collections.Counter()
    for t in T:
        if not inner(t, r): continue
        img = tuple(f(p) for p in t[1])
        u = index.get(frozenset(img))
        if u is None: return None
        su = dict(zip(u[1], u[2])); st = [su[q] for q in img]
        how['kept' if st == list(t[2]) else 'flipped' if st == [-x for x in t[2]] else 'neither'] += 1
    return how
ALL = SOLID + DOTTED
centres = [(Fr(a, 6), Fr(c, 6)) for a in range(6) for c in range(6)]
found = []
for c in centres:
    for k in range(1, 6):
        f = turn_about(c, k)
        hs = keeps(SOLID, f, 6, ALL); hd = keeps(DOTTED, f, 6, ALL)
        if hs is None or hd is None: continue
        same_layer = all(frozenset(f(p) for p in t[1]) in {frozenset(u[1]) for u in SOLID} for t in SOLID if inner(t, 3))
        found.append((c, 60 * k, same_layer, dict(hs), dict(hd)))
line('T2/T3 turns by 60k degrees about centres on a grid of sixths (one cell) that keep both grids:')
for c, deg, same, hs, hd in found:
    line('  about (%s, %s), %d degrees: layers kept in place %s; solid signs %s; dotted signs %s'
         % (c[0], c[1], deg, same, hs, hd))
f60 = turn_about((0, 0), 1); f120 = turn_about((0, 0), 2)
t2 = keeps(SOLID, f60, 6, SOLID) is not None and keeps(DOTTED, f60, 6, ALL) is None and \
     keeps(SOLID, f120, 6, SOLID) is not None and keeps(DOTTED, f120, 6, ALL) is None
line('T2 about a solid point: 60 and 120 degrees keep the solid grid and not the dotted one: %s' % t2)
check('T2', t2)
check('T3', found and all(deg == 180 for c, deg, same, hs, hd in found))
kinds = collections.Counter('solid point' if c[0].denominator == 1 and c[1].denominator == 1 else
                            'dotted point' if c[0].denominator == 2 and c[1].denominator == 1 else
                            'other (%s, %s)' % c for c, deg, same, hs, hd in found)
line('  centres found: %s' % dict(kinds))
sign_kept = [(c, deg) for c, deg, same, hs, hd in found if set(hs) <= {'kept'} and set(hd) <= {'kept'}]
sign_flip = [(c, deg) for c, deg, same, hs, hd in found if set(hs) <= {'flipped'} and set(hd) <= {'flipped'}]
line('  of these, keeping every sign of both layers: %d; flipping every sign of both: %d' % (len(sign_kept), len(sign_flip)))
check('T4', found and all(deg == 180 for c, deg, same, hs, hd in found))

# ---------- T5, T6 (added after the first run) ----------
cent3 = [(Fr(a, 6), Fr(c, 6)) for a in range(18) for c in range(6)]
found3 = []
for c in cent3:
    f = turn_about(c, 3)
    hs = keeps(SOLID, f, 6, ALL); hd = keeps(DOTTED, f, 6, ALL)
    if hs is None or hd is None: continue
    found3.append((c, dict(hs), dict(hd)))
def where(c):
    tags = []
    if c[0].denominator == 1 and c[1].denominator == 1: tags.append('solid point')
    if (c[0] - H).denominator == 1 and c[1].denominator == 1: tags.append('dotted point')
    if not tags: tags.append('edge midpoint in both')
    return ', '.join(tags)
line('T5/T6 half-turns over a whole period (three cells along a row) that keep both grids: %d' % len(found3))
for c, hs, hd in found3:
    line('  about (%s, %s) [%s]: solid signs %s; dotted signs %s' % (c[0], c[1], where(c), hs, hd))
both_points = [c for c, hs, hd in found3 if where(c) == 'solid point, dotted point']
check('T5', found3 and not both_points)
flip_all = [c for c, hs, hd in found3 if set(hs) == {'flipped'} and set(hd) == {'flipped'}]
keep_all = [c for c, hs, hd in found3 if set(hs) == {'kept'} and set(hd) == {'kept'}]
line('  flipping every sign of both layers: %s; keeping every sign: %s' % ([(str(a), str(c_)) for a, c_ in flip_all], keep_all))
check('T6', not keep_all and flip_all and all(((a - 0) % 1 == 0) and (c_ - H) % 1 == 0 and (a - (c_ - H)) % 3 == 0 for a, c_ in flip_all))
line()
for n in ('T0', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'two_layers.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

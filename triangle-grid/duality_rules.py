# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("An early drawing": the overlapping pairs and
# their table of rows 1 to 8; "The whole field, rebuilt from the rules": the duality rules and the dotted grid).
# Written on 2 Jan 2027, after Dries's reminder of that day: the phasing (overlapping) triangle is not always the
# perfect dual; there are 24 combinations, and that without zooming in. zoomed_layers.py, bent_triangles.py and
# both_ways.py used the first duality rule only (rows 1 and 2, corners and axis kept), as the figure of the whole field
# draws it. Here the four rules of the table, each used on the whole field as section 1 does, with the six sign
# patterns of a triangle each (4 x 6 = 24). The exact forms are mine. Predictions written here before the first run.
# A test of its own: it shares no code or result with the other scripts.
#
# Set-up (written again). Point (x, y) = x*(1, 0) + y*(1/2, sqrt3/2); b(i, j) = + unless (i - j) mod 3 = 1; solid up
# (i, j), (i+1, j), (i, j+1) with b, down (i+1, j), (i, j+1), (i+1, j+1) with b flipped. Each solid triangle has one
# overlapping dotted partner over the same stretch of its band, the solid one mirrored top to bottom (corner above
# corner), so half a step along the row. The axis: the solid triangle's lone corner (alone on its row) and the
# partner's; the other two corners are off the axis. The four rules (section 1's table):
#   rule 1 (rows 1 and 2): off the axis kept, axis kept;   rule 3 (rows 3 and 4): off the axis flipped, axis kept;
#   rule 5 (rows 5 and 6): both flipped;                    rule 7 (rows 7 and 8): off the axis kept, axis flipped.
# Signs as bends (bent_triangles.py, an added assumption): + a corner a little over 60 degrees, - a little under, one
# amount per level; a triangle's bend = the sum of its corner signs. The finer field one level in: + unless
# (A - B) mod 3 = 2, on the grid of half size (A, B) = 2(x, y); up triangles carry it, down ones the flip.
#
# Predictions (written before the first run; the reasons by hand are mine):
#  D0. (control) Rule 1 gives exactly the dotted layer of section 1's figure of the whole field.
#  D1. Rules 1 and 5 keep the triangle rule and the attracted joining (one up sign per point). Rules 3 and 7 break the
#      triangle rule exactly at the dotted triangles whose partner has its odd sign on the axis, a third of them
#      (section 1 says this), and (by hand) break the joining at every dotted point: each point is on the axis of two
#      of its six dotted triangles and off it in four, and the rule flips one kind and not the other.
#  D2. Each field holds all six sign patterns of a solid triangle, so the four rules give the 24 combinations. Bends of
#      the pairs: rule 1, every pair bent the same way (pair total +-2); rule 5, every pair bent opposite ways (total
#      0); rule 3, two thirds the same way (total +-2) and a third with the dotted triangle bent three times the other
#      way (total -+2); rule 7, a third with the dotted triangle bent three times the same way (total +-4) and two
#      thirds opposite (total 0).
#  D3. One level in, against the solid layer's finer field, the dotted corner pieces carry: rule 1, the opposite sign
#      everywhere; rule 5, the same sign everywhere; rule 3, the same off the axis and the opposite on it; rule 7, the
#      opposite off the axis and the same on it.
#  D4. Rules 1 and 5 each give the dotted layer one finer field of section 3's form (of the six, + or - unless a kind):
#      the solid field flipped for rule 1, the solid field itself for rule 5; for rules 3 and 7 none of the six fits.
#      Levels 1 to 3, reading each small triangle with each layer's field: rule 1, every small triangle read oppositely
#      (both added: every angle 60 degrees), each solid and dotted triangle's place read 0 in all, each pair 2 x 2^k
#      times its bend; rule 5, every small triangle read the same way (both added: twice the bend), each place read
#      2 x 2^k times its own bend, each pair 0. So rule 1 cancels place by place and rule 5 pair by pair.
# Outcome (first run): all held. D0: rule 1 = the figure's 352 dotted triangles. D1: rules 1, 5 no broken triangle,
# one up sign at all 114 inner dotted points; rules 3, 7 break exactly the 98 of 294 whose partner has its odd sign on
# the axis, and no inner dotted point has a single up sign. D2: six patterns in each field; rule 1 147 + 147 pairs the
# same way; rule 5 147 + 147 opposite; rule 3 98 + 98 the same way, 49 + 49 with the dotted one bent three times the
# other way; rule 7 49 + 49 bent three times the same way, 98 + 98 opposite. D3 as predicted for every rule (882
# corners each). D4: rule 1 fits only the solid field flipped, rule 5 only the solid field; rules 3, 7 none; levels
# 1-3 (10,752 small triangles each): rule 1 read oppositely everywhere, places 0, pairs 2 x 2^k x bend; rule 5 read
# alike everywhere, places 2 x 2^k x bend, pairs 0.
# Not covered: rules mixed pair by pair; the other fills of the finer grid (zoomed_layers.py, Z5).
# Writes results/duality_rules.txt.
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
SOLID = []
for i in range(-N, N):
    for j in range(-N, N):
        I, J = Fr(i), Fr(j)
        SOLID.append((((I, J), (I + 1, J), (I, J + 1)), (b(i, j), b(i + 1, j), b(i, j + 1))))
        SOLID.append((((I + 1, J), (I, J + 1), (I + 1, J + 1)), (-b(i + 1, j), -b(i, j + 1), -b(i + 1, j + 1))))
FIGURE = []                                   # the dotted layer as section 1's figure of the whole field draws it
for i in range(-N, N):
    for j in range(-N, N):
        I, J = Fr(i), Fr(j)
        FIGURE.append((((I + H, J), (I + 1 + H, J), (I + H, J + 1)), (-b(i, j + 1), -b(i + 1, j + 1), -b(i + 1, j))))
        FIGURE.append((((I + H, J + 1), (I + 1 + H, J + 1), (I + 1 + H, J)), (b(i + 1, j), b(i + 2, j), b(i + 1, j + 1))))
def nrm(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1]))
def inside(tri, r): return all(nrm(p) <= r for p in tri)
def orient(tri):
    ys = sorted(p[1] for p in tri)
    return 'u' if ys[0] == ys[1] else 'd'
def lone(tri):
    ys = [p[1] for p in tri]
    return next(k for k in range(3) if ys.count(tri[k][1]) == 1)
def X(p): return p[0] + p[1] / 2
def partner_corner(p, tri):
    y0, y1 = min(q[1] for q in tri), max(q[1] for q in tri)
    y2 = y0 + y1 - p[1]
    return (X(p) - y2 / 2, y2)
RULES = {1: (1, 1), 3: (-1, 1), 5: (-1, -1), 7: (1, -1)}      # (factor off the axis, factor on it)
def dotted_layer(rule):
    off, ax = RULES[rule]; D = []
    for tri, sg in SOLID:
        a = lone(tri)
        D.append((tuple(partner_corner(p, tri) for p in tri),
                  tuple(s * (ax if k == a else off) for k, s in enumerate(sg)), tri, sg))
    return D
def f1(P): return -1 if (P[0] - P[1]) % 3 == 2 else 1
def fine(p): return (int(2 * p[0]), int(2 * p[1]))

# ---------- D0 ----------
fig = {frozenset(zip(t, s)) for t, s in FIGURE if inside(t, 8)}
r1 = {frozenset(zip(t, s)) for t, s, _, _ in dotted_layer(1) if inside(t, 8)}
line('D0 rule 1 within radius 8: %d dotted triangles, the figure %d, the same: %s' % (len(r1), len(fig), r1 == fig))
check('D0', r1 == fig and len(r1) > 0)

# ---------- D1, D2, D3 ----------
def kind_of(tri, sg): return next(k for k in range(3) if sg.count(sg[k]) == 1)
for rule in (1, 3, 5, 7):
    D = [d for d in dotted_layer(rule) if inside(d[2], 7)]
    broken = [d for d in D if len(set(d[1])) == 1]
    odd_on_axis = [d for d in D if kind_of(d[2], d[3]) == lone(d[2])]
    broken_ok = {id(d) for d in broken} == {id(d) for d in odd_on_axis} if rule in (3, 7) else not broken
    ups = collections.defaultdict(set)
    for t, s, _, _ in dotted_layer(rule):
        if not inside(t, 8): continue
        o = orient(t)
        for p, x in zip(t, s): ups[p].add(x if o == 'u' else -x)
    inner = [p for p in ups if nrm(p) <= 6]
    two_signs = sum(1 for p in inner if len(ups[p]) == 2)
    joining_ok = (two_signs == 0) if rule in (1, 5) else (two_signs == len(inner))
    line('D1 rule %d: dotted triangles %d, with three equal signs %d (partner\'s odd sign on the axis %d); dotted points '
         '%d, with no single up sign %d' % (rule, len(D), len(broken), len(odd_on_axis), len(inner), two_signs))
    check('D1', broken_ok and joining_ok, 'rule %d' % rule)
    patterns = {(orient(d[2]), d[3]) for d in D}
    pair = collections.Counter((sum(d[3]), sum(d[1])) for d in D)
    line('D2 rule %d: solid sign patterns present %d; pairs by (solid bend, dotted bend): %s'
         % (rule, len(patterns), dict(sorted(pair.items()))))
    want = {1: {(1, 1), (-1, -1)}, 5: {(1, -1), (-1, 1)}, 3: {(1, 1), (-1, -1), (1, -3), (-1, 3)},
            7: {(1, 3), (-1, -3), (1, -1), (-1, 1)}}[rule]
    thirds = True
    if rule == 3: thirds = pair[(1, -3)] * 2 == pair[(1, 1)] and pair[(-1, 3)] * 2 == pair[(-1, -1)]
    if rule == 7: thirds = pair[(1, 3)] * 2 == pair[(1, -1)] and pair[(-1, -3)] * 2 == pair[(-1, 1)]
    check('D2', len(patterns) == 6 and set(pair) == want and thirds, 'rule %d' % rule)
    rel = collections.Counter()
    for t, s, st, ss in D:
        o = 1 if orient(t) == 'u' else -1; a = lone(t)
        for k, (p, x) in enumerate(zip(t, s)):
            rel[('axis' if k == a else 'off', 'same' if o * f1(fine(p)) == x else 'opposite')] += 1
    line('D3 rule %d: dotted corner pieces against the solid finer field: %s' % (rule, dict(sorted(rel.items()))))
    want3 = {1: {('axis', 'opposite'), ('off', 'opposite')}, 5: {('axis', 'same'), ('off', 'same')},
             3: {('axis', 'opposite'), ('off', 'same')}, 7: {('axis', 'same'), ('off', 'opposite')}}[rule]
    check('D3', set(rel) == want3, 'rule %d' % rule)

# ---------- D4 ----------
def field_kind(k, P, c, sgn): return sgn * (-1 if (P[0] - P[1]) % 3 == c else 1)
for rule in (1, 3, 5, 7):
    D = [d for d in dotted_layer(rule) if inside(d[0], 7)]
    fits = []
    for sgn in (1, -1):
        for c in range(3):
            good = all(((1 if orient(t) == 'u' else -1) * field_kind(1, fine(p), c, sgn)) == x
                       for t, s, _, _ in D for p, x in zip(t, s))
            if good: fits.append((sgn, c))
    line('D4 rule %d: fields of the six that fit every dotted corner one level in: %s' % (rule, fits))
    if rule in (3, 7):
        check('D4', fits == [], 'rule %d' % rule); continue
    want = (-1, 2) if rule == 1 else (1, 2)
    if fits != [want]: check('D4', False, 'rule %d fits %s' % (rule, fits)); continue
    sgn_d = want[0]
    bad = 0; tally = collections.Counter()
    for k in (1, 2, 3):
        n = 2 ** k; ck = 2 if k % 2 == 1 else 1
        fs = lambda P: -1 if (P[0] - P[1]) % 3 == ck else 1
        fd = lambda P: sgn_d * fs(P)
        place_s = collections.defaultdict(lambda: [0, 0]); place_d = collections.defaultdict(lambda: [0, 0])
        R = 4
        for A in range(-R * n, R * n):
            for B in range(-R * n, R * n):
                for o, pts, cen in (('u', ((A, B), (A + 1, B), (A, B + 1)), (Fr(3 * A + 1, 3 * n), Fr(3 * B + 1, 3 * n))),
                                    ('d', ((A + 1, B), (A, B + 1), (A + 1, B + 1)), (Fr(3 * A + 2, 3 * n), Fr(3 * B + 2, 3 * n)))):
                    ov = 1 if o == 'u' else -1
                    rs = sum(ov * fs(P) for P in pts); rd = sum(ov * fd(P) for P in pts)
                    tally[(rule, k, rs, rd)] += 1
                    if rule == 1 and rs + rd != 0: bad += 1
                    if rule == 5 and rs != rd: bad += 1
                    x, y = cen
                    i, j = math.floor(x), math.floor(y); key_s = ('u' if (x - i) + (y - j) < 1 else 'd', i, j)
                    xd = x - H; i2, j2 = math.floor(xd), math.floor(y)
                    key_d = ('u' if (xd - i2) + (y - j2) < 1 else 'd', i2, j2)
                    place_s[key_s][0] += rs; place_s[key_s][1] += rd
                    place_d[key_d][0] += rs; place_d[key_d][1] += rd
        for t, s, st, ss in D:
            if not inside(st, R - 2): continue
            o_s = orient(st); i, j = math.floor(min(p[0] for p in st)), min(p[1] for p in st)
            ps = place_s[(o_s, i, int(j))]
            o_d = orient(t); i2, j2 = math.floor(min(p[0] for p in t) - H), min(p[1] for p in t)
            pd = place_d[(o_d, i2, int(j2))]
            own_s, own_d = ps[0], pd[1]
            if own_s != sum(ss) * n or own_d != sum(s) * n: bad += 1
            if rule == 1 and (ps[0] + ps[1] != 0 or pd[0] + pd[1] != 0 or own_s + own_d != 2 * n * sum(ss)): bad += 1
            if rule == 5 and (ps[0] + ps[1] != 2 * n * sum(ss) or pd[0] + pd[1] != 2 * n * sum(s) or own_s + own_d != 0): bad += 1
    line('D4 rule %d, levels 1-3: small triangles by (rule, level, solid reading, dotted reading): %s; not as predicted %d'
         % (rule, dict(sorted(tally.items())), bad))
    check('D4', bad == 0, 'rule %d' % rule)
line()
for n in ('D0', 'D1', 'D2', 'D3', 'D4'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'duality_rules.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

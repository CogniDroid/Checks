# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 2 ("The field read as stars", Still open: what
# real terms on the corners would add) and section 1 ("Curved points"); follows row_as_star.py (the flat field's pairs
# as two stars with variables, places written pt(block, kind, row)).
# Written on 2 Jan 2027. Predictions written here before the first run; the construction is as in field_curved_points.py
# (written out again here), the classes and readings are mine. A test of its own: it imports nothing from the other
# scripts and reads none of their results.
#
# What it asks: how many stars with variables does the field around a curved point take, and where do the extra ones
# sit?
# The field: point (i, j) carries + unless (i - j) mod 3 = 1 (a star centre); up triangles carry their corners' signs,
# down triangles the flipped signs. Read as stars: a triangle is a star, each corner a ray with the corner's sign and the
# point's label as its term.
# Curved points (Volterra's construction, as in field_curved_points.py): at c, in direction k, on a patch of radius 9,
#  - 6 - m triangles: the wedge from k*60 to (k+m)*60 degrees taken out, the points of its far edge given the labels of
#    its near edge (glued); every triangle keeps its signs;
#  - 6 + m triangles: the patch cut along the ray in direction k (the points on the ray get a second label, q, on one
#    side), m wedges put in carrying the field as it lies from k*60 to (k+m)*60 (labels w), glued to the two sides.
# A label is a place with a tag: p (the plane), q (the cut side of the plane), w (the wedge put in).
# Classes (my reading of "one star with variables"): two stars are in one class when one is the other with every label
# moved by the same vector of the field's period lattice (i - j = 0 mod 3), tags kept. A class with many copies is one
# star with variables; a class with one copy is a ground star. A star is of a chart when its three labels have one tag
# and form a grid triangle; otherwise it is a seam star.
# Not asked here: how to keep a star's copies inside one sector (that needs more than the terms).
# Predictions (written before the first run).
#  S0. (method) The flat patch: 6 classes (up and down, three kinds), all chart stars.
#  S1. A 5-point (m = 1 taken out), at each kind of point and in each of the six directions: one chart (p), its stars in
#      the 6 classes; the seam stars are exactly those with a corner on the glued ray beyond the point, and each seam
#      class repeats every 3 steps along that ray.
#  S2. A 7-point (m = 1 put in): two charts (p and w), 6 classes each; the seam stars lie along the two edges of the
#      inserted wedge, each seam class repeating every 3 steps along its edge. So putting space in costs a whole chart,
#      taking it out only a seam.
#  S3. (a guess) The number of seam classes is the same in all six directions, and the same at the three kinds.
#  S4. A 4-point or an 8-point: as the 5 and the 7 (one seam line, or two charts and two lines), though their signs show
#      no trace (field_curved_points.py K4): the seam is in the labels, not in the signs.
#  S5. A 5-point and a 7-point three steps apart (the 7 at c + 3*e(k-1), so that its cut runs parallel to the 5's glued
#      ray and misses its wedge; the wedge put in copies the flat field): the charts of the 7, the seams of both, nothing
#      else.
# Outcome (first run): S0, S3 held; the checks of S1, S2, S4 passed and S5's failed, but two checks were the script's:
# (a) S1, S2, S4 let a seam class with a single copy pass, though the predictions say each repeats every 3 steps; in
# fact all 17 seam classes of a 5-point have one copy, and of the 30 of a 7-point 18 have one copy; (b) S5's "touches
# the glued line" missed two stars at the patch's edge, whose q labels fall outside the patch.
# Changed after the first run, before the second: a seam class must have more than one copy, 3 steps apart, to count
# as repeating; every label tagged q counts as the glued line. The predictions are as they were.
# Outcome (second run): S0, S3, S5 held; S1, S2, S4 FAILED (the predictions, not the script). The charts are as
# predicted (a 5- or 4-point: one chart, 6 classes; a 7- or 8-point: two, 6 each), but the seams do not repeat: a 5- or
# 4-point's 17 seam classes each have one copy, so every star on its seam is a ground star of its own; of a 7- or
# 8-point's 30, 12 repeat every 3 steps (the edge where the wedge put in meets the plane without a turn) and 18 have
# one copy (the edge glued with a turn). The same numbers in all six directions and at all three kinds (S3), and for
# 4 and 8 as for 5 and 7 though their signs show no trace. S5: 49 to 55 seam classes, 12 repeating, the rest single.
# Reason (by hand): gluing with a turn moves a label by an amount that grows with its distance from the point, so no
# two stars on that seam are copies of each other by a shift; where the gluing has no turn, the seam is periodic.
# Writes results/seam_schemas.txt.
import os, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
def rot(p, k=1):
    a, b = p
    for _ in range(k % 6): a, b = -b, a + b
    return (a, b)
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def nrm(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1]))
def b(p): return -1 if (p[0] - p[1]) % 3 == 1 else 1
R = 9
def plane(c, r=R):
    T = []
    for i in range(c[0] - 2 * r - 2, c[0] + 2 * r + 2):
        for j in range(c[1] - 2 * r - 2, c[1] + 2 * r + 2):
            z = (i, j)
            up = [z, add(z, (1, 0)), add(z, (0, 1))]; dn = [add(z, (1, 0)), add(z, (0, 1)), add(z, (1, 1))]
            for t, s in ((up, 1), (dn, -1)):
                if all(nrm(sub(p, c)) <= r for p in t):
                    T.append({'xy': t, 'lab': [('p', p) for p in t], 'sg': [s * b(p) for p in t]})
    return T
def in_c1(q): return q[0] >= 0 and q[1] >= 0
def in_sector(pts, c, k): return all(in_c1(rot(sub(p, c), -k)) for p in pts)
def remove(T, c, k, m, bound):
    T = [t for t in T if not (t['xy'] and any(in_sector(t['xy'], c, k + j) for j in range(m)))]
    mp = {}
    for s in range(1, 3 * R + 6):
        far, near = add(c, rot((s, 0), k + m)), add(c, rot((s, 0), k))
        if bound(far) and bound(near): mp[('p', far)] = ('p', near)
    for t in T: t['lab'] = [mp.get(l, l) for l in t['lab']]
    return T, set(mp.values())
def insert(T, c, k, m, bound, source=None):
    ray = {add(c, rot((s, 0), k)) for s in range(1, 3 * R + 6) if bound(add(c, rot((s, 0), k)))}
    src = source if source is not None else T
    wedge = [t for t in src if t['xy'] and any(in_sector(t['xy'], c, k + j) for j in range(m))]
    for t in T:
        if t['xy'] and in_sector(t['xy'], c, k):
            t['lab'] = [('q', l[1]) if (l[0] == 'p' and l[1] in ray) else l for l in t['lab']]
    new = []
    for t in wedge:
        lab = []
        for p in t['xy']:
            q = rot(sub(p, c), -k)
            if p == c: lab.append(('p', c))
            elif q[1] == 0 and q[0] > 0: lab.append(('p', p))
            else:
                r_ = rot(q, -m)
                if r_[1] == 0 and r_[0] > 0: lab.append(('q', add(c, rot(r_, k))))
                else: lab.append(('w', p))
        new.append({'xy': None, 'lab': lab, 'sg': list(t['sg'])})
    return T + new, ray
def degree(T, l): return sum(l in t['lab'] for t in T)
UNIT = [rot((1, 0), k) for k in range(6)]
def is_grid_triangle(ps):
    ps = sorted(ps)
    for z in [ps[0], add(ps[0], (-1, 0)), add(ps[0], (0, -1))]:
        for t in ([z, add(z, (1, 0)), add(z, (0, 1))], [add(z, (1, 0)), add(z, (0, 1)), add(z, (1, 1))]):
            if sorted(t) == ps: return True
    return False
def key(t):
    labs = t['lab']; pts = [l[1] for l in labs]
    p0 = min(pts); r = (p0[0] - p0[1]) % 3; v = (p0[0] - r, p0[1])       # v in the period lattice
    return tuple(sorted((l[0], sub(l[1], v), s) for l, s in zip(labs, t['sg'])))
def classify(T):
    cls = collections.defaultdict(list)
    for t in T: cls[key(t)].append(t)
    chart = collections.Counter(); seam = {}
    for kk, ts in cls.items():
        tags = {x[0] for x in kk}; pts = [x[1] for x in kk]
        if len(tags) == 1 and is_grid_triangle(pts): chart[next(iter(tags))] += 1
        else: seam[kk] = ts
    return cls, chart, seam
def seam_steps(ts):
    """Smallest difference (in grid steps) between the anchors of copies of one seam class."""
    anchors = sorted({min(l[1] for l in t['lab']) for t in ts})
    if len(anchors) < 2: return None
    return min(nrm(sub(a, b_)) for a, b_ in itertools.combinations(anchors, 2))
def report(name, T, touched):
    cls, chart, seam = classify(T)
    steps = collections.Counter(seam_steps(ts) for ts in seam.values())
    single = sum(1 for ts in seam.values() if len(ts) == 1)
    on_glue = all(any(l in touched or l[0] == 'q' for l in t['lab']) for ts in seam.values() for t in ts)
    line('  %s: %d stars, %d classes; chart classes %s; seam classes %d (copies 1: %d; steps between copies %s); every '
         'seam star touches the glued line: %s' % (name, len(T), len(cls), dict(sorted(chart.items())), len(seam), single,
                                                  dict(sorted(steps.items(), key=lambda x: (x[0] is None, x[0] or 0))), on_glue))
    return chart, seam, steps, on_glue

KINDS = {'star centre': (1, 0), 'kind 0': (0, 0), 'kind 2': (2, 0)}
line('S0 the flat patch (radius %d)' % R)
chart, seam, steps, _ = report('flat', plane((1, 0)), set())
check('S0', chart == {'p': 6} and not seam)
counts = collections.defaultdict(set)
for n, m in ((5, 1), (7, 1), (4, 2), (8, 2)):
    line(); line('%d-points' % n)
    for kind, c in KINDS.items():
        for k in range(6):
            bound = lambda p, c=c: nrm(sub(p, c)) <= R
            T = plane(c)
            if n < 6: T, glued = remove(T, c, k, m, bound); touched = glued
            else: T, ray = insert(T, c, k, m, bound); touched = {('p', p) for p in ray} | {('q', p) for p in ray}
            assert degree(T, ('p', c)) == n, (n, degree(T, ('p', c)))
            chart, seam, steps, on_glue = report('%s, direction %d' % (kind, k), T, touched)
            counts[(n, kind)].add(len(seam)); counts[(n, 'all')].add(len(seam))
            good_steps = set(steps) == {3}
            if n in (5, 4): check('S1' if n == 5 else 'S4', chart == {'p': 6} and on_glue and good_steps, '%d %s %d' % (n, kind, k))
            else: check('S2' if n == 7 else 'S4', set(chart) == {'p', 'w'} and all(v == 6 for v in chart.values())
                        and good_steps, '%d %s %d' % (n, kind, k))
    line('  seam classes per kind: %s' % {kd: sorted(counts[(n, kd)]) for kd in KINDS})
for n in (5, 7):
    check('S3', all(len(counts[(n, kd)]) == 1 for kd in KINDS) and len(counts[(n, 'all')]) == 1, '%d' % n)

line(); line('S5 a 5-point and a 7-point three rows apart, rays parallel')
for kind, c1 in KINDS.items():
    for k in range(6):
        c2 = add(c1, tuple(3 * x for x in rot((1, 0), k + 5)))
        mid = ((c1[0] + c2[0]) // 2, (c1[1] + c2[1]) // 2)
        bound = lambda p, mid=mid: nrm(sub(p, mid)) <= R + 2
        T = plane(mid, R + 2)
        T, glued = remove(T, c1, k, 1, bound)
        T, ray = insert(T, c2, k, 1, bound, source=plane(mid, R + 2))
        d1, d2 = degree(T, ('p', c1)), degree(T, ('p', c2))
        touched = glued | {('p', p) for p in ray} | {('q', p) for p in ray}
        chart, seam, steps, on_glue = report('%s, direction %d (counts %d, %d)' % (kind, k, d1, d2), T, touched)
        check('S5', d1 == 5 and d2 == 7 and set(chart) == {'p', 'w'} and on_glue,
              '%s %d' % (kind, k))
line()
for n in ('S0', 'S1', 'S2', 'S3', 'S4', 'S5'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'seam_schemas.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

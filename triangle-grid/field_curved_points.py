# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("The whole field, rebuilt from the rules":
# a turn by k*60 degrees multiplies the signs by (-1)^k), and the reading of polarity as space.
# Written on 31 Dec 2026. Predictions written here before the first run; the construction is mine. A test of its own:
# it shares no code or result with curvature_points.py or polarity_geometries.py.
#
# The field (as in passing_corners.py): point (i, j) = i*(1, 0) + j*(1/2, sqrt3/2) carries + unless (i - j) mod 3 = 1;
# the up triangle (i, j), (i+1, j), (i, j+1) carries the signs of its corners, the down triangle (i+1, j), (i, j+1),
# (i+1, j+1) the flipped signs. Kinds of point: (i - j) mod 3 = 1 (a star centre), 0 or 2.
# A curved point at c (Volterra's construction), in a patch of radius 9 about c, the wedge in direction k (k = 0..5):
#  - 6 - m triangles (m = 1: a 5-point, m = 2: a 4-point): the wedge from k*60 to (k+m)*60 degrees taken out; its two
#    edges glued; every triangle left keeps its signs from the field;
#  - 6 + m triangles (m = 1: a 7-point, m = 2: an 8-point): the patch cut along the ray in direction k*60; m wedges put
#    in, carrying the field as it lies from k*60 to (k+m)*60 degrees (my pick); their first edge glued to the far side
#    of the cut as in the flat field, their last edge to the near side.
# At every edge shared by two triangles: "kept" if both shared corners carry opposite signs (the attracted rule of the
# field), "turned over" if both carry equal signs, "neither" if one of each.
# Predictions.
#  K1. (control) In the flat patch every shared edge is kept (as passing_corners.py P0).
#  K2. A 5-point or a 7-point at a star centre, in each of the six directions: every glued edge is turned over and
#      every other edge kept; so going round it turns polarity over, and nothing else changes.
#  K3. A 5-point or a 7-point at a point of either other kind, in each direction: some glued edge is neither (as
#      twisted_layers.py W2: about those points a 60-degree turn neither keeps nor flips).
#  K4. A 4-point or an 8-point at a point of any kind, in each direction: every edge kept; the cut leaves no trace in
#      the signs (by hand: a turn by 120 degrees about any point keeps the three kinds and keeps up triangles up).
# Outcome (first run): all held. At a star centre the 9 glued edges are all turned over; at the other kinds 6 of the
# 9 are neither and 3 kept (one in three, with the field's three kinds; not predicted); 4- and 8-points leave none.
# Writes results/field_curved_points.txt.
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
def plane(c):
    T = []
    for i in range(c[0] - 2 * R - 2, c[0] + 2 * R + 2):
        for j in range(c[1] - 2 * R - 2, c[1] + 2 * R + 2):
            z = (i, j)
            up = [z, add(z, (1, 0)), add(z, (0, 1))]; dn = [add(z, (1, 0)), add(z, (0, 1)), add(z, (1, 1))]
            for t, s in ((up, 1), (dn, -1)):
                if all(nrm(sub(p, c)) <= R for p in t):
                    T.append({'xy': t, 'lab': [('p', p) for p in t], 'sg': [s * b(p) for p in t]})
    return T
def in_c1(q): return q[0] >= 0 and q[1] >= 0
def in_sector(pts, c, k): return all(in_c1(rot(sub(p, c), -k)) for p in pts)
def remove(T, c, k, m):
    T = [t for t in T if not any(in_sector(t['xy'], c, k + j) for j in range(m))]
    mp = {}
    for s in range(1, 3 * R):
        far, near = add(c, rot((s, 0), k + m)), add(c, rot((s, 0), k))
        if nrm(sub(far, c)) <= R and nrm(sub(near, c)) <= R: mp[('p', far)] = ('p', near)
    for t in T: t['lab'] = [mp.get(l, l) for l in t['lab']]
    return T
def insert(T, c, k, m):
    ray = {add(c, rot((s, 0), k)) for s in range(1, 3 * R) if nrm(rot((s, 0), k)) <= R}
    wedge = [t for t in T if any(in_sector(t['xy'], c, k + j) for j in range(m))]
    for t in T:
        if in_sector(t['xy'], c, k):
            t['lab'] = [('q', l[1]) if l[1] in ray else l for l in t['lab']]
    new = []
    for t in wedge:
        lab = []
        for p in t['xy']:
            q = rot(sub(p, c), -k)
            if p == c: lab.append(('p', c))
            elif q[1] == 0 and q[0] > 0: lab.append(('p', p))
            else:
                r = rot(q, -m)
                if r[1] == 0 and r[0] > 0: lab.append(('q', add(c, rot(r, k))))
                else: lab.append(('w', p))
        new.append({'xy': None, 'lab': lab, 'sg': list(t['sg'])})
    return T + new
def edges_status(T):
    E = collections.defaultdict(list)
    for i, t in enumerate(T):
        assert len(set(t['lab'])) == 3
        for u, v in itertools.combinations(range(3), 2): E[frozenset((t['lab'][u], t['lab'][v]))].append((i, u, v))
    assert all(len(x) <= 2 for x in E.values())
    st = collections.Counter()
    for e, x in E.items():
        if len(x) != 2: continue
        (i, *_), (j, *_) = x
        si = dict(zip(T[i]['lab'], T[i]['sg'])); sj = dict(zip(T[j]['lab'], T[j]['sg']))
        opp = [si[l] == -sj[l] for l in e]
        st['kept' if all(opp) else 'turned over' if not any(opp) else 'neither'] += 1
    return st
def degree(T, l): return sum(l in t['lab'] for t in T)
KINDS = {'star centre': (1, 0), 'kind 0': (0, 0), 'kind 2': (2, 0)}
st = edges_status(plane((1, 0)))
line('K1 flat patch: %s' % dict(st)); check('K1', set(st) == {'kept'})
for kind, c in KINDS.items():
    for name, op, m, n in (('5-point', remove, 1, 5), ('7-point', insert, 1, 7), ('4-point', remove, 2, 4),
                           ('8-point', insert, 2, 8)):
        rows = []
        for k in range(6):
            T = op(plane(c), c, k, m); assert degree(T, ('p', c)) == n
            s = edges_status(T); rows.append(s)
        line('%s at a %s: %s' % (name, kind, '; '.join('k=%d %s' % (k, dict(s)) for k, s in enumerate(rows))))
        if n in (5, 7):
            if kind == 'star centre': check('K2', all(s['neither'] == 0 and s['turned over'] > 0 for s in rows), name)
            else: check('K3', all(s['neither'] > 0 for s in rows), '%s %s' % (name, kind))
        else: check('K4', all(set(s) == {'kept'} for s in rows), '%s %s' % (name, kind))
line()
for n in ('K1', 'K2', 'K3', 'K4'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
with open(os.path.join(HERE, 'results', 'field_curved_points.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

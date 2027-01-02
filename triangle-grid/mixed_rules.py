# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("An early drawing": the table of overlapping
# pairs, rows 1 to 8; "The whole field, rebuilt from the rules").
# Written on 2 Jan 2027, following duality_rules.py (one rule on the whole field): here each overlapping pair chooses
# its own rule of the four, following Dries's reminder of that day (24 combinations). The exact forms are mine.
# Predictions written here before the first run. A test of its own: it shares no code or result with the other scripts.
#
# Set-up (written again). Point (x, y) = x*(1, 0) + y*(1/2, sqrt3/2); b(i, j) = + unless (i - j) mod 3 = 1; solid up
# (i, j), (i+1, j), (i, j+1) with b, down (i+1, j), (i, j+1), (i+1, j+1) with b flipped. Each solid triangle's
# dotted partner: the solid one mirrored top to bottom over the same stretch of its band. Axis: the lone corners (alone
# on their row). Rules: 1 (off the axis kept, axis kept), 3 (off flipped, axis kept), 5 (both flipped), 7 (off kept,
# axis flipped). A torus: the plane with (x, y) ~ (x + L, y) ~ (x + M, y + M), L a multiple of 3 (both are shifts
# of the field), so no pair lies at an edge of the patch; M rows of dotted points. Conditions on the dotted layer: the
# triangle rule (no dotted triangle with three equal signs) and the attracted joining (two dotted triangles sharing an
# edge carry opposite signs at both its ends).
#
# Predictions (written before the first run; the reasons by hand are mine):
#  M1. Joining alone: the choices are exactly one sign per row of dotted points (by hand: with rule 1 everywhere the
#      joining holds; a choice multiplies each dotted corner by the rule's factor, off the axis or on it, and the
#      joining holds exactly when every point gets one factor from all its triangles; a dotted triangle's two corners
#      off the axis lie on one row, joined by its flat side, so the factor is one per row, and a pair's rule is then
#      (the factor of the row of its flat side, the factor of the row of its tip)). So 2^M.
#  M2. The triangle rule alone: every pair whose solid triangle has its odd sign on the axis must take rule 1 or 5,
#      every other pair any of the four: 2^a x 4^b choices (a, b the two numbers of pairs).
#  M3. Both: exactly two choices, rule 1 everywhere and rule 5 everywhere (by hand: two neighbouring rows with
#      different factors give every pair of the band between them rule 3 or 7, and a third of those break the triangle
#      rule). So no mixture keeps the field together, and neither survivor is flat at both scales (duality_rules.py).
# Outcome (first run): all held, on tori 3 x 3, 6 x 3, 6 x 4 and 9 x 5 (18 to 90 pairs). M1: 8, 8, 16, 32 choices keep
# the joining, each one factor per row. M2: a third of the pairs (6, 12, 16, 30) allow only rules 1 and 5, the rest all
# four. M3: exactly two choices keep both, rule 1 everywhere and rule 5 everywhere.
# Writes results/mixed_rules.txt.
import os, itertools, collections, sys
from fractions import Fraction as Fr
sys.setrecursionlimit(100000)
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
def b(i, j): return -1 if (i - j) % 3 == 1 else 1
def reduce(p, L, M):
    x, y = p
    k = (y // M); x, y = x - k * M, y - k * M
    return (x % L, y)
def torus_pairs(L, M):
    P = []
    for i in range(L):
        for j in range(M):
            I, J = Fr(i), Fr(j)
            P.append((((I, J), (I + 1, J), (I, J + 1)), (b(i, j), b(i + 1, j), b(i, j + 1))))
            P.append((((I + 1, J), (I, J + 1), (I + 1, J + 1)), (-b(i + 1, j), -b(i, j + 1), -b(i + 1, j + 1))))
    return P
def lone(tri):
    ys = [p[1] for p in tri]
    return next(k for k in range(3) if ys.count(tri[k][1]) == 1)
def X(p): return p[0] + p[1] / 2
def partner(tri):
    y0, y1 = min(q[1] for q in tri), max(q[1] for q in tri)
    return tuple((X(p) - (y0 + y1 - p[1]) / 2, y0 + y1 - p[1]) for p in tri)
RULES = {1: (1, 1), 3: (-1, 1), 5: (-1, -1), 7: (1, -1)}
def signs(tri, sg, rule):
    off, ax = RULES[rule]; a = lone(tri)
    return tuple(s * (ax if k == a else off) for k, s in enumerate(sg))

def run(L, M, use_rule, use_join, count_cap=10 ** 6):
    pairs = [(tri, sg, tuple(reduce(p, L, M) for p in partner(tri))) for tri, sg in torus_pairs(L, M)]
    dom = []
    for tri, sg, d in pairs:
        opts = [r for r in (1, 3, 5, 7) if not use_rule or len(set(signs(tri, sg, r))) > 1]
        dom.append(opts)
    edges = collections.defaultdict(list)                       # dotted edge -> [(pair index, corner indices)]
    for n, (tri, sg, d) in enumerate(pairs):
        for k, l in itertools.combinations(range(3), 2):
            edges[frozenset((d[k], d[l]))].append((n, d[k], d[l]))
    nbr = collections.defaultdict(list)
    if use_join:
        for e, lst in edges.items():
            if len(lst) == 2:
                (n1, _, _), (n2, _, _) = lst
                p, q = tuple(e)
                nbr[n1].append((n2, p, q)); nbr[n2].append((n1, p, q))
    def sign_at(n, r, p):
        tri, sg, d = pairs[n]
        return signs(tri, sg, r)[d.index(p)]
    # order: breadth first over neighbours
    order, seen = [], set()
    for s0 in range(len(pairs)):
        if s0 in seen: continue
        queue = [s0]; seen.add(s0)
        while queue:
            v = queue.pop(0); order.append(v)
            for w, _, _ in nbr[v]:
                if w not in seen: seen.add(w); queue.append(w)
    pos = {v: k for k, v in enumerate(order)}
    asg = {}; sols = []
    count = [0]
    def dfs(k):
        if count[0] >= count_cap: return
        if k == len(order):
            count[0] += 1
            if len(sols) < 4096: sols.append(dict(asg))
            return
        v = order[k]
        for r in dom[v]:
            good = True
            for w, p, q in nbr[v]:
                if w in asg and not (sign_at(v, r, p) == -sign_at(w, asg[w], p) and
                                     sign_at(v, r, q) == -sign_at(w, asg[w], q)):
                    good = False; break
            if good:
                asg[v] = r; dfs(k + 1); del asg[v]
    dfs(0)
    rows = sorted({d[k][1] for tri, sg, d in pairs for k in range(3)})
    assert all(len(v) == 2 for v in edges.values())
    a = sum(1 for tri, sg, d in pairs if next(k for k in range(3) if sg.count(sg[k]) == 1) == lone(tri))
    return pairs, count[0], sols, rows, a, len(pairs) - a, nbr

for L, M in ((3, 3), (6, 3), (6, 4), (9, 5)):
    R = '%d x %d' % (L, M)
    # M1: joining alone
    pairs, cnt, sols, rows, a, bb, nbr = run(L, M, False, True)
    # rows that are actually joined inside the patch: rows holding a flat side of some dotted triangle
    flat_rows = set()
    for tri, sg, d in pairs:
        ys = [p[1] for p in d]; flat_rows.add(next(y for y in ys if ys.count(y) == 2))
    tip_rows = {d[lone(tri)][1] for tri, sg, d in pairs}
    all_rows = sorted(flat_rows | tip_rows)
    # each solution: a factor per row?
    per_row_ok = True; factor_sets = set()
    for s in sols:
        fac = {}
        for n, r in s.items():
            tri, sg, d = pairs[n]
            off, ax = RULES[r]
            ys = [p[1] for p in d]; fr = next(y for y in ys if ys.count(y) == 2); tr = d[lone(tri)][1]
            for y, v in ((fr, off), (tr, ax)):
                if fac.setdefault(y, v) != v: per_row_ok = False
        factor_sets.add(tuple(sorted(fac.items())))
    line('M1 torus %s: pairs %d, rows of dotted points %d; choices keeping the joining %d (2^rows = %d); each a '
         'factor per row %s; distinct row factors %d' % (R, len(pairs), len(all_rows), cnt, 2 ** len(all_rows),
                                                         per_row_ok, len(factor_sets)))
    check('M1', len(all_rows) == M and cnt == 2 ** M and per_row_ok and len(factor_sets) == cnt, 'torus %s' % R)
    # M2: triangle rule alone (count by the domains, product)
    pairs2, cnt2, sols2, rows2, a2, b2, _ = run(L, M, True, False, count_cap=1)
    dom_sizes = collections.Counter()
    for tri, sg, d in pairs2:
        n_ok = sum(1 for r in (1, 3, 5, 7) if len(set(signs(tri, sg, r))) > 1)
        on_axis = next(k for k in range(3) if sg.count(sg[k]) == 1) == lone(tri)
        dom_sizes[(on_axis, n_ok)] += 1
    line('M2 torus %s: pairs by (odd sign on the axis, rules keeping the triangle rule): %s; choices 2^%d x 4^%d'
         % (R, dict(sorted(dom_sizes.items())), a2, b2))
    check('M2', set(dom_sizes) <= {(True, 2), (False, 4)} and dom_sizes[(True, 2)] == a2 and dom_sizes[(False, 4)] == b2,
          'torus %s' % R)
    # M3: both
    pairs3, cnt3, sols3, _, _, _, _ = run(L, M, True, True)
    kinds = sorted({tuple(sorted(set(s.values()))) for s in sols3})
    line('M3 torus %s: choices keeping both %d; rules used in them %s' % (R, cnt3, kinds))
    check('M3', cnt3 == 2 and kinds == [(1,), (5,)], 'torus %s' % R)
line()
for n in ('M1', 'M2', 'M3'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'mixed_rules.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 2 ("The field read as stars": point to point it
# is correct; Still open: what real terms on the corners would add, and whether a field of point-to-point contacts can
# be laid out over the plane); follows ground_copies.py (a star with variables stands for its ground copies).
# Written on 2 Jan 2027. Predictions written here before the first run; the encodings and readings are mine. A test of
# its own: it imports nothing from ground_copies.py and reads none of its results.
#
# The field (as in passing_corners.py): point (i, j) carries + unless (i - j) mod 3 = 1 (a star centre); the up triangle
# (i, j), (i+1, j), (i, j+1) carries its corners' signs, the down triangle (i+1, j), (i+1, j+1), (i, j+1) the flipped
# signs. Read as stars (section 2): each corner is a ray, its sign the ray's sign, its place the ray's term.
# The point-to-point pair at a star centre p: the up triangle whose apex is p (- at p, + + below) and the down triangle
# whose tip is p (+ at p, - - above); they meet at p only, + against -.
# Encodings of the pairs (my constructions):
#  (G) ground: one star per triangle, each ray's term the place itself (equality only);
#  (S1) one pair of stars with one variable X for the place along a row, stepping by one (the template pair at (1, 0),
#       its copies at (1 + x, 0) for every x);
#  (S3) the place written as pt(M, r, J) for the point (3M + r + J, J), so r = (i - j) mod 3 is the point's kind: two
#       stars with two variables (the block M, the row J) whose copies are meant to be the pairs at every star centre.
# Predictions (written before the first run).
#  W0. (method) At every star centre of the patch the two triangles of the pair are as section 2 says (- at the tip and
#      + + below; + at the tip and - - above).
#  W1. S1 puts a pair at every point of the row; two in three of its copies disagree with the field there (by hand: the
#      field repeats only every three steps along a row).
#  W2. S3's copies are exactly the field's pairs at every star centre of the patch, no more and no fewer; the kind r
#      appears in its terms as a constant (by hand: a variable can stand for a shift of space only by the field's period,
#      and the term must then name the kind, which space gives by place).
#  W3. On one row the pairs do not meet each other: each pair is a tree of one link and gives one star, + + below and
#      - - above; S3's two stars fused along their link give one star with variables whose copies are exactly these.
#  W4. (a guess) Laid out over the plane, the pairs at all star centres meet each other: the up triangle of one pair and
#      the down triangle of the pair two rows below share two places with opposite signs, so the contact graph has
#      double links, cycles; read as a proof structure it fails the correctness test, as the packed field does.
# Outcome (first run): all held. W0: 90 star centres in the patch, every pair as section 2 says. W1: 19 copies along
# row 0, 6 agree with the field (the star centres), 13 disagree. W2: S3's copies are exactly the 90 field pairs, with the
# kinds 0, 1, 2 written into the terms. W3: row 0 has 6 pairs, 6 links, 6 trees, 6 results, each + + below and - - above,
# and the fused star with variables gives the same 6. W4: 180 stars, 246 links, 12 components, 78 independent cycles, 78
# pairs of stars linked twice, no ray with more than one partner. Not predicted: each component is a chain, each pair
# linked twice to the pair at (+1, -2) (one block on, two rows down), so the layout falls into parallel chains along one
# of the three sqrt(3) directions, not a network over the plane.
# Writes results/row_as_star.txt.
import os, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def nrm(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1]))
def b(p): return -1 if (p[0] - p[1]) % 3 == 1 else 1
def up(z): return (z, add(z, (1, 0)), add(z, (0, 1)))
def down(z): return (add(z, (1, 0)), add(z, (1, 1)), add(z, (0, 1)))
def tri_star(corners, s):
    return frozenset((s * b(c), c) for c in corners)
def pair_at(p):
    """The two stars of the point-to-point pair at p: the up triangle with apex p, the down triangle with tip p."""
    U = tri_star(up(add(p, (0, -1))), 1)
    D = tri_star(down(add(p, (-1, 0))), -1)
    return U, D
def centre(p): return (p[0] - p[1]) % 3 == 1
L = 9
PATCH = [(i, j) for i in range(-L - 3, L + 4) for j in range(-L - 3, L + 4) if nrm((i, j)) <= L]
CENTRES = [p for p in PATCH if centre(p)]

# ---------- W0 ----------
bad = 0
for p in CENTRES:
    U, D = pair_at(p)
    if (-1, p) not in U or (1, p) not in D: bad += 1; continue
    if sorted(s for s, c in U if c != p) != [1, 1] or sorted(s for s, c in D if c != p) != [-1, -1]: bad += 1
    if len({c for s, c in U} & {c for s, c in D}) != 1: bad += 1
line('W0 %d star centres in the patch (radius %d); pairs not as section 2 says: %d' % (len(CENTRES), L, bad))
check('W0', bad == 0)
FIELD_PAIRS = {frozenset(pair_at(p)) for p in CENTRES}

# ---------- W1: one variable, stepping by one along row 0 ----------
T0 = (1, 0); TU, TD = pair_at(T0)
def shifted(star, d): return frozenset((s, add(c, d)) for s, c in star)
rowpts = [(i, 0) for i in range(-L, L + 1)]
agree = disagree = 0
for (i, j) in rowpts:
    d = (i - T0[0], 0)
    copy = frozenset((shifted(TU, d), shifted(TD, d)))
    real = frozenset(pair_at((i, j)))
    if copy == real: agree += 1
    else: disagree += 1
line('W1 one pair of stars stepping by one along row 0: %d copies, %d agree with the field there, %d disagree'
     % (len(rowpts), agree, disagree))
check('W1', agree == sum(1 for p in rowpts if centre(p)) and disagree == len(rowpts) - agree and disagree > agree)

# ---------- W2: two stars with variables, places as pt(M, r, J) ----------
# a term: ('pt', M, r, J) with M, J numbers here standing for the numerals the variables take; a star schema is a function
# of (M, J) giving the rays; its terms use M, M+1, M-1, J, J-1, J+1 and the constants r = 0, 1, 2.
def place(M, r, J): return (3 * M + r + J, J)
def schema_U(M, J):   # pair at the centre (3M + 1 + J, J): - at pt(M,1,J); + at pt(M,2,J-1), pt(M+1,0,J-1)
    return frozenset({(-1, ('pt', M, 1, J)), (1, ('pt', M, 2, J - 1)), (1, ('pt', M + 1, 0, J - 1))})
def schema_D(M, J):   # + at pt(M,1,J); - at pt(M-1,2,J+1), pt(M,0,J+1)
    return frozenset({(1, ('pt', M, 1, J)), (-1, ('pt', M - 1, 2, J + 1)), (-1, ('pt', M, 0, J + 1))})
def to_places(star): return frozenset((s, place(t[1], t[2], t[3])) for s, t in star)
copies = set()
for J in range(-L - 2, L + 3):
    for M in range(-L - 4, L + 5):
        p = place(M, 1, J)
        if nrm(p) <= L:
            copies.add(frozenset((to_places(schema_U(M, J)), to_places(schema_D(M, J)))))
kinds_in_terms = {t[2] for M, J in ((0, 0), (3, -2)) for s, t in schema_U(M, J) | schema_D(M, J)}
line('W2 two stars with two variables, places as pt(block, kind, row): %d copies on the patch, %d field pairs; '
     'the same set: %s; kinds written into the terms: %s' % (len(copies), len(FIELD_PAIRS), copies == FIELD_PAIRS,
                                                            sorted(kinds_in_terms)))
check('W2', copies == FIELD_PAIRS and kinds_in_terms == {0, 1, 2})

# ---------- W3: one row executed ----------
def contact_graph(stars):
    """Links: two rays of different stars at the same place with opposite signs."""
    at = collections.defaultdict(list)
    for k, st in enumerate(stars):
        for s, c in st: at[c].append((k, s))
    links = []
    for c, lst in at.items():
        for (k1, s1), (k2, s2) in itertools.combinations(lst, 2):
            if k1 != k2 and s1 == -s2: links.append((min(k1, k2), max(k1, k2), c))
    return links
def components(n, links):
    par = list(range(n))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for a, c, _ in links: par[f(a)] = f(c)
    comp = collections.defaultdict(list)
    for k in range(n): comp[f(k)].append(k)
    return list(comp.values())
row = [p for p in CENTRES if p[1] == 0]
stars = [s for p in row for s in pair_at(p)]
links = contact_graph(stars); comps = components(len(stars), links)
results = []
for cp in comps:
    lk = [l for l in links if l[0] in cp]
    if len(lk) == len(cp) - 1:     # a tree: fuse along the links
        rays = collections.Counter(r for k in cp for r in stars[k])
        for a, c, pl in lk:
            rays[(1, pl)] -= 1; rays[(-1, pl)] -= 1
        results.append(frozenset(r for r, m in rays.items() if m > 0))
trees = sum(1 for cp in comps if len([l for l in links if l[0] in cp]) == len(cp) - 1)
shape_ok = all(sorted(s for s, c in r) == [-1, -1, 1, 1] and all(c[1] == -1 for s, c in r if s == 1)
               and all(c[1] == 1 for s, c in r if s == -1) for r in results)
# fused schema: U(M, 0) and D(M', 0) meet at pt(M,1,0) = pt(M',1,0), so M' = M; the fused star with variable M
def fused(M, J): return (schema_U(M, J) | schema_D(M, J)) - {(-1, ('pt', M, 1, J)), (1, ('pt', M, 1, J))}
fused_copies = {to_places(fused(M, 0)) for M in range(-L - 4, L + 5) if nrm(place(M, 1, 0)) <= L}
line('W3 row 0: %d pairs, %d stars, %d links, %d components, %d trees; results %d, each + + below and - - above: %s; '
     'the fused star with variables gives the same %d: %s' % (len(row), len(stars), len(links), len(comps), trees,
     len(results), shape_ok, len(fused_copies), fused_copies == set(results)))
check('W3', len(links) == len(row) and trees == len(row) and shape_ok and fused_copies == set(results))

# ---------- W4: all star centres of the patch ----------
stars = [s for p in CENTRES for s in pair_at(p)]
links = contact_graph(stars); comps = components(len(stars), links)
pairs_linked = collections.Counter((a, c) for a, c, _ in links)
double = sum(1 for v in pairs_linked.values() if v >= 2)
partners = collections.Counter()
for a, c, pl in links: partners[(a, pl)] += 1; partners[(c, pl)] += 1
multi = sum(1 for v in partners.values() if v >= 2)
cyc = len(links) - len(stars) + len(comps)
sizes = collections.Counter(len(cp) for cp in comps)
line('W4 all %d star centres: %d stars, %d links, %d components (sizes %s), independent cycles %d, pairs of stars '
     'linked twice or more %d, rays with more than one partner %d'
     % (len(CENTRES), len(stars), len(links), len(comps), dict(sorted(sizes.items())), cyc, double, multi))
check('W4', double > 0 and cyc > 0)
line()
for n in ('W0', 'W1', 'W2', 'W3', 'W4'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'row_as_star.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

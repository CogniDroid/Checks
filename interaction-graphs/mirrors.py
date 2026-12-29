# Refers to: Self-Duality and Half-Duality, section 6 ("Meeting through a mirror": "Imperfect mirrors form a ladder",
# "Why phases hide", "A reflection is a virtual star", "A mirror that reflects and lets through", "Where a mark can
# land", "A thing and its flipped image", "No first hand"). The perfect mirror and its uniqueness, the phase mirror's
# one-way phase and crossing as flipping are checked in records.py (I8, I10, I7).
# Written on 29 Dec 2026; the section's own checks had no script. Predictions are written here before the first run.
# The document states these in words; the exact forms (which graphs, which entries, the grid) are mine, and so is the
# sharper half of M1 (the middles that keep every closed loop are exactly those with no loops of their own and
# passages whose product is 1).
# Library: igraphs.py (execution, closed record as det(1 - F G), flip). numpy, seed 2026.
#
# Set-up. A side F is a random graph on {u, x} and a far side G one on {y, v}, every edge present (random_graph with
# density 1, so no case is special by a missing edge). A middle M on {x, y} has four weights: x->x a, x->y k1,
# y->x k2, y->y d. The scene F, M, G meets in two steps, (F::M)::G; no point is in all three. Its closed record is
# det(F, M) det(F::M, G) and its open record the graph left on {u, v}. The perfect mirror is a = d = 0, k1 = k2 = 1.
#
# Predictions:
#  M1. Middles with each weight from the grid {0, 1, -1, i, -i, 2, 1/2, e^(i pi/3), e^(-i pi/3)} (6,561), on 25
#      random pairs of sides: those that leave the closed record as through a perfect mirror are exactly the 8 with
#      a = d = 0 and k1 k2 = 1; those of them that equal their own flip are exactly the 6 phase mirrors,
#      k1 = e^(i theta), k2 = e^(-i theta) (theta = 0, pi, +-pi/2, +-pi/3); the other two (2 and 1/2) are not
#      self-dual.
#  M2. Swapping the two sides of a phase mirror reverses its phase (x->y becomes e^(-i theta)); the swapped mirror
#      equals the original exactly for theta = 0 and pi: 2 of the 6.
#  M3. A dim mirror (0.6 both ways, nothing of its own) and two mirrors with a loop of their own (1 both ways, with
#      x->x 0.5, or with y->y 0.5 i) change both records: on each of the 25 pairs of sides, the closed record and the
#      open record both differ from those through a perfect mirror (25 of 25 for each).
#  M4. A reflection is a virtual star: a reflector on one point, x->x r, and a perfect mirror x<->y with a star
#      y->y r behind it give the same open and closed record to 25 random sides F on {u, x} (r random, |r| < 0.8);
#      in both, nothing of the reflector or of the star is left after the meeting (only u remains).
#  M5. A mirror that reflects and lets through, M = (x->x r, x->y k1, y->x k2, y->y s), with a star y->y beta behind
#      it (random weights, |beta s| < 1; 25 cases): seen from x, the two are one loop, x->x =
#      r + k1 k2 beta/(1 - beta s), and nothing else; a side F meets it with the same open and closed record as a
#      plain reflector of that weight; the scene's total closed record is that times 1 - beta s, the loop between the
#      mirror and what lies behind, which F does not enter; with an outlet v behind (y->v, v->y), the open record has
#      u->v not 0, which a reflector, having no far point, cannot give.
#  M6. A thing and its flipped image, through a perfect mirror (25 random A on {u, x}, alpha = x->x; the image is
#      A's flip with u, x renamed u', y): the loop kept at u' is the conjugate of the loop kept at u; the closed
#      record is 1 - |alpha|^2; with a plain copy of A in place of the flip, 1 - alpha^2; the result is self-dual up
#      to swapping u and u' (its bonds u->u' and u'->u are real); A itself is not self-dual (25 of 25).
#  M7. No first hand: the closed and the open record of F::G and G::F are the same (25 random pairs meeting on two
#      points): the record does not say which side came first. A lossless thing meeting its flipped image
#      (alpha = e^(i phi), phi = 0.3, 1, 2, pi/2, pi; u->x = x->u = 0.5): the closed record is 0 (measurement
#      infinite), and the paths of the loop kept at u do not shrink: every one of the first 200 terms that is not 0
#      has modulus 0.25.
import os, sys, itertools, cmath
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from igraphs import graph, execute, det_record, flip, same, entry, rename, random_graph, mat
out = []; ok = {k: True for k in range(1, 8)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL M%d: %s' % (k, m))
    ok[k] = False
rng = np.random.default_rng(2026)
close = lambda a, b, tol=1e-9: abs(a - b) <= tol * (1 + abs(a))
def middle(a, k1, k2, d): return graph(['x', 'y'], {('x', 'x'): a, ('x', 'y'): k1, ('y', 'x'): k2, ('y', 'y'): d})
PERFECT = middle(0, 1, 1, 0)
def scene(F, M, G):
    FM = execute(F, M); return det_record(F, M) * det_record(FM, G), execute(FM, G)
def rnd(scale=0.5): return complex(scale * (rng.normal() + 1j * rng.normal()) / np.sqrt(2))
sides = [(random_graph(rng, ['u', 'x'], density=1.0), random_graph(rng, ['y', 'v'], density=1.0)) for _ in range(25)]
ref = [scene(F, PERFECT, G) for F, G in sides]

# M1
w = cmath.exp(1j * cmath.pi / 3)
GRID = [0, 1, -1, 1j, -1j, 2, 0.5, w, w.conjugate()]
keep, keep_sd = set(), set()
for idx in itertools.product(range(len(GRID)), repeat=4):
    a, k1, k2, d = (GRID[i] for i in idx); M = middle(a, k1, k2, d)
    if all(close(scene(F, M, G)[0], r[0]) for (F, G), r in zip(sides, ref)):
        keep.add(idx)
        if same(M, flip(M)): keep_sd.add(idx)
pred_keep = {(0, i, j, 0) for i in range(len(GRID)) for j in range(len(GRID)) if close(GRID[i] * GRID[j], 1)}
pred_sd = {t for t in pred_keep if close(abs(GRID[t[1]]), 1) and close(GRID[t[2]], np.conj(GRID[t[1]]))}
line('M1. middles on the grid: %d; keep every closed record: %d (predicted %d, same set: %s); of these self-dual: %d (predicted %d, same set: %s): %s'
     % (len(GRID) ** 4, len(keep), len(pred_keep), keep == pred_keep, len(keep_sd), len(pred_sd), keep_sd == pred_sd,
        ', '.join('k1 = %s' % np.round(GRID[t[1]], 3) for t in sorted(keep_sd))))
if not (keep == pred_keep and len(keep) == 8 and keep_sd == pred_sd and len(keep_sd) == 6): fail(1, 'sets')

# M2
SW = {'x': 'y', 'y': 'x'}; eq = 0; rev = True
for t in sorted(pred_sd):
    M = middle(0, GRID[t[1]], GRID[t[2]], 0); Ms = rename(M, SW)
    rev = rev and close(entry(Ms, 'x', 'y'), np.conj(GRID[t[1]]))
    eq += same(Ms, M)
line('M2. swapping the sides reverses the phase: %s; the swapped mirror equals the original in %d of %d' % (rev, eq, len(pred_sd)))
if not (rev and eq == 2): fail(2, 'swap')

# M3
for name, M in [('dim, 0.6 both ways', middle(0, 0.6, 0.6, 0)), ('own loop x->x 0.5', middle(0.5, 1, 1, 0)),
                ('own loop y->y 0.5i', middle(0, 1, 1, 0.5j))]:
    both = 0
    for (F, G), r in zip(sides, ref):
        c, o = scene(F, M, G); both += (not close(c, r[0])) and (not same(o, r[1]))
    line('M3. %s: closed and open record both differ in %d of 25' % (name, both))
    if both != 25: fail(3, name)

# M4
good = 0
for t in range(25):
    F = random_graph(rng, ['u', 'x'], density=1.0); r = 0.8 * rng.random() * cmath.exp(1j * rng.uniform(0, 2 * np.pi))
    R = graph(['x'], {('x', 'x'): r}); S = graph(['y'], {('y', 'y'): r})
    c1, o1 = det_record(F, R), execute(F, R)
    FP = execute(F, PERFECT); c2, o2 = det_record(F, PERFECT) * det_record(FP, S), execute(FP, S)
    good += close(c1, c2) and same(o1, o2) and o1[0] == frozenset({'u'}) and o2[0] == frozenset({'u'})
line('M4. reflector and perfect mirror with a star behind: same records, only u left, in %d of 25' % good)
if good != 25: fail(4, 'virtual star')

# M5
g1 = g2 = g3 = g4 = 0
for t in range(25):
    while True:
        r, k1, k2, s, beta = (rnd(0.7) for _ in range(5))
        if abs(beta * s) < 0.9: break
    M = middle(r, k1, k2, s); B = graph(['y'], {('y', 'y'): beta})
    MB = execute(M, B); rho = r + k1 * k2 * beta / (1 - beta * s); R = graph(['x'], {('x', 'x'): rho})
    g1 += MB[0] == frozenset({'x'}) and close(entry(MB, 'x', 'x'), rho) and len(MB[1]) == 1
    F = random_graph(rng, ['u', 'x'], density=1.0)
    g2 += close(det_record(F, MB), det_record(F, R)) and same(execute(F, MB), execute(F, R))
    FM = execute(F, M); total = det_record(F, M) * det_record(FM, B)
    g3 += close(total, (1 - beta * s) * det_record(F, R))
    B2 = graph(['y', 'v'], {('y', 'y'): beta, ('y', 'v'): rnd(), ('v', 'y'): rnd()})
    g4 += abs(entry(execute(FM, B2), 'u', 'v')) > 1e-12 and 'v' not in execute(F, R)[0]
line('M5. one loop of weight r + k1 k2 beta/(1 - beta s): %d of 25; same records as a plain reflector: %d; total = (1 - beta s) x reflector record: %d; outlet gives u->v: %d'
     % (g1, g2, g3, g4))
if not (g1 == g2 == g3 == g4 == 25): fail(5, 'reflect and let through')

# M6
REN = {'u': "u'", 'x': 'y'}; SWU = {'u': "u'", "u'": 'u'}
h1 = h2 = h3 = h4 = h5 = 0
for t in range(25):
    A = random_graph(rng, ['u', 'x'], density=1.0); al = entry(A, 'x', 'x')
    Af = rename(flip(A), REN); Ac = rename(A, REN); AP = execute(A, PERFECT)
    Rf = execute(AP, Af); cf = det_record(A, PERFECT) * det_record(AP, Af)
    cc = det_record(A, PERFECT) * det_record(AP, Ac)
    h1 += close(entry(Rf, "u'", "u'"), np.conj(entry(Rf, 'u', 'u')))
    h2 += close(cf, 1 - abs(al) ** 2); h3 += close(cc, 1 - al ** 2)
    h4 += same(rename(flip(Rf), SWU), Rf) and abs(entry(Rf, 'u', "u'").imag) < 1e-12 and abs(entry(Rf, "u'", 'u').imag) < 1e-12
    h5 += not same(A, flip(A))
line("M6. u' keeps the conjugate of u: %d of 25; closed record 1 - |alpha|^2: %d; with a plain copy 1 - alpha^2: %d; result self-dual up to the swap, bonds real: %d; A not self-dual: %d"
     % (h1, h2, h3, h4, h5))
if not (h1 == h2 == h3 == h4 == h5 == 25): fail(6, 'flipped image')

# M7
s1 = 0
for t in range(25):
    F = random_graph(rng, ['u', 'x1', 'x2'], density=1.0); G = random_graph(rng, ['x1', 'x2', 'v'], density=1.0)
    s1 += close(det_record(F, G), det_record(G, F)) and same(execute(F, G), execute(G, F))
def path_terms(F, G, s, t, N):
    VF, VG = F[0], G[0]; C = sorted(VF & VG, key=str)
    SF = sorted(VF - VG, key=str); SG = sorted(VG - VF, key=str); S = SF + SG; nC = len(C)
    T = np.zeros((2 * nC, 2 * nC), dtype=complex); T[:nC, nC:] = mat(G, C, C); T[nC:, :nC] = mat(F, C, C)
    Entry = np.zeros((len(S), 2 * nC), dtype=complex); Entry[:len(SF), :nC] = mat(F, SF, C); Entry[len(SF):, nC:] = mat(G, SG, C)
    Exit = np.zeros((2 * nC, len(S)), dtype=complex); Exit[:nC, len(SF):] = mat(G, C, SG); Exit[nC:, :len(SF)] = mat(F, C, SF)
    v = Entry[S.index(s)].copy(); j = S.index(t); terms = []
    for n in range(N): terms.append(v @ Exit[:, j]); v = v @ T
    return terms
s2 = []
for phi in (0.3, 1.0, 2.0, np.pi / 2, np.pi):
    A = graph(['u', 'x'], {('u', 'x'): 0.5, ('x', 'u'): 0.5, ('x', 'x'): cmath.exp(1j * phi)})
    AP = execute(A, PERFECT); Af = rename(flip(A), REN)
    d = det_record(A, PERFECT) * det_record(AP, Af)
    mods = [abs(x) for x in path_terms(AP, Af, 'u', 'u', 200) if abs(x) > 1e-12]
    s2.append((round(phi, 3), abs(d) < 1e-12, len(mods), all(abs(m - 0.25) < 1e-9 for m in mods)))
line('M7. F::G and G::F, same closed and open record: %d of 25; lossless meeting its flipped image (phi, closed record 0, nonzero terms of 200, all of modulus 0.25): %s'
     % (s1, s2))
if not (s1 == 25 and all(x[1] and x[2] > 0 and x[3] for x in s2)): fail(7, 'no first hand')

line()
for k in ok: line('M%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'mirrors.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

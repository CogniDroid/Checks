# Refers to: Finite and Infinite: Rules, Games and the Self, sections 2 ("Records of a meeting, in interaction
# graphs"), 4 ("Crossing to the other side", "A string back"), 6 ("Copycat is the perfect mirror", "On these graphs
# the match holds one way only") and 14 ("A difference no round trip shows"); the same model as Self-Duality and
# Half-Duality, section 6 ("Meeting through a mirror"; "Crossing flips, as one event", checked there on 25 random
# pairs; "A meeting point is a perfect mirror ... the only middle with this property").
# Rebuilt on 29 Dec 2026: the original script was lost. Predictions are the documents' statements, written here
# before the run. The documents state most of these in words; the exact forms (which graphs, which entries) are mine.
# Library: igraphs.py (execution, measurement as det(1 - F G), flip). Random graphs: numpy, seed 2026.
#
# Predictions:
#  I1. Three parts that meet in pairs, no point shared by all three (30 random cases): every grouping gives the same
#      open record (execution is associative) and the same total closed record (the trefoil property).
#  I2. With one point shared by all three (30 random cases): the totals of the two groupings differ in some cases
#      (the document: 17 of 30; a new draw gives its own count).
#  I3. In the cases of I1, which meeting records which loop depends on the grouping: the first meeting's record
#      differs between the groupings in every case, while the totals agree.
#  I4. Two parts that meet directly at one point x, F = {u->x f1, x->u f2, x->x alpha}, G = {x->v g1, v->x g2,
#      x->x beta}: the closed record is one loop, det = 1 - alpha beta; after parting u keeps a loop
#      f1 beta f2/(1 - alpha beta), carrying the other side's content beta and the joint record as a factor; v keeps
#      g2 alpha g1/(1 - alpha beta); and the remainders stay bonded: u->v = f1 g1/(1 - alpha beta), v->u likewise.
#  I5. Two parts that meet at a middle part. (a) The middle passes both ways (x->y, y->x): a loop through it holds
#      both sides' content, the remainders are bonded (u->v and v->u not 0), and each keeps the other's content
#      (u's loop depends on G's weights, v's on F's). (b) The middle keeps, with a memory point m of its own
#      (x->m, m->x, y->m, m->y, m->m): no path or loop holds both sides (no u->v, v->u, no closed record joining
#      them), each side keeps only the middle's mark (u's and v's entries do not depend on the other side), and m's
#      loop is a sum of two separate parts (no term holds both sides' content). (c) One way only (x->y): a path
#      through both sides exists (u->v), none back (v->u = 0), and the far side keeps no mark of F (v's loop does not
#      depend on F's weights); both ways, it does.
#  I6. A string back: through a middle of weight k one way, the passage u->v carries k (with no loops, exactly k
#      times its value through a perfect mirror); with nothing the other way, there is no way back.
#  I7. Crossing as one event (25 random pairs): the flip of a meeting's open record is the open record of the flipped
#      parts, and the flipped parts' closed record is the conjugate of the original.
#  I8. Copycat is the perfect mirror: the wire x<->y with weight 1 both ways and nothing of its own moves any graph
#      (25 random ones) from x to y and closes nothing; among middles on two points with weights in a grid, it is the
#      only one that does this for the probe {u->x 1, x->u 1}.
#  I9. A single loop of weight w meeting itself: it goes round forever (a nonzero path of every length) whenever
#      w != 0; the sum over its paths settles exactly when |w| < 1; its closed record is infinite exactly at w = 1.
#      With weights 0 or 1 only the three coincide.
# First run (29 Dec 2026): I9 reported w = -1 and w = i as failures and stopped at w = 1.5. The fault was my
# numerical test of settling, which compared two partial sums only (equal for -1 and i, whose partial sums repeat)
# and overflowed at 1.5. It now compares four consecutive partial sums, with a guard; the predictions are unchanged.
#  I10. A phase mirror (e^(i theta) one way, e^(-i theta) back), 25 random sides: every closed record and every round
#      trip (u->u, v->v) is as across a perfect mirror; one-way passages carry the phase (u->v times e^(i theta),
#      v->u times e^(-i theta)). Two mirrors with phases theta1, theta2: out through one and back through the other,
#      the round trip brings home e^(i(theta1 - theta2)).
#  I11. The smallest quantum case (section 2, "Reading"): a pair sharing a record only between themselves (a Bell
#      state) is entangled; with a third system holding it too (a GHZ state), the pair alone is only correlated:
#      its partial transpose has no negative eigenvalue, and the correlation <Z Z> is 1.
import os, sys, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from igraphs import graph, execute, det_record, flip, same, entry, rename, random_graph
out = []; ok = {k: True for k in range(1, 12)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL I%d: %s' % (k, m))
rng = np.random.default_rng(2026)
close = lambda a, b, tol=1e-9: abs(a - b) <= tol * (1 + abs(a))

# I1, I3: no point in all three
VF = ['f1', 'f2', 'a1', 'a2', 'c1']; VG = ['a1', 'a2', 'g1', 'b1', 'b2']; VH = ['b1', 'b2', 'c1', 'h1']
assoc = tot = differ_first = 0
for t in range(30):
    F, G, H = random_graph(rng, VF), random_graph(rng, VG), random_graph(rng, VH)
    FG, GH, FH = execute(F, G), execute(G, H), execute(F, H)
    L, R = execute(FG, H), execute(F, GH)
    assoc += same(L, R) and same(L, execute(FH, G))
    t1 = det_record(F, G) * det_record(FG, H); t2 = det_record(G, H) * det_record(F, GH); t3 = det_record(F, H) * det_record(FH, G)
    tot += close(t1, t2) and close(t1, t3)
    differ_first += not close(det_record(F, G), det_record(G, H))
line('I1. no point in all three, 30 cases: same open record in every grouping %d, same total closed record %d' % (assoc, tot))
if assoc != 30 or tot != 30: fail(1, 'trefoil')
line('I3. first meetings with different records in the two groupings: %d of 30' % differ_first)
if differ_first != 30: fail(3, 'split')
# I2: one point in all three
diff = 0
for t in range(30):
    F, G, H = random_graph(rng, VF + ['w']), random_graph(rng, VG + ['w']), random_graph(rng, VH + ['w'])
    t1 = det_record(F, G) * det_record(execute(F, G), H); t2 = det_record(G, H) * det_record(F, execute(G, H))
    diff += not close(t1, t2, 1e-7)
line('I2. one point in all three, 30 cases: totals differ in %d' % diff)
if diff == 0: fail(2, 'no difference')

# I4: two parts that meet directly
def rnd(): return complex(*(0.6 * rng.random(2) - 0.3))
f1, f2, al, g1, g2, be = (rnd() for _ in range(6))
F = graph(['u', 'x'], {('u', 'x'): f1, ('x', 'u'): f2, ('x', 'x'): al}); G = graph(['x', 'v'], {('x', 'v'): g1, ('v', 'x'): g2, ('x', 'x'): be})
E = execute(F, G); d = 1 - al * be
c4 = [close(det_record(F, G), d), close(entry(E, 'u', 'u'), f1 * be * f2 / d), close(entry(E, 'v', 'v'), g2 * al * g1 / d),
      close(entry(E, 'u', 'v'), f1 * g1 / d), close(entry(E, 'v', 'u'), g2 * f2 / d)]
line('I4. det, u loop, v loop, u->v, v->u as predicted: %s' % c4)
if not all(c4): fail(4, 'formulas')

# I5: a middle part
def side_weights():
    return dict(f1=rnd(), f2=rnd(), al=rnd(), g1=rnd(), g2=rnd(), be=rnd())
def sides(w):
    F = graph(['u', 'x'], {('u', 'x'): w['f1'], ('x', 'u'): w['f2'], ('x', 'x'): w['al']})
    G = graph(['y', 'v'], {('y', 'v'): w['g1'], ('v', 'y'): w['g2'], ('y', 'y'): w['be']})
    return F, G
def run3(w, M):
    F, G = sides(w); FM = execute(F, M); return execute(FM, G), det_record(F, M) * det_record(FM, G)
def depends(fun, w, keys):
    base = fun(w); w2 = dict(w)
    for k in keys: w2[k] = w[k] + 0.1
    return not close(fun(w2), base, 1e-9)
w = side_weights(); p, q = rnd(), rnd()
both = graph(['x', 'y'], {('x', 'y'): p, ('y', 'x'): q})
E, D = run3(w, both)
a = [abs(entry(E, 'u', 'v')) > 1e-12, abs(entry(E, 'v', 'u')) > 1e-12,
     depends(lambda ww: entry(run3(ww, both)[0], 'u', 'u'), w, ['be']), depends(lambda ww: entry(run3(ww, both)[0], 'v', 'v'), w, ['al']),
     depends(lambda ww: run3(ww, both)[1], w, ['al']) and depends(lambda ww: run3(ww, both)[1], w, ['be'])]
line('I5a. both ways: u->v, v->u bonded; u keeps G content; v keeps F content; one loop holds both: %s' % a)
k1, k1b, k2, k2b, mu = (rnd() for _ in range(5))
mem = graph(['x', 'y', 'm'], {('x', 'm'): k1, ('m', 'x'): k1b, ('y', 'm'): k2, ('m', 'y'): k2b, ('m', 'm'): mu})
E, D = run3(w, mem)
def mm(ww): return entry(run3(ww, mem)[0], 'm', 'm')
w00 = dict(w, al=0, be=0); wa = dict(w, be=0); wb = dict(w, al=0)
mixed = mm(w) - mm(wa) - mm(wb) + mm(w00)
b = [abs(entry(E, 'u', 'v')) < 1e-15 and abs(entry(E, 'v', 'u')) < 1e-15, close(D, 1),
     not depends(lambda ww: entry(run3(ww, mem)[0], 'u', 'm'), w, ['g1', 'g2', 'be']) and not depends(lambda ww: entry(run3(ww, mem)[0], 'm', 'v'), w, ['f1', 'f2', 'al']),
     abs(mixed) < 1e-12, depends(mm, w, ['al']) and depends(mm, w, ['be'])]
line("I5b. memory point: no u->v or v->u; nothing closes; each side's entries free of the other; m's loop has no term with both; m holds both: %s" % b)
one = graph(['x', 'y'], {('x', 'y'): p})
E, D = run3(w, one)
c = [abs(entry(E, 'u', 'v')) > 1e-12, abs(entry(E, 'v', 'u')) < 1e-15,
     not depends(lambda ww: entry(run3(ww, one)[0], 'v', 'v'), w, ['f1', 'f2', 'al']),
     depends(lambda ww: entry(run3(ww, both)[0], 'v', 'v'), w, ['f1', 'f2', 'al'])]
line("I5c. one way: u->v; no v->u; v's loop free of F; with both ways it is not: %s" % c)
if not (all(a) and all(b) and all(c)): fail(5, 'middle')

# I6: a string back
w0 = dict(w, al=0, be=0); k = 0.7 * np.exp(0.3j)
perfect = graph(['x', 'y'], {('x', 'y'): 1, ('y', 'x'): 1}); marked = graph(['x', 'y'], {('x', 'y'): k, ('y', 'x'): 1})
r = entry(run3(w0, marked)[0], 'u', 'v') / entry(run3(w0, perfect)[0], 'u', 'v')
back = entry(run3(w0, graph(['x', 'y'], {('x', 'y'): k}))[0], 'v', 'u')
line('I6. the string u->v through a mark k carries k: ratio %s (k = %s); way back through a one-way middle: %s' % (np.round(r, 9), np.round(k, 9), back))
if not close(r, k) or back != 0: fail(6, 'string')

# I7: crossing as one event
good = 0
for t in range(25):
    F, G = random_graph(rng, ['u1', 'u2', 'x1', 'x2']), random_graph(rng, ['x1', 'x2', 'v1'])
    good += same(flip(execute(F, G)), execute(flip(F), flip(G))) and close(det_record(flip(F), flip(G)), np.conj(det_record(F, G)))
line('I7. flipped meeting = meeting of the flipped parts, closed record conjugated: %d of 25' % good)
if good != 25: fail(7, 'flip')

# I8: copycat
Id = graph(['x', 'y'], {('x', 'y'): 1, ('y', 'x'): 1})
good = 0
for t in range(25):
    F = random_graph(rng, ['u1', 'u2', 'x'])
    good += same(execute(F, Id), rename(F, {'x': 'y'})) and close(det_record(F, Id), 1)
probe = graph(['u', 'x'], {('u', 'x'): 1, ('x', 'u'): 1}); target = rename(probe, {'x': 'y'})
vals = [0, 1, -1, 0.5, 1j]; keepers = []
for a_, b_, c_, d_ in itertools.product(vals, repeat=4):
    M = graph(['x', 'y'], {('x', 'y'): a_, ('y', 'x'): b_, ('x', 'x'): c_, ('y', 'y'): d_})
    if same(execute(probe, M), target): keepers.append((a_, b_, c_, d_))
line('I8. the identity wire moves the graph and closes nothing: %d of 25; middles on the grid that keep the probe: %s' % (good, keepers))
if good != 25 or keepers != [(1, 1, 0, 0)]: fail(8, 'copycat')

# I9: one loop
rows = []
for wv in [0, 0.5, -0.5, 0.9j, 1, -1, 1j, np.exp(0.3j), 1.5]:
    forever = all(abs(wv ** n) > 0 for n in range(1, 200))
    settles = abs(wv) < 1                                   # a geometric series converges exactly then
    S, term, sums = 0j, 1 + 0j, []
    for nn in range(2004):
        S += term; term *= wv
        if abs(S) > 1e100: break
        if nn >= 2000: sums.append(S)
    partial = max(abs(x - sums[0]) for x in sums) if len(sums) == 4 else float('inf')
    infinite = abs(1 - wv) < 1e-15                          # det(1 - w) = 0
    rows.append((wv, forever, settles, partial < 1e-6, infinite))
    if (forever != (wv != 0)) or (settles != (partial < 1e-6)) or (infinite != (wv == 1)): fail(9, str(wv))
line('I9. w: forever, settles (by |w| < 1), partial sums settle (numerically), record infinite:')
for r_ in rows: line('     %s' % (r_,))
coincide = all((w_ != 0) == (abs(w_) >= 1) == (w_ == 1) for w_ in (0, 1))
line('    weights 0 or 1: the three coincide: %s' % coincide)
if not coincide: fail(9, 'coincide')

# I10: phase mirrors
th = 0.7; good = 0
for t in range(25):
    w = side_weights()
    Ep, Dp = run3(w, perfect); Eh, Dh = run3(w, graph(['x', 'y'], {('x', 'y'): np.exp(1j * th), ('y', 'x'): np.exp(-1j * th)}))
    good += (close(Dp, Dh) and close(entry(Ep, 'u', 'u'), entry(Eh, 'u', 'u')) and close(entry(Ep, 'v', 'v'), entry(Eh, 'v', 'v'))
             and close(entry(Eh, 'u', 'v'), np.exp(1j * th) * entry(Ep, 'u', 'v')) and close(entry(Eh, 'v', 'u'), np.exp(-1j * th) * entry(Ep, 'v', 'u')))
t1, t2 = 0.9, 0.4
F = graph(['u', 'x1', 'x2'], {('u', 'x1'): 1, ('x2', 'u'): 1})
M = graph(['x1', 'y1', 'x2', 'y2'], {('x1', 'y1'): np.exp(1j * t1), ('y2', 'x2'): np.exp(-1j * t2)})
G = graph(['y1', 'y2'], {('y1', 'y2'): 1})
rt = entry(execute(execute(F, M), G), 'u', 'u')
line('I10. phase mirror: closed records and round trips as across a perfect mirror, passages carry the phase: %d of 25; two mirrors: round trip %s, e^(i(t1 - t2)) = %s'
     % (good, np.round(rt, 9), np.round(np.exp(1j * (t1 - t2)), 9)))
if good != 25 or not close(rt, np.exp(1j * (t1 - t2))): fail(10, 'phase')

# I11: Bell and GHZ
def ptranspose(rho):           # two qubits, transpose the second
    return rho.reshape(2, 2, 2, 2).transpose(0, 3, 2, 1).reshape(4, 4)
bell = np.zeros(4); bell[0] = bell[3] = 1 / np.sqrt(2); rb = np.outer(bell, bell)
ghz = np.zeros(8); ghz[0] = ghz[7] = 1 / np.sqrt(2); rg = np.outer(ghz, ghz).reshape(2, 2, 2, 2, 2, 2)
rab = np.einsum('abcdec->abde', rg).reshape(4, 4)          # trace out the third
Z = np.diag([1, -1]); ZZ = np.kron(Z, Z)
eb = np.linalg.eigvalsh(ptranspose(rb)).min(); eg = np.linalg.eigvalsh(ptranspose(rab)).min()
line('I11. Bell: least eigenvalue of the partial transpose %.3f; GHZ pair: %.3f, <ZZ> = %.3f' % (eb, eg, np.trace(rab @ ZZ).real))
if not (eb < -0.4 and eg > -1e-12 and abs(np.trace(rab @ ZZ) - 1) < 1e-12): fail(11, 'quantum')

line()
for k in range(1, 12): line('I%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'records.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

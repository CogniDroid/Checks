# Refers to: Finite and Infinite: Rules, Games and the Self, section 2 ("A small experiment shows this": MLL proof
# nets written as constellations, after Eng, chapter 10).
# Rebuilt on 29 Dec 2026: the original script was lost. Predictions are the document's three bullets, written here
# before the run; which structures are tried is my pick.
#
# Encoding: Eng's thesis, Definition 68.3 and Theorem 68.19. A proof structure's axioms are its vehicle, one star
# [+ad_a(X), +ad_b(X)] per axiom link; for each switching, the test has [-ad_v(X), +n_v(X)] for each atom v,
# [-n_u(X), -n_w(X), +n_v(X)] for a tensor, [-n_u(X), +n_v(X)] + [-n_w(X)] for a par switched left (and the mirror
# for right), and [-n_v(X), c_v(X)] for each conclusion (c_v uncoloured). The structure passes a switching when the
# vehicle and the test normalise into the one star of the uncoloured rays.
# Execution: these constellations are perfect (each ray has at most one partner; checked), so, as in Eng's proof of
# Theorem 68.19, it is enough to fuse stars along their links (his compression strategy, Definition 63.2); a link
# between two rays of one star is a closed cycle, and then the execution never ends (his Corollary 68.21). The fusion
# is cross-checked against engine/eng_exec.py (diagrams up to six occurrences) on every case small enough for it.
#
# Predictions:
#  N1. Two different proofs of the same formula, (A^ (x) A^) par (A par A) with the two ways of linking, pass the same
#      tests (all four switchings) and end in the same result, the one star [c(X)].
#  N2. The first proof written in another colour (ad replaced by adz) connects to nothing: every switching gives more
#      than one star. One bridge star [-adz_v(X), +ad_v(X)] per atom makes it pass every switching.
#  N3. A loop: |- A (x) A^ with one axiom on the tensor's two premises. The execution never ends.
#  N4. A split: |- A par B, A^, B^ with two axioms. Each switching gives two stars, the parts never meet; there is no
#      cycle, so with Mix (acyclic tests) it would pass.
#  N5. On the small cases (|- A, A^; |- A^ par A, both switchings; the loop of N3) the fusion agrees with Eng's
#      diagrams: the same results, and for the loop, the diagram search is cut at the size limit.
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, '..', 'engine', 'eng_exec.py')).read())
out = []; ok = {k: True for k in range(1, 6)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL N%d: %s' % (k, m))

# formulas: ('at', name) | ('tensor', name, l, r) | ('par', name, l, r)
def nodes(F, acc):
    acc.append(F)
    if F[0] != 'at': nodes(F[2], acc); nodes(F[3], acc)
    return acc
def pars(concl): return [N for F in concl for N in nodes(F, []) if N[0] == 'par']
def X(): return 'X'
def r(p, f): return (p, (f, 'X'))
def test(concl, switch):
    T = []
    for F in concl:
        for N in nodes(F, []):
            if N[0] == 'at': T.append([r('-', 'ad_' + N[1]), r('+', 'n_' + N[1])])
            elif N[0] == 'tensor': T.append([r('-', 'n_' + N[2][1]), r('-', 'n_' + N[3][1]), r('+', 'n_' + N[1])])
            else:
                u, w = N[2][1], N[3][1]
                if switch[N[1]] == 'L': T += [[r('-', 'n_' + u), r('+', 'n_' + N[1])], [r('-', 'n_' + w)]]
                else: T += [[r('-', 'n_' + u)], [r('-', 'n_' + w), r('+', 'n_' + N[1])]]
        T.append([r('-', 'n_' + F[1]), r(None, 'c_' + F[1])])
    return T
def vehicle(axioms, colour='ad'): return [[r('+', colour + '_' + a), r('+', colour + '_' + b)] for a, b in axioms]
def switchings(concl):
    ps = [N[1] for N in pars(concl)]
    for choice in itertools.product('LR', repeat=len(ps)): yield dict(zip(ps, choice))

def fuse(PHI):
    """Fusion of a perfect constellation. Returns ('loop', None) or ('done', stars)."""
    stars = [[(p, ren(t, 's%d' % i)) for p, t in st] for i, st in enumerate(PHI)]
    rays = [(i, j) for i, st in enumerate(stars) for j in range(len(st))]
    for x in rays:                                   # perfection: at most one partner per ray
        partners = [y for y in rays if y != x and matchable(stars[x[0]][x[1]], stars[y[0]][y[1]])]
        if len(partners) > 1: raise ValueError('not perfect')
    while True:
        found = None
        for i, st in enumerate(stars):
            for j in range(len(st)):
                for i2 in range(i, len(stars)):
                    for j2 in range(len(stars[i2])):
                        if (i2, j2) <= (i, j): continue
                        a, b = st[j], stars[i2][j2]
                        if a[0] and b[0] and a[0] != b[0] and unify(a[1], b[1], {}) is not None:
                            found = (i, j, i2, j2); break
                    if found: break
                if found: break
            if found: break
        if not found: return 'done', stars
        i, j, i2, j2 = found
        if i == i2: return 'loop', None
        s = unify(stars[i][j][1], stars[i2][j2][1], {})
        merged = [(p, subst(t, s)) for k, (p, t) in enumerate(stars[i]) if k != j] + \
                 [(p, subst(t, s)) for k, (p, t) in enumerate(stars[i2]) if k != j2]
        stars = [st for k, st in enumerate(stars) if k not in (i, i2)] + [merged]
def verdict(PHI, concl):
    kind, stars = fuse(PHI)
    if kind == 'loop': return 'loop', None
    norm = sorted(canon_star(st) for st in stars)
    target = [canon_star([r(None, 'c_' + F[1]) for F in concl])]
    return ('pass' if norm == target else 'fail'), norm

# N1
t1, t2, p1, p2 = ('at', 't1'), ('at', 't2'), ('at', 'p1'), ('at', 'p2')
form = [('par', 'R', ('tensor', 'T', t1, t2), ('par', 'P', p1, p2))]
proofs = {'straight': [('t1', 'p1'), ('t2', 'p2')], 'crossed': [('t1', 'p2'), ('t2', 'p1')]}
res = {}
for name, ax in proofs.items():
    res[name] = [verdict(vehicle(ax) + test(form, sw), form) for sw in switchings(form)]
    line('N1. %s: %s' % (name, [(v, n) for v, n in res[name]]))
if not all(v == 'pass' for name in res for v, _ in res[name]) or res['straight'] != res['crossed']: fail(1, 'two proofs')
# N2
other = [verdict(vehicle(proofs['straight'], 'adz') + test(form, sw), form) for sw in switchings(form)]
bridges = [[r('-', 'adz_' + v), r('+', 'ad_' + v)] for v in ('t1', 't2', 'p1', 'p2')]
bridged = [verdict(vehicle(proofs['straight'], 'adz') + bridges + test(form, sw), form) for sw in switchings(form)]
line('N2. another colour: %s' % [(v, len(n) if n else None) for v, n in other])
line('    with one bridge per atom: %s' % [v for v, _ in bridged])
if not all(v == 'fail' and len(n) > 1 for v, n in other) or not all(v == 'pass' for v, _ in bridged): fail(2, 'colour')
# N3
loopf = [('tensor', 'T', ('at', 'a'), ('at', 'b'))]
loopv = vehicle([('a', 'b')])
v3 = [verdict(loopv + test(loopf, sw), loopf) for sw in switchings(loopf)]
line('N3. loop: %s' % [v for v, _ in v3])
if [v for v, _ in v3] != ['loop']: fail(3, 'loop')
# N4
splitf = [('par', 'P', ('at', 'a'), ('at', 'b')), ('at', 'a2'), ('at', 'b2')]
splitv = vehicle([('a', 'a2'), ('b', 'b2')])
v4 = [verdict(splitv + test(splitf, sw), splitf) for sw in switchings(splitf)]
line('N4. split: %s' % [(v, n) for v, n in v4])
if not all(v == 'fail' and len(n) == 2 for v, n in v4): fail(4, 'split')
# N5: cross-check against Eng's diagrams
cases = [('|- A, A^', [('at', 'a'), ('at', 'b')], [('a', 'b')]),
         ('|- A^ par A', [('par', 'P', ('at', 'a'), ('at', 'b'))], [('a', 'b')]),
         ('loop', loopf, [('a', 'b')])]
for name, concl, ax in cases:
    for sw in switchings(concl):
        PHI = vehicle(ax) + test(concl, sw)
        v, normf = verdict(PHI, concl)
        resE, trunc = execute(PHI, 6)
        agree = (v == 'loop' and trunc) or (not trunc and sorted(resE) == normf)
        line('N5. %s %s: fusion %s %s; Eng %s, cut %s: %s' % (name, sw, v, normf, sorted(resE), trunc, 'agree' if agree else 'DISAGREE'))
        if not agree: fail(5, name)

line()
for k in range(1, 6): line('N%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'mll_tests.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

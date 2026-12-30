# Refers to: Self-Duality and Half-Duality, section 18, "The four-sided calculus does not tell them apart" (the
# question left Open there: whether a calculus with order tells the four orders apart).
# Exact form (Claude's): in the four-sided form of A Cycle and a Direction (section 7), the middle connectives are
# the directed ones, the dot as the directed tensor (dt) and the primed dot as the directed par (dp), and X -o C on
# sides 2 and 0 is the sequent |- X^perp, C. The four orders of section 18, with A, B the atoms X, Y:
#   consensual   c1: X dt Y -o C      c2: Y dp X -o C
#   other two    n1: X dp Y -o C      n2: Y dt X -o C
# Section 18 proves that without order (plain MLL, dt read as tensor, dp as par) n2 holds exactly when c1 does and
# n1 exactly when c2 does, for every C. Here C runs over every formula with X and Y once each, alone (one
# connective) or with one more atom Z and its dual inside C (three connectives): 8 + 7,680 formulas, each
# connective one of t, dt, p, dp. Nets as in acycle_nets.py (each atom with its dual once; the cycle's drawing;
# switchings; Slavnov's second round), the twist rule.
# Predictions, written before the run:
#  F1. Plain MLL (order forgotten, no drawing, no second round): c1 and n2 agree for every C, and c2 and n1 agree
#      for every C (section 18's proof, as a check of the script).
#  F2. With order: c1 and n2 differ for some C (X dt Y and Y dt X are not interchangeable: C = X dt Y itself), and
#      likewise c2 and n1.
#  F3. The two views together: I do not know whether any C makes both c1 and c2 hold (a tensor and a par entailing
#      one C, without Mix); if some do, with order the pair (c1, c2) and the pair (n1, n2) hold for different
#      sets of C. No prediction on the counts.
# Outcome (first run): F1, F2 held; F3: no C satisfies both views of a contract, in either logic (both sets
# empty). With order the twins never hold together: c1 for 63 C, n2 for 63 others; c2 for 130, n1 for 130 others.
# Added after the first run, before the second: Mix (switchings may disconnect, but never close a cycle), since
# a tensor and a par entail one C only with Mix.
#  F4. With Mix, some C satisfy both consensual views (C = X par Y at least, from X tensor Y |- X par Y).
#      Plain MLL with Mix: the consensual pair and the other pair hold for the same C. With order and Mix: the two
#      pairs hold for different sets of C (order tells the contracts apart). No prediction on the counts.
# Outcome (second run): F1 to F4 held. Plain MLL with Mix: both pairs hold for the same 2,052 C. With order and
# Mix: c1 250, n2 250, c2 250, n1 250, each twin pair disjoint; both consensual views 131 C, both other views 131
# other C, none in common (e.g. X par Y against Y par X): the result records who wrote which seat.
# Added after the second run, before the third (the caveats of the text):
#  F5. The mirror rule instead of the twist rule, with Mix: again the twins never hold together, and the two pairs
#      of views hold for disjoint, non-empty sets of C. No prediction on the counts.
#  F6. Cut with Mix, at small sizes (random, seed 2026): A a formula on 2 or 3 atoms, Gamma and Delta one or two
#      formulas with A's duals (resp. A's atoms) and at most one more atom pair each; whenever |- Gamma, A and
#      |- A^perp, Delta are nets, |- Gamma, Delta is a net. Without Mix (A Cycle and a Direction's theorem, a check
#      of the script) and with Mix (my guess: Mix touches only the switchings, which keep the cut steps for MLL
#      with Mix, Fleury and Retore), under both rules: no failure.
# Outcome (third run): F1 to F6 held. Mirror rule with Mix: the same counts (250, 131), the roles mirrored: the
# consensual pair now gives Y par X, the other X par Y. Cuts: 1,090 and 1,072 without Mix, 1,393 and 1,402 with
# Mix (twist, mirror), every result a net.
# Added after the third run, before the fourth (my reading of 30 Dec: that a cycle has a direction is an
# assumption; choice is built into LL as its additives; the direction of the cycle is the choice made):
#  F7. With Mix, the mirror rule's sets are the twist rule's exchanged: the C satisfying both consensual views under
#      the mirror rule are exactly those satisfying both other views under the twist rule, and conversely. So with
#      no direction chosen the four orders are not told apart: asking both directions at once (with) leaves no C
#      for either pair, allowing either direction (plus) gives the same C to both pairs; one chosen direction
#      tells them apart.
# Outcome (fourth run, predictions untouched): F1 to F6 held; F7 failed in part, the prediction was wrong, not
# the script. With (both directions) leaves no C for either pair, as predicted. But the exchange is exact only on the
# results without a directed connective (63 of each 131): of the mirror rule's consensual results 87 are the twist
# rule's other ones; the 44 that are not all contain a directed connective. So plus gives both pairs the same
# plain results, while results that carry a direction keep a trace of the one chosen.
# Added after the fifth run, before the sixth (seen first in a separate check run on the same sets):
#  F8. The exchange is exact once the directed tensor and directed par are exchanged inside C too: swapping dt and
#      dp throughout C maps the mirror rule's consensual set onto the twist rule's other set, and its other set
#      onto the twist rule's consensual set; the 7,688 formulas are closed under the swap; under plus, the
#      consensual set swapped is the other set.
# Outcome (sixth run): F1 to F6 and F8 held; F7 as in the fourth run.
# Writes results/four_orders.txt. Seconds.
import os, itertools, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('acn', os.path.join(HERE, 'acycle_nets.py'))
acn = importlib.util.module_from_spec(spec); spec.loader.exec_module(acn)
out = []; ok = {1: True, 2: True, 3: True}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL F%d: %s' % (k, m))
X, Y, Z, Zd = ('a', 'X', 0), ('a', 'Y', 0), ('a', 'Z', 0), ('a', 'Z', 2)
CONNS = ('t', 'dt', 'p', 'dp')
def trees(leaves):
    if len(leaves) == 1: yield leaves[0]; return
    for k in range(1, len(leaves)):
        for l in trees(leaves[:k]):
            for r in trees(leaves[k:]):
                for c in CONNS: yield (c, l, r)
def all_C():
    for perm in itertools.permutations([X, Y]): yield from trees(list(perm))
    for perm in itertools.permutations([X, Y, Z, Zd]): yield from trees(list(perm))
def plain(F): return F if F[0] == 'a' else ({'dt': 't', 'dp': 'p'}.get(F[0], F[0]), plain(F[1]), plain(F[2]))
def mll(seq, mix=False):
    """Plain MLL net (no order): atoms paired with their duals, Danos-Regnier switchings."""
    nodes = []
    def build(F):
        i = len(nodes)
        if F[0] == 'a': nodes.append(F); return i
        nodes.append(None); l = build(F[1]); r = build(F[2]); nodes[i] = (F[0], l, r); return i
    for F in seq: build(plain(F))
    by = {}
    for i, n in enumerate(nodes):
        if n[0] == 'a': by.setdefault(n[1], []).append(i)
    links = []
    for occ in by.values():
        if len(occ) != 2 or (nodes[occ[0]][2] - nodes[occ[1]][2]) % 4 != 2: return False
        links.append(tuple(occ))
    N = len(nodes); conns = [i for i, n in enumerate(nodes) if n[0] != 'a']
    pars = [i for i in conns if nodes[i][0] == 'p']
    for ch in itertools.product((1, 2), repeat=len(pars)):
        e = list(links); cm = dict(zip(pars, ch))
        for i in conns:
            c, l, r = nodes[i]
            e += [(i, nodes[i][cm[i]])] if i in cm else [(i, l), (i, r)]
        if len(e) != N - 1 and not mix: return False
        par = list(range(N))
        def f(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for a, b in e:
            ra, rb = f(a), f(b)
            if ra == rb: return False
            par[ra] = rb
    return True
X1, X2 = ('dt', X, Y), ('dp', Y, X)       # consensual
N1, N2 = ('dp', X, Y), ('dt', Y, X)       # the other two
def holds(F, C, plain_logic):
    seq = [acn.neg(F), C]
    return mll(seq) if plain_logic else acn.is_net(seq, rule='twist')
res = {}
Cs = list(all_C())
for name, pl in (('plain MLL', True), ('with order', False)):
    r = {k: set() for k in ('c1', 'c2', 'n1', 'n2')}
    for k, C in enumerate(Cs):
        for key, F in (('c1', X1), ('c2', X2), ('n1', N1), ('n2', N2)):
            if holds(F, C, pl): r[key].add(k)
    res[name] = r
    cons = r['c1'] & r['c2']; non = r['n1'] & r['n2']
    line('%s: of %d formulas C, c1 holds for %d, n2 for %d (differ on %d); c2 for %d, n1 for %d (differ on %d); '
         'both consensual views %d, both other views %d, these two sets differ on %d'
         % (name, len(Cs), len(r['c1']), len(r['n2']), len(r['c1'] ^ r['n2']), len(r['c2']), len(r['n1']),
            len(r['c2'] ^ r['n1']), len(cons), len(non), len(cons ^ non)))
    for lab, S in (('c1 not n2', r['c1'] - r['n2']), ('n2 not c1', r['n2'] - r['c1']), ('c2 not n1', r['c2'] - r['n1']),
                   ('n1 not c2', r['n1'] - r['c2']), ('both consensual', cons), ('both other', non)):
        ex = sorted(S)[:3]
        if ex: line('    %s, e.g. %s' % (lab, '; '.join(str(Cs[i]) for i in ex)))
p, o = res['plain MLL'], res['with order']
if p['c1'] != p['n2'] or p['c2'] != p['n1']: fail(1, 'plain MLL tells them apart')
if not (o['c1'] != o['n2'] and o['c2'] != o['n1']): fail(2, 'order does not')
ok[4] = True
src = open(os.path.join(HERE, 'acycle_nets.py')).read().replace("if len(edges)!=N-1: return False",
                                                                "if len(edges)>N-1: return False")
mixns = {}; exec(src, mixns)
def holds_mix(F, C, plain_logic):
    seq = [acn.neg(F), C]
    return mll(seq, mix=True) if plain_logic else mixns['is_net'](seq, rule='twist')
for name, pl in (('plain MLL with Mix', True), ('with order and Mix', False)):
    r = {k: set() for k in ('c1', 'c2', 'n1', 'n2')}
    for k, C in enumerate(Cs):
        for key, F in (('c1', X1), ('c2', X2), ('n1', N1), ('n2', N2)):
            if holds_mix(F, C, pl): r[key].add(k)
    res[name] = r
    cons = r['c1'] & r['c2']; non = r['n1'] & r['n2']
    line('%s: c1 %d, n2 %d (differ on %d); c2 %d, n1 %d (differ on %d); both consensual views %d, both other '
         'views %d, these two sets differ on %d' % (name, len(r['c1']), len(r['n2']), len(r['c1'] ^ r['n2']),
         len(r['c2']), len(r['n1']), len(r['c2'] ^ r['n1']), len(cons), len(non), len(cons ^ non)))
    for lab, S in (('both consensual', cons), ('both other', non), ('consensual only', cons - non),
                   ('other only', non - cons)):
        ex = sorted(S)[:3]
        if ex: line('    %s, e.g. %s' % (lab, '; '.join(str(Cs[i]) for i in ex)))
pm, om = res['plain MLL with Mix'], res['with order and Mix']
consP = pm['c1'] & pm['c2']; nonP = pm['n1'] & pm['n2']; consO = om['c1'] & om['c2']; nonO = om['n1'] & om['n2']
if not (consP and consP == nonP and consO != nonO): fail(4, 'Mix')
ok[5] = True; ok[6] = True
r = {k: set() for k in ('c1', 'c2', 'n1', 'n2')}
for k, C in enumerate(Cs):
    for key, F in (('c1', X1), ('c2', X2), ('n1', N1), ('n2', N2)):
        if mixns['is_net']([acn.neg(F), C], rule='mirror'): r[key].add(k)
cons = r['c1'] & r['c2']; non = r['n1'] & r['n2']
line('mirror rule with Mix: c1 %d, n2 %d (in common %d); c2 %d, n1 %d (in common %d); both consensual %d, both other '
     '%d, in common %d' % (len(r['c1']), len(r['n2']), len(r['c1'] & r['n2']), len(r['c2']), len(r['n1']),
     len(r['c2'] & r['n1']), len(cons), len(non), len(cons & non)))
for lab, S in (('both consensual', cons), ('both other', non)):
    ex = sorted(S)[:2]
    if ex: line('    %s, e.g. %s' % (lab, '; '.join(str(Cs[i]) for i in ex)))
if r['c1'] & r['n2'] or r['c2'] & r['n1'] or not cons or not non or cons & non: fail(5, 'mirror')
import random
rng = random.Random(2026)
def rform(atoms):
    atoms = atoms[:]; rng.shuffle(atoms)
    def build(xs):
        if len(xs) == 1: return xs[0]
        k = rng.randint(1, len(xs) - 1)
        return (rng.choice(CONNS), build(xs[:k]), build(xs[k:]))
    return build(atoms)
def rlist(atoms):
    atoms = atoms[:]; rng.shuffle(atoms)
    if len(atoms) >= 2 and rng.random() < 0.5:
        k = rng.randint(1, len(atoms) - 1); return [rform(atoms[:k]), rform(atoms[k:])]
    return [rform(atoms)]
def find(atoms, test, tries=300):
    for _ in range(tries):
        L = rlist(atoms)
        if test(L): return L
    return None
for mixname, NET in (('without Mix', acn.is_net), ('with Mix', mixns['is_net'])):
    for rule in ('twist', 'mirror'):
        tested = bad = 0; first = None
        for trial in range(1500):
            P = ['p%d' % i for i in range(rng.choice((2, 3)))]
            A = rform([('a', x, 0) for x in P])
            q = [('a', 'q', 0), ('a', 'q', 2)] if rng.random() < 0.5 else []
            rr = [('a', 'r', 0), ('a', 'r', 2)] if rng.random() < 0.5 else []
            G = find([('a', x, 2) for x in P] + q, lambda L: NET(L + [A], rule=rule))
            if G is None: continue
            D = find([('a', x, 0) for x in P] + rr, lambda L: NET([acn.neg(A)] + L, rule=rule))
            if D is None: continue
            tested += 1
            if not NET(G + D, rule=rule):
                bad += 1
                if first is None: first = (G, A, D)
        line('cut %s, %s rule: %d cuts of two nets tested, %d results not nets%s'
             % (mixname, rule, tested, bad, '' if first is None else '; first: %s' % (first,)))
        if bad or tested < 100: fail(6, '%s %s' % (mixname, rule))
ok[7] = True
def pairs_under(rule):
    r = {k: set() for k in ('c1', 'c2', 'n1', 'n2')}
    for k, C in enumerate(Cs):
        for key, F in (('c1', X1), ('c2', X2), ('n1', N1), ('n2', N2)):
            if mixns['is_net']([acn.neg(F), C], rule=rule): r[key].add(k)
    return r['c1'] & r['c2'], r['n1'] & r['n2']
consT, nonT = pairs_under('twist'); consM, nonM = pairs_under('mirror')
line('direction as a choice: consensual under mirror = other under twist: %s; other under mirror = consensual under '
     'twist: %s' % (consM == nonT, nonM == consT))
line('    both directions (with): consensual %d, other %d; either direction (plus): consensual %d, other %d, equal %s'
     % (len(consT & consM), len(nonT & nonM), len(consT | consM), len(nonT | nonM), (consT | consM) == (nonT | nonM)))
if not (consM == nonT and nonM == consT and not (consT & consM) and not (nonT & nonM)
        and (consT | consM) == (nonT | nonM)): fail(7, 'direction')
def has_dir(C): return C[0] in ('dt', 'dp') or (C[0] != 'a' and (has_dir(C[1]) or has_dir(C[2])))
plain_idx = {i for i, C in enumerate(Cs) if not has_dir(C)}
line('    exchange: consensual under mirror and other under twist share %d of %d; on results without a directed '
     'connective: consensual under mirror = other under twist %s, other under mirror = consensual under twist %s '
     '(%d each)' % (len(consM & nonT), len(consM), (consM & plain_idx) == (nonT & plain_idx),
                   (nonM & plain_idx) == (consT & plain_idx), len(consT & plain_idx)))
line('    either direction (plus), plain results only: consensual %d, other %d, equal %s'
     % (len((consT | consM) & plain_idx), len((nonT | nonM) & plain_idx),
        ((consT | consM) & plain_idx) == ((nonT | nonM) & plain_idx)))
ok[8] = True
def swap(C): return C if C[0] == 'a' else ({'dt': 'dp', 'dp': 'dt'}.get(C[0], C[0]), swap(C[1]), swap(C[2]))
cidx = {C: i for i, C in enumerate(Cs)}
def image(S): return {cidx.get(swap(Cs[i])) for i in S}
closed = all(swap(C) in cidx for C in Cs)
e1, e2, e3 = image(consM) == nonT, image(nonM) == consT, image(consT | consM) == (nonT | nonM)
line('exchange with dt and dp swapped inside C: formulas closed under the swap %s; consensual under mirror, swapped, '
     '= other under twist %s; other under mirror, swapped, = consensual under twist %s; under plus, consensual '
     'swapped = other %s' % (closed, e1, e2, e3))
if not (closed and e1 and e2 and e3): fail(8, 'swap')
line()
for k in sorted(ok): line('F%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'four_orders.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

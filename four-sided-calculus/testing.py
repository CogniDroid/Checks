# Refers to: Four-Sided Calculus: First Draft, section 5 ("The checks" and its table), with the statements it points
# to in sections 4.3 ("An entailment that sees all four sides") and 4.4 ("What h cannot do").
# Rebuilt on 29 Dec 2026: the original program and its random samples are lost, so the counts here are those of a
# new draw (seed 2026), not the document's 599, 597, 1,200 and 545. Predictions are the document's results, written
# here before the run; how the samples are drawn follows the document's description, the details are mine.
#
# Three provers. (1) The calculus itself, from the rules of section 3 (axiom |- p@i, p@(i+2); negation and the
# half-step move a formula two sides and one side; "and" and "or" by the table of 3.3), cut-free backward search.
# (2) An independent two-sided MLL prover (left and right rules for tensor and par), used on the translation of
# section 4.2 (twice the atoms; side 0, 1, 2, 3 = p, p', ~p, ~p'). (3) fourside.py's System, for comparison.
# Samples: provable sequents built upward from axioms by random rules; unprovable ones by flipping one connective
# (tensor <-> par, odot <-> odot'), which keeps the atoms balanced; then h and ~ inserted without changing the
# meaning (h^4 X or ~~X for a subformula X, or a formula on side i written as h A on side i - 1). Three atoms, at most
# 11 atom occurrences per sequent.
#
# Predictions:
#  S1. 9 known MLL cases (commutativity of tensor and par, associativity of tensor and par, linear distributivity and
#      its converse, Mix as A (x) B |- A par B, the excluded middle with par and with tensor): 9 of 9 agree with MLL.
#  S2. Sides 0 and 2 (no h), against the two-sided MLL prover: none disagree.
#  S3. All four sides, with h and ~ inside formulas, against the MLL prover on the translation: none disagree; and
#      fourside.py's prover agrees with both.
#  S4. Ring identities on every side (h(A . B) = hA .' hB for each of the four connectives, De Morgan ~(A . B) =
#      ~A .'' ~B, h(hA) = ~A), as entailments both ways: no failures.
#  S5. Section 4.3 and 4.4: neither p (x) q |- p (.) q nor the converse; with Mix only p (x) q |- p (.) q; on sides 0
#      and 2 alone they are equivalent; contraposition (A |- B gives ~B |- ~A) on random pairs; p (x) (q par r) |-
#      (p (x) q) par r holds while its h-images entail each other in neither direction; |- (p par ~p)@0 and
#      |- h(p par ~p)@0 hold and |- hh(p par ~p)@0 does not.
#  S6. Cut: both premises built by the rules, the result searched without cut: no failures.
#  S7. The quarter-turn axiom: |- p@0, p@0 is derivable neither in the calculus nor (as |- p, p) in MLL.
#  S8. Every sequent built as provable is found derivable by the calculus's prover (a check of the generator).
# First run (29 Dec 2026): the generator never stopped, since it could draw an odd target size (11) while every
# built sequent has an even number of atom occurrences; the target is now even, at most 10. Predictions unchanged.
import os, sys, random, itertools
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.setrecursionlimit(10000)
import fourside
out = []; ok = {k: True for k in range(1, 9)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL S%d: %s' % (k, m))
    ok[k] = False
CON = {0: '⊗', 1: '⊙', 2: '⅋', 3: '⊙′'}
def is_and(k, s): return (k + s) % 4 < 2
def at(p): return ('at', p)
def H(A): return ('h', A)
def N(A): return ('n', A)
def C(k, A, B): return ('c', k, A, B)
def show(F):
    if F[0] == 'at': return F[1]
    if F[0] == 'h': return 'h' + show(F[1])
    if F[0] == 'n': return '~' + show(F[1])
    return '(%s %s %s)' % (show(F[2]), CON[F[1]], show(F[3]))
def occ(F): return 1 if F[0] == 'at' else occ(F[1]) if F[0] in 'hn' else occ(F[2]) + occ(F[3])

# (1) the calculus: strip h and ~ at the top (the two moving rules), then axiom or a connective rule
def top(F, s):
    while F[0] in ('h', 'n'):
        s = s + (1 if F[0] == 'h' else 2); F = F[1]
    return F, s % 4
def atom_sides(F, s, acc):
    F, s = top(F, s)
    if F[0] == 'at': acc.append((F[1], s))
    else: atom_sides(F[2], s, acc); atom_sides(F[3], s, acc)
def balanced(G):
    acc = []
    for F, s in G: atom_sides(F, s, acc)
    cnt = {}
    for a, s in acc: c = cnt.setdefault(a, [0, 0, 0, 0]); c[s] += 1
    return all(c[0] == c[2] and c[1] == c[3] for c in cnt.values())
def subsets(items):
    n = len(items); seen = set()
    for m in range(1 << n):
        L = tuple(sorted(items[i] for i in range(n) if m >> i & 1))
        if L in seen: continue
        seen.add(L); R = tuple(sorted(items[i] for i in range(n) if not m >> i & 1)); yield L, R
def calc(G, mix=False):
    return _calc(tuple(sorted(top(F, s) for F, s in G)), mix)
@lru_cache(maxsize=None)
def _calc(G, mix):
    if not G or not balanced(G): return False
    if len(G) == 2 and G[0][0][0] == 'at' and G[1][0][0] == 'at' and G[0][0] == G[1][0] and (G[0][1] - G[1][1]) % 4 == 2:
        return True
    tried = set()
    for i, (F, s) in enumerate(G):
        if F[0] != 'c' or (F, s) in tried: continue
        tried.add((F, s)); rest = G[:i] + G[i + 1:]
        A, B = top(F[2], s), top(F[3], s)
        if is_and(F[1], s):
            for L, R in subsets(list(rest)):
                if _calc(tuple(sorted(L + (A,))), mix) and _calc(tuple(sorted(R + (B,))), mix): return True
        elif _calc(tuple(sorted(rest + (A, B))), mix): return True
    if mix:
        for L, R in subsets(list(G)):
            if L and R and _calc(L, mix) and _calc(R, mix): return True
    return False

# translation of section 4.2 into one-sided MLL on twice the atoms
def tr(F, s):
    F, s = top(F, s)
    if F[0] == 'at': return ('lit', F[1] + ("'" if s % 2 else ''), s < 2)
    return ('⊗' if is_and(F[1], s) else '⅋', tr(F[2], s), tr(F[3], s))
def dual(X):
    if X[0] == 'lit': return ('lit', X[1], not X[2])
    return ('⅋' if X[0] == '⊗' else '⊗', dual(X[1]), dual(X[2]))
# (2) independent two-sided MLL prover; literals kept positive by moving negated ones across
def mll(left, right):
    L, R = [], []
    for X in left:
        (R if X[0] == 'lit' and not X[2] else L).append(('lit', X[1], True) if X[0] == 'lit' else X)
    for X in right:
        (L if X[0] == 'lit' and not X[2] else R).append(('lit', X[1], True) if X[0] == 'lit' else X)
    return _mll(tuple(sorted(L)), tuple(sorted(R)))
@lru_cache(maxsize=None)
def _mll(L, R):
    cl = {}
    for X in L: cl[X] = cl.get(X, 0) + (1 if X[0] == 'lit' else 0)
    lits_l = sorted(x[1] for x in L if x[0] == 'lit'); lits_r = sorted(x[1] for x in R if x[0] == 'lit')
    def atoms(X, acc):
        if X[0] == 'lit': acc.append((X[1], X[2]))
        else: atoms(X[1], acc); atoms(X[2], acc)
    accL, accR = [], []
    for X in L: atoms(X, accL)
    for X in R: atoms(X, accR)
    bal = {}
    for a, p in accL: bal[a] = bal.get(a, 0) + (1 if p else -1)
    for a, p in accR: bal[a] = bal.get(a, 0) - (1 if p else -1)
    if any(v != 0 for v in bal.values()): return False
    if len(L) == 1 and len(R) == 1 and L[0] == R[0] and L[0][0] == 'lit': return True
    for i, X in enumerate(R):
        if X[0] == 'lit': continue
        Rr = R[:i] + R[i + 1:]
        if X[0] == '⅋':
            if mll(L, Rr + (X[1], X[2])): return True
        else:
            for Ls, Lo in subsets(list(L)):
                for Rs, Ro in subsets(list(Rr)):
                    if mll(Ls, Rs + (X[1],)) and mll(Lo, Ro + (X[2],)): return True
    for i, X in enumerate(L):
        if X[0] == 'lit': continue
        Lr = L[:i] + L[i + 1:]
        if X[0] == '⊗':
            if mll(Lr + (X[1], X[2]), R): return True
        else:
            for Ls, Lo in subsets(list(Lr)):
                for Rs, Ro in subsets(list(R)):
                    if mll(Ls + (X[1],), Rs) and mll(Lo + (X[2],), Ro): return True
    return False
def mll_onesided(Xs, rng):
    """|- Xs, asked two-sidedly: a random part of it moved to the left as duals."""
    left, right = [], []
    for X in Xs: (left.append(dual(X)) if rng.random() < 0.4 else right.append(X))
    return mll(tuple(left), tuple(right))
# (3) fourside.py
ATOMS = 'pqr'
def enc(F, s):
    F, s = top(F, s)
    if F[0] == 'at': return fourside.lit(ATOMS.index(F[1]), s)
    return fourside.node((F[1] + s) % 4, enc(F[2], s), enc(F[3], s))
SYS = fourside.System([(0, 2)])
def fs(G): return SYS.derivable(tuple(enc(F, s) for F, s in G))

rng = random.Random(2026)
def move(F, i, s):
    """F on side i, rewritten to stand on side s with the same meaning: h^m F with m = i - s."""
    for _ in range((i - s) % 4): F = H(F)
    return F
def build(rng, maxocc=11, sides=(0, 1, 2, 3), conns=(0, 1, 2, 3)):
    pool = []
    def axiom():
        p = rng.choice(ATOMS); i = rng.choice(sides)
        return [(at(p), i), (at(p), (i + 2) % 4)]
    pool = [axiom() for _ in range(3)]
    target = 2 * rng.randint(1, maxocc // 2)        # built sequents have an even number of atom occurrences
    while True:
        cands = [G for G in pool if sum(occ(F) for F, s in G) >= target]
        if cands: return rng.choice(cands)
        op = rng.random()
        if op < 0.25: pool.append(axiom()); continue
        if op < 0.6:                                     # "and": two derived sequents
            G1, G2 = rng.sample(pool, 2) if len(pool) > 1 else (pool[0], axiom())
            if sum(occ(F) for F, s in G1 + G2) > maxocc: continue
            (A, i), (B, j) = rng.choice(G1), rng.choice(G2)
            s = rng.choice(sides) if sides != (0, 2) else i
            if sides == (0, 2) and i != j: continue
            ks = [k for k in conns if is_and(k, s)]
            F = C(rng.choice(ks), move(A, i, s), move(B, j, s))
            new = [x for x in G1 if x != (A, i)] + [x for x in G2 if x != (B, j)]
            # remove only one copy of each
            new = list(G1); new.remove((A, i)); r2 = list(G2); r2.remove((B, j)); new += r2 + [(F, s)]
            pool.append(new)
        else:                                            # "or": two formulas of one sequent
            G = rng.choice(pool)
            if len(G) < 3: continue
            (A, i), (B, j) = rng.sample(G, 2)
            s = rng.choice(sides) if sides != (0, 2) else i
            if sides == (0, 2) and i != j: continue
            ks = [k for k in conns if not is_and(k, s)]
            new = list(G); new.remove((A, i)); new.remove((B, j)); new.append((C(rng.choice(ks), move(A, i, s), move(B, j, s)), s))
            pool.append(new)
def flip_one(G, rng):
    nodes = []
    def walk(F, path):
        if F[0] == 'c': nodes.append(path)
        if F[0] in 'hn': walk(F[1], path + (1,))
        elif F[0] == 'c': walk(F[2], path + (2,)); walk(F[3], path + (3,))
    idx = [(n, p) for n, (F, s) in enumerate(G) for p in [None] if True]
    paths = []
    for n, (F, s) in enumerate(G):
        nodes.clear(); walk(F, ()); paths += [(n, p) for p in nodes]
    if not paths: return None
    n, p = rng.choice(paths)
    def flip(F, p):
        if not p: return C((F[1] + 2) % 4, F[2], F[3])
        if F[0] in 'hn': return (F[0], flip(F[1], p[1:]))
        return C(F[1], flip(F[2], p[1:]), F[3]) if p[0] == 2 else C(F[1], F[2], flip(F[3], p[1:]))
    G = list(G); F, s = G[n]; G[n] = (flip(F, p), s); return G
def disguise(G, rng):
    def go(F):
        if rng.random() < 0.25: F = N(N(F)) if rng.random() < 0.5 else H(H(H(H(F))))
        if F[0] == 'c': return C(F[1], go(F[2]), go(F[3]))
        if F[0] in 'hn': return (F[0], go(F[1]))
        return F
    out_ = []
    for F, s in G:
        F = go(F)
        if rng.random() < 0.3: F, s = H(F), (s - 1) % 4
        out_.append((F, s))
    return out_

# S1
p, q, r = at('p'), at('q'), at('r')
T, P = 0, 2
known = [('A (x) B |- B (x) A', [(C(T, q, p), 0), (C(T, p, q), 2)], True), ('A par B |- B par A', [(C(P, q, p), 0), (C(P, p, q), 2)], True),
         ('(A (x) B) (x) C |- A (x) (B (x) C)', [(C(T, p, C(T, q, r)), 0), (C(T, C(T, p, q), r), 2)], True),
         ('(A par B) par C |- A par (B par C)', [(C(P, p, C(P, q, r)), 0), (C(P, C(P, p, q), r), 2)], True),
         ('A (x) (B par C) |- (A (x) B) par C', [(C(P, C(T, p, q), r), 0), (C(T, p, C(P, q, r)), 2)], True),
         ('(A (x) B) par C |- A (x) (B par C)', [(C(T, p, C(P, q, r)), 0), (C(P, C(T, p, q), r), 2)], False),
         ('Mix: A (x) B |- A par B', [(C(P, p, q), 0), (C(T, p, q), 2)], False),
         ('|- p par ~p', [(C(P, p, N(p)), 0)], True), ('|- p (x) ~p', [(C(T, p, N(p)), 0)], False)]
agree = 0
for name, G, exp in known:
    a1, a2 = calc(G), mll((), tuple(tr(F, s) for F, s in G))
    agree += (a1 == exp and a2 == exp)
    if not (a1 == exp == a2): line('   S1 disagreement: %s: calculus %s, MLL %s, known %s' % (name, a1, a2, exp))
line('S1. known MLL cases: %d of %d agree' % (agree, len(known)))
if agree != 9: fail(1, 'known')
# S2
cnt = {True: 0, False: 0}; dis = 0
for t in range(600):
    G = build(rng, sides=(0, 2), conns=(0, 2))
    if t % 2: G = flip_one(G, rng) or G
    a = calc(G); b = mll_onesided([tr(F, s) for F, s in G], rng); cnt[a] += 1
    if t % 100 == 99: print('   S2 progress', t + 1, flush=True)
    if a != b: dis += 1; line('   S2 disagreement: %s' % [(show(F), s) for F, s in G])
line('S2. sides 0 and 2: %d sequents (%d provable, %d not), %d disagree' % (600, cnt[True], cnt[False], dis))
if dis: fail(2, 'disagree')
# S3, S8
cnt = {True: 0, False: 0}; dis = 0; gen_bad = 0
for t in range(600):
    G = build(rng)
    if t % 2 == 0 and not calc(G): gen_bad += 1
    if t % 2: G = flip_one(G, rng) or G
    G = disguise(G, rng)
    a = calc(G); b = mll_onesided([tr(F, s) for F, s in G], rng); c = fs(G); cnt[a] += 1
    if t % 100 == 99: print('   S3 progress', t + 1, flush=True)
    if not (a == b == c): dis += 1; line('   S3 disagreement: %s: %s %s %s' % ([(show(F), s) for F, s in G], a, b, c))
line('S3. all four sides with h and ~: %d sequents (%d provable, %d not), %d disagree (calculus, MLL on the translation, fourside.py)'
     % (600, cnt[True], cnt[False], dis))
if dis: fail(3, 'disagree')
# S4
def rand_formula(n):
    if n == 1: return at(rng.choice(ATOMS))
    k = rng.randint(1, n - 1); return C(rng.randrange(4), rand_formula(k), rand_formula(n - k))
def equiv(X, Y, s): return calc([(X, s), (Y, (s + 2) % 4)]) and calc([(Y, s), (X, (s + 2) % 4)])
cases = fails = 0
for t in range(100):
    A, B = rand_formula(rng.randint(1, 2)), rand_formula(rng.randint(1, 2))
    for s in range(4):
        for k in range(4):
            cases += 1; fails += not equiv(H(C(k, A, B)), C((k + 1) % 4, H(A), H(B)), s)
        k = rng.randrange(4); cases += 1; fails += not equiv(N(C(k, A, B)), C((k + 2) % 4, N(A), N(B)), s)
        cases += 1; fails += not equiv(H(H(A)), N(A), s)
line('S4. ring identities: %d cases, %d failures' % (cases, fails))
if fails: fail(4, 'ring')
# S5
def ent(A, B, mix=False): return calc([(B, 0), (A, 2)], mix) and calc([(B, 1), (A, 3)], mix)
O = 1
s5 = {'neither p(x)q |- p(.)q nor converse': not ent(C(T, p, q), C(O, p, q)) and not ent(C(O, p, q), C(T, p, q)),
      'with Mix only p(x)q |- p(.)q': ent(C(T, p, q), C(O, p, q), True) and not ent(C(O, p, q), C(T, p, q), True),
      'sides 0 and 2: equivalent': calc([(C(O, p, q), 0), (C(T, p, q), 2)]) and calc([(C(T, p, q), 0), (C(O, p, q), 2)]),
      'linear distributivity holds': ent(C(T, p, C(P, q, r)), C(P, C(T, p, q), r)),
      'its h-images in neither direction': not ent(H(C(T, p, C(P, q, r))), H(C(P, C(T, p, q), r))) and not ent(H(C(P, C(T, p, q), r)), H(C(T, p, C(P, q, r)))),
      '|- (p par ~p)@0 and |- h(p par ~p)@0': calc([(C(P, p, N(p)), 0)]) and calc([(H(C(P, p, N(p))), 0)]),
      'not |- hh(p par ~p)@0': not calc([(H(H(C(P, p, N(p)))), 0)])}
contra = bad = 0
for t in range(300):
    A, B = rand_formula(rng.randint(1, 3)), rand_formula(rng.randint(1, 3))
    if ent(A, B): contra += 1; bad += not ent(N(B), N(A))
s5['contraposition on %d entailing pairs' % contra] = (bad == 0 and contra > 0)
for k_, v in s5.items(): line('S5. %s: %s' % (k_, v))
if not all(s5.values()): fail(5, 'entailment')
# S6
cuts = fails = 0
while cuts < 550:
    G1 = build(rng, maxocc=6)
    A, i = rng.choice(G1)
    G2 = [(A, (i + 2) % 4), (A, i)]
    for _ in range(rng.randint(0, 2)):                       # grow the A@i end with a random derived sequent
        G3 = build(rng, maxocc=3); (B, j) = rng.choice(G3)
        X, xi = G2[-1]; s = xi
        ks = [k for k in range(4) if is_and(k, s)]
        rest3 = list(G3); rest3.remove((B, j))
        G2 = G2[:-1] + rest3 + [(C(rng.choice(ks), X, move(B, j, s)), s)]
    if not calc(G1) or not calc(G2): fail(6, 'a premise not derivable'); continue
    rest1 = list(G1); rest1.remove((A, i)); rest2 = G2[1:]
    if sum(occ(F) for F, s in rest1 + rest2) > 12: continue
    cuts += 1; fails += not calc(rest1 + rest2)
line('S6. cuts: %d, failures %d' % (cuts, fails))
if fails: fail(6, 'cut')
# S7
a, b = calc([(p, 0), (p, 0)]), mll((), (('lit', 'p', True), ('lit', 'p', True)))
line('S7. |- p@0, p@0 in the calculus: %s; |- p, p in MLL: %s' % (a, b))
if a or b: fail(7, 'quarter')
line('S8. sequents built as provable but not found derivable: %d of 300' % gen_bad)
if gen_bad: fail(8, 'generator')
line()
for k in range(1, 9): line('S%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'testing.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

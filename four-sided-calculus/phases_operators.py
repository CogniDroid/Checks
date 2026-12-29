# Refers to: Four-Sided Calculus: First Draft, section 6.4 ("Phases on links, tested") and section 6.6 ("A quarter
# link can carry an operator", "The operators are wires between half-slots", "The bad cut is the empty graph").
# Rebuilt on 29 Dec 2026: the original runners and random samples are lost; the counts of random sequents here are
# those of a new draw (seed 2026), not the document's 344 and 551. The 29,523 chains are every chain of 1 to 9 links,
# 3 + 3^2 + ... + 3^9, so that count is exact. Predictions are the document's statements, written before the run.
# Libraries: nets.py (weighted nets, chain weights), ../interaction-graphs/igraphs.py (execution of graphs).
#
# Predictions:
#  W1. First candidate, c1 = c3 = i, c2 = 1: weighted provability disagrees with MLL on some random sequents of sides
#      0 and 2 (the document: 6 of 344).
#  W2. With c3 = +-i c1 (four weightings), no random sequent disagrees with MLL (the document: 551, none disagree).
#  W3. The bad sequent |- p@0, p@0 weighs lambda^2 (c1^2 + c3^2) times a factor that is never zero: every coefficient
#      of its weight (chains of up to 8 links) is a multiple of c1^2 + c3^2, the lambda^2 one exactly that; so it
#      cancels exactly when c3 = +-i c1.
#  W4. With c3 = +-i c1, |- p@0, p@1 and |- p@3, p@0 both weigh something nonzero, while their cut, |- p@0, p@0,
#      weighs 0.
#  W5. On a compound formula A . B of two atoms, the quarter link |- (A . B)@i, (A . B)@(i+1) follows from quarter
#      links on its parts in 8 of the 16 cases (four connectives, four sides).
#  O1. U = [[0, 1], [0, 0]] and D = [[0, 0], [1, 0]]: U U = 0, D D = 0, U D + D U = 1.
#  O2. On all 29,523 chains of up to 9 links (each a plain link, a quarter link read up, or one read down), the
#      product of the operators equals the wiring traced on half-slots (plain: slot 1 to 1 and 2 to 2; up: slot 2 to
#      slot 1 of the next side; down: slot 1 to slot 2 of the side before), with no mismatch.
#  O3. The names p@0 = (a, b), p@1 = (b^, a), p@2 = (a^, b^), p@3 = (b, a^) are consistent: every wire of every
#      link on every side joins a half-atom to its dual; and h(x, y) = (y^, x) moves the names one side, twice it is
#      negation, four times the identity.
#  O4. The bad cut is the empty graph: cutting |- p@0, p@1 against |- p@3, p@0 on half-slots leaves no edge and
#      closes no cycle (measurement 0), for any nonzero weights on the links (25 random draws).
# Added later on 29 Dec 2026, predictions written before their first run:
#  O5. Section 6.6, "The tests": on sides 0 and 2 without h, the operator value of a sequent (the sum over its
#      correct nets of the tensor product of its chains' operator series, each chain of up to 4 links a product of
#      U, D and the identity in order) is nonzero exactly when an independent one-sided MLL prover finds a proof, on
#      the 600 random sequents of W1 and W2: none disagree (the document: 551, none disagree).
#  O6. Section 6.6, "Every derivation of the bad sequent is zero by itself": the chains of 1 to 9 links from a side
#      to itself number 7,376 ((3^k - 2 + (-1)^k)/4 of k links) and every one has operator 0; with the swap matrix
#      M = [[0, 1], [1, 0]] in place of U, some are not 0.
import os, sys, random, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'interaction-graphs'))
import nets
from igraphs import graph, execute, det_record
out = []; ok = {k: True for k in ('W1', 'W2', 'W3', 'W4', 'W5', 'O1', 'O2', 'O3', 'O4', 'O5', 'O6')}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL %s: %s' % (k, m))
    ok[k] = False
rng = random.Random(2026)
ONE, I_, MI = (1, 0), (0, 1), (0, -1)

def mll_provable(seq):
    return any(all((occ[b][3] - occ[a][3]) % 4 == 2 for a, b in P) for occ, P in nets.nets(seq))
def weighted(seq, polys): return not nets.piszero(nets.weight(seq, polys)[0])
def draw():
    while True:
        F = rng.randint(2, 4); seq = []
        for _ in range(F):
            seq.append((rng.choice('tp'), rng.choice('pqr'), rng.choice('pqr'), rng.choice((0, 2))))
        letters = [x for c, L, R, s in seq for x in (L, R)]
        if any(letters.count(x) % 2 for x in set(letters)): continue
        if sum(1 for c, L, R, s in seq if nets.KIND[c][s] == 'o') != 1: continue
        return seq
sample = [draw() for _ in range(600)]
prov = [mll_provable(s) for s in sample]
def disagreements(c1, c2, c3):
    polys = nets.chain_polys(c1, c2, c3); return sum(weighted(s, polys) != m for s, m in zip(sample, prov))
d1 = disagreements(I_, ONE, I_)
line('W1. c1 = c3 = i, c2 = 1: %d of %d random sequents (%d MLL-provable) disagree with MLL' % (d1, len(sample), sum(prov)))
if d1 == 0: fail('W1', 'no disagreement')
for c1, c2, c3 in [(ONE, ONE, I_), (ONE, ONE, MI), ((1, 1), (2, 0), (-1, 1)), ((2, 0), ONE, (0, -2))]:
    d = disagreements(c1, c2, c3)
    line('W2. c1 = %s, c2 = %s, c3 = %s: %d disagree' % (c1, c2, c3, d))
    if d: fail('W2', 'disagreement')

# W3: symbolic chain weights; polynomials in c1, c2, c3 as dicts {(e1, e2, e3): coeff}
def padd(P, Q):
    R = dict(P)
    for k, v in Q.items(): R[k] = R.get(k, 0) + v
    return {k: v for k, v in R.items() if v}
def pmul_mono(P, e):
    return {(a + e[0], b + e[1], c + e[2]): v for (a, b, c), v in P.items()}
S = [{r: ({(0, 0, 0): 1} if r == 0 else {}) for r in range(4)}]
for k in range(8):
    prev = S[-1]
    S.append({r: padd(padd(pmul_mono(prev[(r + 1) % 4], (1, 0, 0)), pmul_mono(prev[r], (0, 1, 0))), pmul_mono(prev[(r + 3) % 4], (0, 0, 1))) for r in range(4)})
def divide_by_sum(P):
    """Exact division of P by c1^2 + c3^2 (as polynomials); None if it does not divide."""
    P = dict(P); Q = {}
    while P:
        lead = max(P, key=lambda m: (m[0], m[2], m[1]))
        a, b, c = lead
        if a < 2: return None
        m = (a - 2, b, c); v = P[lead]; Q[m] = Q.get(m, 0) + v
        P = padd(P, {lead: -v, (a - 2, b, c + 2): -v})
    return Q
coeffs = [S[k][2] for k in range(1, 9)]       # chains from side 0 to side 0: residue Delta + 2 = 2
ok3 = coeffs[0] == {} and coeffs[1] == {(2, 0, 0): 1, (0, 0, 2): 1}
divs = [divide_by_sum(P) for P in coeffs[1:]]
ok3 = ok3 and all(q is not None for q in divs) and any(q for q in divs[1:])
line('W3. weight of |- p@0, p@0, lambda^1..lambda^8 coefficients: lambda^2 = %s; every coefficient a multiple of c1^2 + c3^2: %s'
     % (coeffs[1], all(q is not None for q in divs)))
if not ok3: fail('W3', 'factor')

# W4
for c1, c2, c3 in [(ONE, ONE, I_), (ONE, ONE, MI)]:
    polys = nets.chain_polys(c1, c2, c3)
    w01, w30, w00 = polys[1], polys[1], polys[0]          # p@0 to p@1, p@3 to p@0 (both one side on), p@0 to p@0
    line('W4. c3 = %s: |- p@0, p@1 weighs %s; |- p@3, p@0 weighs %s; their cut |- p@0, p@0 weighs %s'
         % (c3, w01, w30, w00))
    if nets.piszero(w01) or nets.piszero(w30) or not nets.piszero(w00): fail('W4', 'cut')

# W5
polys = nets.chain_polys(ONE, ONE, I_)
cnt = 0
for c in 'topq':
    for i in range(4):
        seq = [(c, 'p', 'q', i), (c, 'p', 'q', (i + 1) % 4)]
        cnt += any(True for _ in nets.nets(seq)) and weighted(seq, polys)
line('W5. quarter links on A . B that follow from quarter links on the parts: %d of 16' % cnt)
if cnt != 8: fail('W5', 'count')

# O1
U = np.array([[0, 1], [0, 0]]); D = np.array([[0, 0], [1, 0]]); E = np.eye(2, dtype=int)
o1 = (U @ U == 0).all() and (D @ D == 0).all() and (U @ D + D @ U == E).all()
line('O1. U U = 0, D D = 0, U D + D U = 1: %s' % o1)
if not o1: fail('O1', 'relations')
# O2: chains; a chain starts on side 0; links: 'plain' (two sides on), 'up' (one on), 'down' (one back)
STEP = {'plain': 2, 'up': 1, 'down': -1}
WIRE = {'plain': {1: 1, 2: 2}, 'up': {2: 1}, 'down': {1: 2}}        # slot on the near side -> slot on the far side
OP = {'plain': E, 'up': U, 'down': D}
chains = mism = 0
for n in range(1, 10):
    for ch in itertools.product(('plain', 'up', 'down'), repeat=n):
        chains += 1
        M = E
        for l in ch: M = OP[l] @ M
        traced = np.zeros((2, 2), dtype=int)
        for start in (1, 2):
            slot = start
            for l in ch:
                slot = WIRE[l].get(slot)
                if slot is None: break
            if slot is not None: traced[slot - 1, start - 1] = 1
        mism += not (M == traced).all()
line('O2. chains of 1 to 9 links: %d, mismatches between the operator product and the traced wires: %d' % (chains, mism))
if chains != 29523 or mism: fail('O2', 'chains')
# O3
NAMES = {0: ('a', 'b'), 1: ('b^', 'a'), 2: ('a^', 'b^'), 3: ('b', 'a^')}
def du(x): return x[:-1] if x.endswith('^') else x + '^'
good = True
for s in range(4):
    for l in ('plain', 'up', 'down'):
        t = (s + STEP[l]) % 4
        for a_, b_ in WIRE[l].items():
            if NAMES[t][b_ - 1] != du(NAMES[s][a_ - 1]): good = False
def hh(xy): return (du(xy[1]), xy[0])
moves = all(hh(NAMES[s]) == NAMES[(s + 1) % 4] for s in range(4))
neg = all(hh(hh(NAMES[s])) == (du(NAMES[s][0]), du(NAMES[s][1])) for s in range(4))
idn = all(hh(hh(hh(hh(NAMES[s])))) == NAMES[s] for s in range(4))
line('O3. every wire joins dual names: %s; h moves the names one side: %s; h twice is negation: %s; four times the identity: %s'
     % (good, moves, neg, idn))
if not (good and moves and neg and idn): fail('O3', 'names')
# O4: the bad cut, on half-slots; cut pairs slot k of p@1 with slot k of p@3 (names dual slot by slot)
good = 0
for t in range(25):
    w = [complex(*(rng.uniform(0.2, 1.5) * np.array([np.cos(th := rng.uniform(0, 6.3)), np.sin(th)]))) for _ in range(4)]
    F = graph([('A', 0, 1), ('A', 0, 2), 'c1', 'c2'], {(('A', 0, 2), 'c1'): w[0], ('c1', ('A', 0, 2)): w[1]})     # |- p@0, p@1: slot 2 of side 0 to slot 1 of side 1
    G = graph(['c1', 'c2', ('B', 0, 1), ('B', 0, 2)], {('c2', ('B', 0, 1)): w[2], (('B', 0, 1), 'c2'): w[3]})     # |- p@3, p@0: slot 2 of side 3 to slot 1 of side 0
    R = execute(F, G)
    good += (not R[1]) and abs(det_record(F, G) - 1) < 1e-12
line('O4. the bad cut: no edge left and nothing closed, in %d of 25 weightings' % good)
if good != 25: fail('O4', 'cut')

# O5: operator values on sides 0 and 2, against an independent one-sided MLL prover
from functools import lru_cache
Z2 = np.zeros((2, 2), dtype=int)
def op_series(Uop, K=4):
    S = [{r: (E.copy() if r == 0 else Z2.copy()) for r in range(4)}]
    for k in range(K):                       # a new link acts after the chain so far; up adds 3 to the residue, down 1
        prev = S[-1]
        S.append({r: Uop @ prev[(r + 1) % 4] + E @ prev[r] + D @ prev[(r + 3) % 4] for r in range(4)})
    return {d: [Z2] + [S[k][(d + 2) % 4] for k in range(1, K + 1)] for d in range(4)}
def kmul(P, Q):
    R = [None] * (len(P) + len(Q) - 1)
    for i, a in enumerate(P):
        for j, b in enumerate(Q):
            t = np.kron(a, b); R[i + j] = t if R[i + j] is None else R[i + j] + t
    return R
def op_value(seq, ser):
    # pairs taken in order of their first occurrence; every entry is >= 0, so whether the sum is 0 does not
    # depend on the order of the tensor factors
    total = None
    for occ, P in nets.nets(seq):
        w = [np.ones((1, 1), dtype=int)]
        for a, b in sorted(P): w = kmul(w, ser[(occ[b][3] - occ[a][3]) % 4])
        total = w if total is None else [x + y for x, y in zip(total, w)]
    return total is not None and any(x.any() for x in total)
def tr6(c, L, R, s):
    return ('t' if nets.KIND[c][s] == 'a' else 'p', ('at', L, s == 0), ('at', R, s == 0))
@lru_cache(maxsize=None)
def mll1(G):
    if len(G) == 2 and all(F[0] == 'at' for F in G): return G[0][1] == G[1][1] and G[0][2] != G[1][2]
    for i, F in enumerate(G):
        rest = G[:i] + G[i + 1:]
        if F[0] == 'p' and mll1(tuple(sorted(rest + (F[1], F[2])))): return True
        if F[0] == 't':
            for mask in range(1 << len(rest)):
                A = tuple(x for j, x in enumerate(rest) if mask >> j & 1); B = tuple(x for j, x in enumerate(rest) if not mask >> j & 1)
                if mll1(tuple(sorted(A + (F[1],)))) and mll1(tuple(sorted(B + (F[2],)))): return True
    return False
ser = op_series(U)
vals = [op_value(sq, ser) for sq in sample]
mp = [mll1(tuple(sorted(tr6(*f) for f in sq))) for sq in sample]
d5 = sum(v != m for v, m in zip(vals, mp))
line('O5. sides 0 and 2, operator values against a one-sided MLL prover: %d sequents (%d provable), %d disagree; '
     'the prover agrees with the net test on %d of %d' % (len(sample), sum(mp), d5, sum(m == p for m, p in zip(mp, prov)), len(sample)))
if d5: fail('O5', 'disagreement')
# O6: chains from a side to itself (residue 2), with U and with the swap matrix in place of U
MSW = np.array([[0, 1], [1, 0]])
def same_side(Uop):
    n = z = 0
    for k in range(1, 10):
        for ch in itertools.product(('plain', 'up', 'down'), repeat=k):
            if sum({'plain': 0, 'up': 3, 'down': 1}[l] for l in ch) % 4 != 2: continue
            n += 1; M = E
            for l in ch: M = {'plain': E, 'up': Uop, 'down': D}[l] @ M
            z += not M.any()
    return n, z
n0, z0 = same_side(U); nM, zM = same_side(MSW)
line('O6. chains of 1 to 9 links from a side to itself: %d, with operator 0: %d; with the swap matrix in place of U: %d of %d are 0'
     % (n0, z0, zM, nM))
if not (n0 == 7376 and z0 == n0 and zM < nM): fail('O6', 'same-side chains')

line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'phases_operators.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

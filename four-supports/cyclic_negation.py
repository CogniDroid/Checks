# Refers to: Self-Duality and Half-Duality, section 9 ("With single-support data ... h has the shape of the cyclic
# negation of Grigoriev and Zaitsev. Data spread over several supports is Open") and section 21 ("How do the
# connectives and h act on data spread over several supports?").
# Written on 29 Dec 2026. Predictions written here before the first run; the exact form is mine.
#
# The model (sections 8 and 9): data are 4-tuples of bits on s_0..s_3; h moves every support one place back,
# (h x)_i = x_(i+1); a connective of the model applies a rule on each support; A |- B keeps s_0.
# Grigoriev and Zaitsev (EPTCS 358, 2022, Definitions 2.1 and 2.2, Figure 1): four values T, TU, F, FU; the cyclic
# negation T -> TU -> F -> FU -> T; conjunction and disjunction are meet and join in 4Q (T on top, F at the bottom,
# TU and FU between, unordered) or in 4LQ (the chain T > TU > F > FU); designated values T and TU.
# Exact form: on a 4-cycle of h, read its four data as T, TU, F, FU so that h is the cyclic negation (four ways
# for each cycle, by where T goes); ask whether a connective on the cycle is their meet or join.
#
# Predictions:
#  G1. The orbits of h on the 16 data have sizes 1, 1, 2, 4, 4, 4: nothing and everywhere fixed; the two alternating
#      data (1, 0, 1, 0) and (0, 1, 0, 1), the swapped self-duals, swapped; and three 4-cycles, data on one support,
#      on two neighbouring supports, on three supports. On each 4-cycle h has the shape of the cyclic negation.
#  G2. No connective that applies one rule of two bits on each support (all 16^4 = 65,536, the model's 16 included)
#      is, on any 4-cycle and under any of the four readings, the meet or the join of 4Q or of 4LQ.
#  G3. Keeping s_0 designates 1, 2 and 3 of the four data of the three 4-cycles; on the cycle of two neighbouring
#      supports the two are one step of h apart, (1, 1, 0, 0) -> (1, 0, 0, 1), as T -> TU: the designation of
#      Grigoriev and Zaitsev fits only data on two neighbouring supports.
# First run (29 Dec 2026): G1 and G3 held; G2 failed. On the cycle of two neighbouring supports, under each of the
# four readings, a rule on each support gives the meet and the join of 4Q (none for 4LQ, none on the other cycles).
# Checked by hand before anything else: reading (1, 1, 0, 0) as T, the meet is "and" on s_0 and s_1 and "or" on s_2
# and s_3, which is ⊗; so the script was right and the prediction wrong. G1-G3 are left as written. Added after that
# run, as a follow-up (not a prediction made in advance):
#  G4. Reading (1, 1, 0, 0) as T (so TU = (1, 0, 0, 1), F = (0, 0, 1, 1), FU = (0, 1, 1, 0)): ⊗ is the meet and ⅋ the
#      join of 4Q, h is the cyclic negation, and keeping s_0 designates exactly T and TU; the other three readings
#      give the same with the rules turned by h (⊙ and ⊙', ⅋ and ⊗, ⊙' and ⊙). So the matrix of Grigoriev and
#      Zaitsev's CNL is the four-support model on data on two neighbouring supports, with ⊗, ⅋ and h; and the two
#      middles ⊙ and ⊙' do not keep that set.
# Second run: G4 held except its last clause: ⊙ and ⊙' keep the set too, each the meet or the join for a reading
# turned by h ((1, 0, 0, 1) as T: meet ⊙, join ⊙'). That clause was mine and wrong; G4 is left as written. Added
# after that run (a check of a consequence, not a prediction made in advance):
#  G5. Atoms valued only in that cycle give a stronger logic than the model with all 16 data: p ⊗ ∼p |- q holds on
#      the cycle (∼ = h h; s_0 and s_2 never hold together there) and fails with all 16 data.
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in ('G1', 'G2', 'G3', 'G4', 'G5')}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL %s: %s' % (k, m))
    ok[k] = False
V = list(itertools.product((0, 1), repeat=4))
def h(x): return tuple(x[(i + 1) % 4] for i in range(4))
orbits = []; seen = set()
for x in V:
    if x in seen: continue
    o = [x]
    while h(o[-1]) != x: o.append(h(o[-1]))
    orbits.append(o); seen |= set(o)
sizes = sorted(len(o) for o in orbits)
line('G1. orbit sizes %s; orbits %s' % (sizes, [[''.join(map(str, y)) for y in o] for o in orbits]))
if sizes != [1, 1, 2, 4, 4, 4]: fail('G1', 'sizes')
two = [o for o in orbits if len(o) == 2]
if not two or set(two[0]) != {(1, 0, 1, 0), (0, 1, 0, 1)}: fail('G1', 'the 2-cycle')
cycles = [o for o in orbits if len(o) == 4]
CYC = ['T', 'TU', 'F', 'FU']                        # the cyclic negation T -> TU -> F -> FU -> T
ORD4Q = {('T', 'T'), ('TU', 'TU'), ('FU', 'FU'), ('F', 'F'), ('TU', 'T'), ('FU', 'T'), ('F', 'T'), ('F', 'TU'), ('F', 'FU')}   # (x, y): x <= y
CHAIN = ['FU', 'F', 'TU', 'T']
ORD4LQ = {(a, b) for i, a in enumerate(CHAIN) for b in CHAIN[i:]}
def meetjoin(order):
    vals = CYC
    def meet(a, b): return [c for c in vals if (c, a) in order and (c, b) in order and all((d, c) in order for d in vals if (d, a) in order and (d, b) in order)][0]
    def join(a, b): return [c for c in vals if (a, c) in order and (b, c) in order and all((c, d) in order for d in vals if (a, d) in order and (b, d) in order)][0]
    return meet, join
OPS = {}
for nm, order in (('4Q', ORD4Q), ('4LQ', ORD4LQ)):
    m, j = meetjoin(order); OPS[nm + ' meet'] = m; OPS[nm + ' join'] = j
FUNS = list(itertools.product((0, 1), repeat=4))      # a rule of two bits: f(p, q) = bits[2p + q]
hits = []
for ci, cyc in enumerate(cycles):
    for start in range(4):
        phi = {cyc[(start + k) % 4]: CYC[k] for k in range(4)}      # h(cyc[k]) = cyc[k+1], so phi(h x) = ~phi(x)
        inv = {v: k for k, v in phi.items()}
        for opname, op in OPS.items():
            # the required output on each support for each pair; check whether some rule per support gives it
            need = [dict() for _ in range(4)]; possible = True
            for x in cyc:
                for y in cyc:
                    z = inv[op(phi[x], phi[y])]
                    for i in range(4):
                        key = (x[i], y[i])
                        if need[i].get(key, z[i]) != z[i]: possible = False
                        need[i][key] = z[i]
            if possible: hits.append((ci, start, opname))
line('G2. (cycle, reading, operation) realised by a rule on each support: %s' % hits)
if hits: fail('G2', 'found')
for o in cycles:
    d = [x for x in o if x[0] == 1]
    line('G3. cycle %s: keeping s_0 designates %s' % ([''.join(map(str, y)) for y in o], [''.join(map(str, y)) for y in d]))
twoc = [o for o in cycles if sum(o[0]) == 2][0]
d = [x for x in twoc if x[0] == 1]
if not (len(d) == 2 and (h(d[0]) == d[1] or h(d[1]) == d[0])): fail('G3', 'two neighbouring supports')
if sorted(len([x for x in o if x[0] == 1]) for o in cycles) != [1, 2, 3]: fail('G3', 'counts')
if not (h((1, 1, 0, 0)) == (1, 0, 0, 1)): fail('G3', 'step')
# G4
AND, OR = 'and', 'or'
def conn(rule): return lambda x, y: tuple((p & q) if r == AND else (p | q) for r, p, q in zip(rule, x, y))
RULES = {'⊗': (AND, AND, OR, OR), '⊙': (AND, OR, OR, AND), '⅋': (OR, OR, AND, AND), "⊙'": (OR, AND, AND, OR)}
cyc = [(1, 1, 0, 0)]
while h(cyc[-1]) != cyc[0]: cyc.append(h(cyc[-1]))
res4 = []
for start in range(4):
    phi = {cyc[(start + k) % 4]: CYC[k] for k in range(4)}; inv = {v: k for k, v in phi.items()}
    m, j = OPS['4Q meet'], OPS['4Q join']
    mr = [n for n, r in RULES.items() if all(conn(r)(x, y) == inv[m(phi[x], phi[y])] for x in cyc for y in cyc)]
    jr = [n for n, r in RULES.items() if all(conn(r)(x, y) == inv[j(phi[x], phi[y])] for x in cyc for y in cyc)]
    des = sorted(phi[x] for x in cyc if x[0] == 1)
    res4.append((''.join(map(str, inv['T'])), mr, jr, des))
closed = {n: all(conn(r)(x, y) in cyc for x in cyc for y in cyc) for n, r in RULES.items()}
line('G4. readings (T, meet, join, designated by keeping s_0): %s; closed on the cycle: %s' % (res4, closed))
if not (res4[0] == ('1100', ['⊗'], ['⅋'], ['T', 'TU']) and closed['⊗'] and closed['⅋'] and not closed['⊙'] and not closed["⊙'"]): fail('G4', 'follow-up')
# G5
TENS = conn(RULES['⊗'])
def efq(dom): return all((not TENS(p, h(h(p)))[0]) or q[0] for p in dom for q in dom)
e_cyc, e_all = efq(cyc), efq(V)
line('G5. p ⊗ ∼p |- q: on the cycle %s; with all 16 data %s' % (e_cyc, e_all))
if not (e_cyc and not e_all): fail('G5', 'logics')
line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'cyclic_negation.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

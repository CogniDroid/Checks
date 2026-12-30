# Refers to: Self-Duality and Half-Duality, section 18, "Who makes the choice" (proposed; my reading of 30 Dec:
# a contract under the dot is consensual when h(plus) makes the choice, under the primed dot when h(with) does,
# "or the other way around?").
# The torus of sections 18 and 19, rebuilt from section 19's table "Every cell, in two tables": each of the eight
# ring cells has an operator state (its rule on two supports) and a data position; h, k, negation, V and P as in
# the table. ('+-' is the operator state of the dot, read off the table's sign column.)
# Exact form (Claude's): two pairings of the contract middles with the additive middles that choose:
#   first version   dot ~ h(plus), primed dot ~ h(with)          (the move V)
#   other way round dot ~ h(with), primed dot ~ h(plus)          (the move P)
# Predictions, written before the run:
#  G1. In the first version chooser and contract share their data and have opposite operator states; in the other
#      way round they share the operator state and hold different data (the other party's).
#  G2. In the first version chooser and contract come from the same whole position: h^-1 of the contract equals
#      k^-1 of the chooser (the dot and h(plus) both from the tensor, as in section 12's "lived moment"; the primed
#      dot and h(with) both from the par). In the other way round they come from dual whole positions.
#  G3. One half-step back and one on, the first version gives pairs of the same Andreoli polarity (tensor with plus,
#      par with with), the other way round pairs of opposite polarity (tensor with with, par with plus).
#  G4. Both pairings are kept by negation (the pairing of the dot carried to that of the primed dot), and V and P
#      commute with h, k and negation on the eight cells: neither pairing is ruled out by symmetry alone.
# Outcome (first run): G1 to G4 held.
# Writes results/choice_pairing.txt. Seconds.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in range(1, 5)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL G%d: %s' % (k, m))
# cell: (operator state, data, family)  -- section 19's first table
CELL = {'t': ('++', 'A+', 'M'), 'dot': ('+-', 'A-', 'M'), 'p': ('--', '~A-', 'M'), 'dot2': ('-+', '~A+', 'M'),
        'plus': ('--', 'A+', 'A'), 'hplus': ('-+', 'A-', 'A'), 'with': ('++', '~A-', 'A'), 'hwith': ('+-', '~A+', 'A')}
# moves -- section 19's second table
H = {'t': 'dot', 'dot': 'p', 'p': 'dot2', 'dot2': 't', 'plus': 'hplus', 'hplus': 'with', 'with': 'hwith', 'hwith': 'plus'}
K = {'t': 'hplus', 'dot': 'with', 'p': 'hwith', 'dot2': 'plus', 'plus': 'dot', 'hplus': 'p', 'with': 'dot2', 'hwith': 't'}
NEG = {'t': 'p', 'dot': 'dot2', 'p': 't', 'dot2': 'dot', 'plus': 'with', 'hplus': 'hwith', 'with': 'plus',
       'hwith': 'hplus'}
V = {'t': 'plus', 'dot': 'hplus', 'p': 'with', 'dot2': 'hwith', 'plus': 't', 'hplus': 'dot', 'with': 'p', 'hwith': 'dot2'}
P = {'t': 'with', 'dot': 'hwith', 'p': 'plus', 'dot2': 'hplus', 'plus': 'p', 'hplus': 'dot2', 'with': 't',
     'hwith': 'dot'}
POL = {'t': '+', 'plus': '+', 'p': '-', 'with': '-'}     # Andreoli: tensor, plus positive; par, with negative
inv = lambda m: {v: k for k, v in m.items()}
Hi, Ki = inv(H), inv(K)
# sanity: h^2 = k^2 = negation, as section 18 states
if any(H[H[c]] != NEG[c] or K[K[c]] != NEG[c] for c in CELL): fail(4, 'h^2 or k^2 is not negation')
pairings = {'first version': {'dot': 'hplus', 'dot2': 'hwith'}, 'other way round': {'dot': 'hwith', 'dot2': 'hplus'}}
for name, pr in pairings.items():
    line('%s:' % name)
    for m, c in pr.items():
        same_data = CELL[m][1] == CELL[c][1]; same_op = CELL[m][0] == CELL[c][0]
        whole_m, whole_c = Hi[m], Ki[c]
        back = (Hi[m], Hi[c]); on = (H[m], H[c])
        line('    %s chosen by %s: same data %s, same operator %s; from %s and %s; back %s, on %s'
             % (m, c, same_data, same_op, whole_m, whole_c, back, on))
        if name == 'first version':
            if not (same_data and not same_op): fail(1, m)
            if whole_m != whole_c: fail(2, m)
            if POL[back[0]] != POL[back[1]] or POL[on[0]] != POL[on[1]]: fail(3, m)
        else:
            if not (same_op and not same_data): fail(1, m)
            if NEG[whole_m] != whole_c: fail(2, m)
            if POL[back[0]] == POL[back[1]] or POL[on[0]] == POL[on[1]]: fail(3, m)
    if NEG[pr['dot']] != pr['dot2']: fail(4, '%s not kept by negation' % name)
for Mv, nm in ((V, 'V'), (P, 'P')):
    for X, xn in ((H, 'h'), (K, 'k'), (NEG, 'negation')):
        if any(Mv[X[c]] != X[Mv[c]] for c in CELL): line('    %s does not commute with %s' % (nm, xn)); fail(4, nm + xn)
line()
for k in sorted(ok): line('G%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'choice_pairing.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: Before and Together: Execution Order in Stellar Resolution, section 6.
# Dries's question (29 Dec 2026), the other way round: can a hyperbolic structure be so strong that a sphere
# cannot meet itself? Exact form (Claude's): a sphere is a closing structure; it is open while it still has a
# free ray, closed when it has none. Branching on the open ray, with nothing to cap it, keeps every extension
# open. Eng's reading (../engine/eng_exec.py; a result needs a saturated diagram) and Girard's (trees,
# kept when complete; helpers of ../constellations/formed_matter.py).
# Predictions, written before the run (b = the largest number of stars allowed):
#  G1. An open sphere alone, S = {[+p(0), +q(0)], [-p(X), out(X)]}: in Eng's reading, for b = 2 to 6, one
#      result, [+q(0), out(0)], and the run is not cut.
#  G2. Branching on its open ray, H = [-q(X), +q(l(X)), +q(r(X))], no cap: for b = 2 to 6 the result is empty
#      and the run is cut: the diagram through the open ray can always be extended, so it is never saturated.
#  G3. With a cap K = [-q(Y), ok] as well: up to 6 stars, [out(0), ok] (S and one cap) and [out(0), ok, ok]
#      (one branching, two caps), once each, and cut.
#  G4. A closed sphere stays closed: S' = {[+p(0)], [-p(X), out(X)]} with branching on the same colour,
#      H' = [-p(X), +p(l(X)), +p(r(X))]: out(0) is still a result, once. Up to 6 stars, Eng's reading gives
#      out(0), [out(l(0)), out(r(0))] and the two results of two branchings, once each, and cut; Girard's
#      reading gives complete trees 1, 1, 2 at sizes 2, 4, 6, out(0) among them.
# Writes results/hyperbolic_pull.txt. A few minutes.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
fm = {'__file__': os.path.join(HERE, '..', 'constellations', 'formed_matter.py'), '__name__': 'lib'}
src = open(fm['__file__']).read(); exec(src[:src.index('# F1\n')], fm)
execute, girard, R, cs = fm['execute'], fm['girard'], fm['R'], fm['canon_star']
out = []; ok = {k: True for k in ('G1', 'G2', 'G3', 'G4')}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL %s: %s' % (k, m))
z = ('0',); l_ = lambda t: ('l', t); r_ = lambda t: ('r', t)
o = lambda t: R(None, 'out', t)
S = [[R('+', 'p', z), R('+', 'q', z)], [R('-', 'p', 'X'), o('X')]]
H = [R('-', 'q', 'X'), R('+', 'q', l_('X')), R('+', 'q', r_('X'))]
K = [R('-', 'q', 'Y'), R(None, 'ok')]
for b in range(2, 7):
    res, t = execute(S, b); line('G1 b = %d: %s, cut %s' % (b, res, t))
    if res != {cs([R('+', 'q', z), o(z)]): 1} or t: fail('G1', 'b = %d' % b)
for b in range(2, 7):
    res, t = execute(S + [H], b); line('G2 b = %d: %s, cut %s' % (b, res, t))
    if res or not t: fail('G2', 'b = %d' % b)
res, t = execute(S + [H, K], 6); line('G3 up to 6: %s, cut %s' % (res, t))
ok1 = R(None, 'ok')
if res != {cs([o(z), ok1]): 1, cs([o(z), ok1, ok1]): 1} or not t: fail('G3', 'results')
S2 = [[R('+', 'p', z)], [R('-', 'p', 'X'), o('X')]]; H2 = [R('-', 'p', 'X'), R('+', 'p', l_('X')), R('+', 'p', r_('X'))]
want = {2: [cs([o(z)])], 4: [cs([o(l_(z)), o(r_(z))])],
        6: sorted([cs([o(l_(l_(z))), o(r_(l_(z))), o(r_(z))]), cs([o(l_(z)), o(l_(r_(z))), o(r_(r_(z)))])])}
res, t = execute(S2 + [H2], 6); line('G4 Eng up to 6: %s, cut %s' % (res, t))
if res != {x: 1 for v in want.values() for x in v} or not t: fail('G4', 'Eng')
c, cp = girard(S2 + [H2], 6, {'p'})
line('G4 Girard: complete by size %s' % {n: sorted(v) for n, v in sorted(cp.items())})
if {n: sorted(v) for n, v in cp.items()} != want: fail('G4', 'Girard')
line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'hyperbolic_pull.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

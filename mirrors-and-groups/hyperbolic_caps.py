# Refers to: Before and Together: Execution Order in Stellar Resolution, section 6; Self-Duality and
# Half-Duality, section 21, "Curvature as polarity".
# Dries's question (29 Dec 2026): can a hyperbolic structure meet itself when a sphere in between is strong
# enough to pull on every expanding branch? Exact form (Claude's): a branching star (one ray in, two out)
# is hyperbolic; a closing star, a cap, is spherical. Does a cap close every branch, and can data carried
# into every branch bound the branching? Girard's reading (trees, b active, kept when complete) with the
# helpers of ../constellations/formed_matter.py; Eng's reading with ../engine/eng_exec.py.
# Predictions, written before the run (sizes count stars):
#  H1. Branching without a cap, R = [+b(0)], B = [-b(X), +b(l(X)), +b(r(X))]: correct trees by size
#      1 to 6 are 2, 3, 7, 19, 56, 174 (binary trees of B's, Catalan(n), plus those under R,
#      Catalan(n - 1)); none is complete. Eng's reading: cut at every bound 2 to 5, result empty.
#  H2. With a cap C = [-b(Y), out(Y)]: complete trees only at even sizes, 1, 1, 2 at sizes 2, 4, 6
#      (every open branch capped: Catalan(m) trees for m branching stars, size 2m + 2), giving
#      [out(0)]; [out(l(0)), out(r(0))]; and the two trees of two branchings. Eng's reading up to 6 stars:
#      the same four results, once each, and cut.
#  H3. A counter carried into every branch, R = [+b(s(0))], B = [-b(s(X)), +b(X), +b(X)], C = [-b(0), ok]:
#      exactly one complete tree up to size 7, at size 4 (R, B and two caps), giving [ok, ok]. Eng's
#      reading up to 7 stars: [ok, ok] once, and cut. The correct trees still never run out: their number
#      grows strictly from size 2 to 7 (trees of B's alone, with no R to fix the counter).
# Writes results/hyperbolic_caps.txt. About a minute.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
fm = {'__file__': os.path.join(HERE, '..', 'constellations', 'formed_matter.py'), '__name__': 'lib'}
src = open(fm['__file__']).read(); exec(src[:src.index('# F1\n')], fm)
execute, girard, R, canon_star = fm['execute'], fm['girard'], fm['R'], fm['canon_star']
out = []; ok = {k: True for k in ('H1', 'H2', 'H3')}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL %s: %s' % (k, m))
zero = ('0',); l_ = lambda t: ('l', t); r_ = lambda t: ('r', t); s_ = lambda t: ('s', t)
OUT = lambda *ts: canon_star([R(None, 'out', t) for t in ts])
# H1
Rt = [R('+', 'b', zero)]; B = [R('-', 'b', 'X'), R('+', 'b', l_('X')), R('+', 'b', r_('X'))]
c, cp = girard([Rt, B], 6, {'b'})
line('H1: Girard, correct trees by size %s, complete %s' % (dict(sorted(c.items())), cp))
if c != {1: 2, 2: 3, 3: 7, 4: 19, 5: 56, 6: 174} or cp: fail('H1', 'Girard')
for b in range(2, 6):
    res, t = execute([Rt, B], b); line('H1: Eng, bound %d: result %s, cut %s' % (b, res, t))
    if res or not t: fail('H1', 'Eng %d' % b)
# H2
C = [R('-', 'b', 'Y'), R(None, 'out', 'Y')]
c, cp = girard([Rt, B, C], 6, {'b'})
line('H2: Girard, complete by size %s' % {n: len(v) for n, v in sorted(cp.items())})
for n, v in sorted(cp.items()): line('    size %d: %s' % (n, v))
want = {2: [OUT(zero)], 4: [OUT(l_(zero), r_(zero))],
        6: sorted([OUT(l_(l_(zero)), r_(l_(zero)), r_(zero)), OUT(l_(zero), l_(r_(zero)), r_(r_(zero)))])}
if {n: sorted(v) for n, v in cp.items()} != want: fail('H2', 'Girard')
res, t = execute([Rt, B, C], 6); line('H2: Eng up to 6: %s, cut %s' % (res, t))
if res != {x: 1 for v in want.values() for x in v} or not t: fail('H2', 'Eng')
# H3
R3 = [R('+', 'b', s_(zero))]; B3 = [R('-', 'b', s_('X')), R('+', 'b', 'X'), R('+', 'b', 'X')]; C3 = [R('-', 'b', zero), R(None, 'ok')]
c, cp = girard([R3, B3, C3], 7, {'b'})
line('H3: Girard, correct trees by size %s; complete %s' % (dict(sorted(c.items())), cp))
okk = canon_star([R(None, 'ok'), R(None, 'ok')])
if cp != {4: [okk]}: fail('H3', 'complete')
if not all(c.get(n + 1, 0) > c.get(n, 0) for n in range(2, 7)): fail('H3', 'correct trees do not grow strictly')
res, t = execute([R3, B3, C3], 7); line('H3: Eng up to 7: %s, cut %s' % (res, t))
if res != {okk: 1} or not t: fail('H3', 'Eng')
line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'hyperbolic_caps.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

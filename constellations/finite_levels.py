# Refers to: Before and Together: Execution Order in Stellar Resolution, section 2, "Girard's reading",
# "What has to be finite".
# Three things can be finite or not: the stars, the correct diagrams, the normal form. The stars are
# finite by definition; strong normalisation asks for finitely many correct diagrams, which (a finite
# constellation having finitely many diagrams of each size) is a size beyond which no diagram is correct;
# the normal form can be finite even when that fails. Girard's reading: trees, links only between active
# rays, a diagram kept when correct and complete (no free active ray). Eng's reading: engine/eng_exec.py.
# Predictions, written before the run:
#  E1. C1 = {[+p(0)], [-p(X), +p(s(X))]}: in Girard's reading (p active), exactly 2 correct trees of each
#      size 1 to 7 (a chain of the second star, with or without [+p(0)] at its start) and none complete:
#      the correct diagrams never run out, the normal form is empty. In Eng's reading, cut at every size
#      bound 2 to 6, result empty.
#  E2. C2 = C1 with [-p(X), out(X)] added: in Girard's reading exactly one complete tree of each size 2 to 7,
#      giving out(0), out(s(0)), ..., out(s^5(0)): the normal form grows without end. In Eng's reading, all
#      at once up to b stars (b = 3 to 6), the results out(s^k(0)) for k = 0 to b - 2, each once, and cut.
#  E3. Control, strongly normalising: C3 = {[+p(0)], [-p(X), out(X)]}: in Girard's reading correct trees
#      by size {1: 2, 2: 1} and none larger, even with room for 7; the one complete tree gives out(0). In
#      Eng's reading the result is out(0), once, and the run is not cut.
# Writes results/finite_levels.txt. Seconds.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
fm = {'__file__': os.path.join(HERE, 'formed_matter.py'), '__name__': 'lib'}
src = open(fm['__file__']).read()
exec(src[:src.index('# F1\n')], fm)                      # the helpers only: execute, girard, R, canon_star
execute, girard, R, canon_star = fm['execute'], fm['girard'], fm['R'], fm['canon_star']
out = []; ok = {k: True for k in (1, 2, 3)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL E%d: %s' % (k, m))
zero = ('0',)
def s_(t, n=1):
    for _ in range(n): t = ('s', t)
    return t
OUT = lambda t: canon_star([R(None, 'out', t)])
S0 = [R('+', 'p', zero)]; B = [R('-', 'p', 'X'), R('+', 'p', s_('X'))]; T = [R('-', 'p', 'X'), R(None, 'out', 'X')]
# E1
c, cp = girard([S0, B], 7, {'p'})
line('E1: Girard, correct trees by size %s, complete %s' % (dict(sorted(c.items())), cp))
if c != {n: 2 for n in range(1, 8)} or cp: fail(1, 'Girard')
for b in range(2, 7):
    res, t = execute([S0, B], b); line('E1: Eng, bound %d: result %s, cut %s' % (b, res, t))
    if res or not t: fail(1, 'Eng bound %d' % b)
# E2
c, cp = girard([S0, B, T], 7, {'p'})
line('E2: Girard, correct trees by size %s; complete by size %s' % (dict(sorted(c.items())), dict(sorted(cp.items()))))
if cp != {n: [OUT(s_(zero, n - 2))] for n in range(2, 8)}: fail(2, 'Girard')
for b in range(3, 7):
    res, t = execute([S0, B, T], b); line('E2: Eng, bound %d: result %s, cut %s' % (b, res, t))
    if res != {OUT(s_(zero, k)): 1 for k in range(b - 1)} or not t: fail(2, 'Eng bound %d' % b)
# E3
c, cp = girard([S0, T], 7, {'p'}); res, t = execute([S0, T], 7)
line('E3: Girard, correct trees by size %s, complete %s; Eng %s, cut %s' % (c, cp, res, t))
if c != {1: 2, 2: 1} or cp != {2: [OUT(zero)]} or res != {OUT(zero): 1} or t: fail(3, 'control')
line()
for k in (1, 2, 3): line('E%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'finite_levels.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

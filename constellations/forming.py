# Refers to: Finite and Infinite: Rules, Games and the Self, section 2 ("Forming and dissolving, tested" and its
# table).
# Rebuilt on 29 Dec 2026: the original random examples are lost. The document says the counts said little and that
# each conclusion is known by example; here each is shown on one small example of my choice, under Eng's definition
# (engine/eng_exec.py, diagrams up to six occurrences). Forming = the two parts interact first, Ex(Ex(A + B) + T);
# dissolving = two stars replaced by their shared pattern (their anti-unification). Predictions written before the run.
#
# Predictions:
#  D1. Each boundary belongs to just two parts (A = [-in(X), +m(X)], B = [-m(X), +o(X)], the test T = [+in(a)] +
#      [-o(Y), r(Y)]): forming adds nothing a test can see, Ex(Ex(A + B) + T) = Ex(A + B + T) = [r(a)].
#  D2. A boundary shared with the test (A = [+p(X), x(X)], B = [-p(c)], T = [-p(d)]): forming changes the result:
#      together, [x(c)] and [x(d)]; formed first, [x(c)] and the test's [-p(d)] left unmet.
#  D3. Dissolving into the shared pattern is a real change: [+p(a), u] and [+p(b), u] become [+p(X), u], which meets
#      the test [-p(c), ok] where neither instance did; and the pattern meets whatever an instance meets ([-p(a), ok]).
#  Not rebuilt: "Even then, forming can change the timing of the joins". Eng's execution has no time (a result is a
#  set of diagrams), so the timing of joins has no exact form here.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, '..', 'engine', 'eng_exec.py')).read())
out = []; ok = {k: True for k in range(1, 4)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL D%d: %s' % (k, m))
def r(p, f, *args): return (p, (f,) + args)
def EX(PHI):
    res, trunc = execute(PHI, 6)
    if trunc: raise RuntimeError('cut at the size limit')
    return sorted(res)
def stars(res): return as_constellation(res)
def show(res): return ['[%s]' % ' '.join(c) for c in res]
a, c, d, b = ('a',), ('c',), ('d',), ('b',)
A = [r('-', 'in', 'X'), r('+', 'm', 'X')]; B = [r('-', 'm', 'X'), r('+', 'o', 'X')]
T = [[r('+', 'in', a)], [r('-', 'o', 'Y'), r(None, 'r', 'Y')]]
joint = EX([A, B] + T); formed = EX(stars(EX([A, B])) + T)
line('D1. together %s; formed first %s' % (show(joint), show(formed)))
if joint != formed or joint != [canon_star([r(None, 'r', a)])]: fail(1, 'two parts')
A = [r('+', 'p', 'X'), r(None, 'x', 'X')]; B = [r('-', 'p', c)]; T = [[r('-', 'p', d)]]
joint = EX([A, B] + T); formed = EX(stars(EX([A, B])) + T)
line('D2. together %s; formed first %s' % (show(joint), show(formed)))
if joint != sorted([canon_star([r(None, 'x', c)]), canon_star([r(None, 'x', d)])]) or \
   formed != sorted([canon_star([r(None, 'x', c)]), canon_star([r('-', 'p', d)])]): fail(2, 'shared boundary')
S1 = [r('+', 'p', a), r(None, 'u')]; S2 = [r('+', 'p', b), r(None, 'u')]; P = [r('+', 'p', 'X'), r(None, 'u')]
T1 = [r('-', 'p', c), r(None, 'ok')]; T2 = [r('-', 'p', a), r(None, 'ok')]
before = EX([S1, S2, T1]); after = EX([P, T1])
same_inst = EX([S1, T2]) == [canon_star([r(None, 'u'), r(None, 'ok')])] and EX([P, T2]) == [canon_star([r(None, 'u'), r(None, 'ok')])]
line('D3. instances with [-p(c), ok]: %s; the pattern: %s; both meet [-p(a), ok]: %s' % (show(before), show(after), same_inst))
if after != [canon_star([r(None, 'u'), r(None, 'ok')])] or len(before) != 3 or not same_inst: fail(3, 'dissolving')
line()
for k in range(1, 4): line('D%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'forming.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

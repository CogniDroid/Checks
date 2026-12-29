# Refers to: Finite and Infinite: Rules, Games and the Self, section 13 ("What follows, and how we know" and its
# table; "A failure is final, a pass is not").
# Rebuilt on 29 Dec 2026: the original random examples are lost. As in the document, a single ladder: born, then
# alive, then healthy. The rows checked "from the definition" are checked here over every case of a small model;
# the rows checked "by example" get an example, found by search in the same model and printed. Predictions are the
# document's table, written here before the run; the model is my pick.
#
# Model. Five tests: born b1, b2; alive a1; healthy h1, h2 (levels 0, 1, 2; each level depends on those below). An
# object is the result it would give on each test (2^5 objects). A set P of present tests: a test not present cannot
# be failed. pass(P) = the objects that pass every test in P. A type A is closed under P when A = A^^ there, with
# A^ = the tests in P that every member of A passes and A^^ = the objects that pass all of A^.
# "healthy?" read on its own: open if no health test is present; not applicable if a present test below fails;
# passed if every present health test passes; failed otherwise; accepted unless failed (not applicable taken as
# not failed). "healthy?" carrying its tests: failed if any present test at its level or below fails, open if no
# health test is present, passed otherwise; accepted unless failed. An object gets in when it is rejected before a
# change of tests and accepted after it.
#
# Predictions:
#  K1. (definition) Adding tests never breaks a closed type: closed under P implies closed under every P' >= P.
#  K2. (definition) Adding tests to a set gives a type at least as narrow: pass(P') <= pass(P) for P <= P'.
#  K3. (example) Withdrawing tests can break a closed type.
#  K4. (example) A set with more tests, but different ones, can give a wider type (within a given set of objects).
#  K5. (example) Two births can pass the same birth tests while only one passes the health tests (health tests
#      present at one birth only; at the other the health question stays open).
#  K6. (example) Read on its own, "healthy?" can let a failed object in, even when tests are only added.
#  K7. (definition) Carrying the tests it depends on, "healthy?" lets nothing in while tests are only added.
#  K8. (example) Even then, withdrawing tests can let an object in.
#  K9. A failure is final, a pass is not: carrying its tests and with tests only added, a failure stays a failure
#      (every case); a pass can become a failure, and an open verdict can become either (examples); once tests can
#      be withdrawn, a failure can be undone (example).
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in range(1, 10)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL K%d: %s' % (k, m))
TESTS = ['b1', 'b2', 'a1', 'h1', 'h2']; LEVEL = {'b1': 0, 'b2': 0, 'a1': 1, 'h1': 2, 'h2': 2}
OBJ = list(itertools.product((0, 1), repeat=5))          # object[i] = 1: it passes test i
SETS = [frozenset(t for t, b in zip(TESTS, bits) if b) for bits in itertools.product((0, 1), repeat=5)]
def passes(o, t): return o[TESTS.index(t)] == 1
def pss(P, objs=OBJ): return frozenset(o for o in objs if all(passes(o, t) for t in P))
def closed(A, P, objs=OBJ):
    perp = [t for t in P if all(passes(o, t) for o in A)]
    return pss(perp, objs) == frozenset(A)
def own(o, P):
    H = [t for t in P if LEVEL[t] == 2]
    if not H: return 'open'
    if any(not passes(o, t) for t in P if LEVEL[t] < 2): return 'n/a'
    return 'passed' if all(passes(o, t) for t in H) else 'failed'
def carried(o, P):
    if any(not passes(o, t) for t in P): return 'failed'
    return 'passed' if any(LEVEL[t] == 2 for t in P) else 'open'
def show(P): return '{%s}' % ', '.join(t for t in TESTS if t in P)
def obj(o): return ''.join(str(b) for b in o)
pairs = [(P, Q) for P in SETS for Q in SETS if P < Q]      # Q has more tests than P, the same ones and more

# K1, K2
bad1 = [(P, Q, S) for P, Q in pairs for S in SETS if S <= P and not closed(pss(S), Q)]
bad2 = [(P, Q) for P, Q in pairs if not pss(Q) <= pss(P)]
line('K1. closed under P, not closed after adding tests: %d cases of %d' % (len(bad1), sum(1 for P, Q in pairs for S in SETS if S <= P)))
line('K2. adding tests widened pass(P): %d of %d pairs' % (len(bad2), len(pairs)))
if bad1: fail(1, 'closure broken by adding')
if bad2: fail(2, 'wider')
# K3: a set of objects where withdrawing breaks a closed type (search small object sets)
ex3 = None
for objs in itertools.combinations(OBJ, 3):
    for P, Q in pairs:
        for S in SETS:
            if S <= Q:
                A = pss(S, objs)
                if closed(A, Q, objs) and not closed(A, P, objs): ex3 = (objs, Q, P, A); break
        if ex3: break
    if ex3: break
line('K3. example: objects %s; A = %s closed under %s, not under %s' % ([obj(o) for o in ex3[0]], sorted(obj(o) for o in ex3[3]), show(ex3[1]), show(ex3[2])) if ex3 else 'K3. no example')
if not ex3: fail(3, 'no example')
# K4: more tests, different ones, wider type
ex4 = None
for objs in itertools.combinations(OBJ, 3):
    for P1 in SETS:
        for P2 in SETS:
            if len(P2) > len(P1) and not P1 <= P2 and pss(P2, objs) > pss(P1, objs): ex4 = (objs, P1, P2); break
        if ex4: break
    if ex4: break
if ex4:
    objs, P1, P2 = ex4
    line('K4. example: objects %s; %s lets %d through, %s lets %d through' % ([obj(o) for o in objs], show(P1), len(pss(P1, objs)), show(P2), len(pss(P2, objs))))
else: fail(4, 'no example')
# K5
born = frozenset({'b1', 'b2'}); health = frozenset({'h1', 'h2'})
o = (1, 1, 1, 1, 1)
k5 = (all(passes(o, t) for t in born), carried(o, born | health | {'a1'}), carried(o, born))
line('K5. the same object, all birth tests passed at both births: health verdict with health tests present %s, absent %s' % (k5[1], k5[2]))
if not (k5[0] and k5[1] == 'passed' and k5[2] == 'open'): fail(5, 'two births')
# K6, K7, K8
ex6 = next(((o, P, Q) for o in OBJ for P, Q in pairs if own(o, P) == 'failed' and own(o, Q) != 'failed'), None)
if ex6: line('K6. example: object %s, "healthy?" on its own: %s under %s, %s under %s' % (obj(ex6[0]), own(ex6[0], ex6[1]), show(ex6[1]), own(ex6[0], ex6[2]), show(ex6[2])))
else: fail(6, 'no example')
gets_in = [(o, P, Q) for o in OBJ for P, Q in pairs if carried(o, P) == 'failed' and carried(o, Q) != 'failed']
line('K7. carrying its tests, objects let in while tests are only added: %d of %d cases' % (len(gets_in), len(OBJ) * len(pairs)))
if gets_in: fail(7, 'let in')
ex8 = next(((o, Q, P) for o in OBJ for P, Q in pairs if carried(o, Q) == 'failed' and carried(o, P) != 'failed'), None)
if ex8: line('K8. example: object %s fails under %s, is accepted once tests are withdrawn to %s (verdict %s)' % (obj(ex8[0]), show(ex8[1]), show(ex8[2]), carried(ex8[0], ex8[2])))
else: fail(8, 'no example')
# K9
stays = all(carried(o, Q) == 'failed' for o in OBJ for P, Q in pairs if carried(o, P) == 'failed')
pf = next(((o, P, Q) for o in OBJ for P, Q in pairs if carried(o, P) == 'passed' and carried(o, Q) == 'failed'), None)
op = next(((o, P, Q) for o in OBJ for P, Q in pairs if carried(o, P) == 'open' and carried(o, Q) == 'passed'), None)
of = next(((o, P, Q) for o in OBJ for P, Q in pairs if carried(o, P) == 'open' and carried(o, Q) == 'failed'), None)
undo = ex8
line('K9. adding only: every failure stays: %s; pass -> fail: %s; open -> passed: %s; open -> failed: %s; withdrawing undoes a failure: %s'
     % (stays, bool(pf), bool(op), bool(of), bool(undo)))
if not (stays and pf and op and of and undo): fail(9, 'asymmetry')
line()
for k in range(1, 10): line('K%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'come_and_go.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

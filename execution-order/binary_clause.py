# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "Whether a run ends".
# Devienne, Lebegue and Routier (STACS 1993, Theorems 8 and 10): whether SLD resolution with one right-linear
# binary Horn clause p(t) <- p(tt) stops, given a goal p(g), is undecidable (also for one fixed clause, the goal
# varying). Translation (Claude's, by hand): the clause is the star C = [+p(t), -p(tt)], the goal the star
# G = [-p(g)]. A connected diagram containing G is a chain G, C, ..., C (G has one ray, C one of each sign), and
# the chain with k copies is correct exactly when the derivation has k steps: the same equations. So whether the
# correct diagrams containing G run out is undecidable, already for two stars of one and two rays, in Eng's and
# in Girard's reading alike. Chains of copies of C alone are derivations from the goal p(tt), which is linear,
# so the theorem says nothing of whether all correct diagrams run out.
# Predictions, written before the run (chains followed up to 10 copies):
#  B1. C = [+p(s(X)), -p(X)], G = [-p(s^n(0))] for n = 0 to 6: the correct diagrams containing G are one of each
#      size 1 to n + 1 (G with up to n copies of C) and none larger, as the derivation from p(s^n(0)) has n
#      steps and then stops at p(0); the derivation, run separately with the same unifier, has n steps.
#  B2. The same C alone: a correct chain of every length up to 10 (from the linear goal p(X) the derivation
#      never stops), so the constellation {C, G} has infinitely many correct diagrams for every n.
#  B3. C' = [+p(f(X, Y)), -p(f(Y, X))] (swapping) with G = [-p(f(a, b))]: a correct chain of every length up to
#      10 containing G (the derivation never stops); with G' = [-p(f(a, a))] the same.
# Writes results/binary_clause.txt. Seconds.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, '..', 'engine', 'eng_exec.py')).read(), ns)
unify, ren, subst = ns['unify'], ns['ren'], ns['subst']
out = []; ok = {1: True, 2: True, 3: True}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL B%d: %s' % (k, m))
def s_(t, n):
    for _ in range(n): t = ('s', t)
    return t
def chain_lengths(head, body, goal, cap=10):
    """Copies k of C for which the chain G, C1, ..., Ck is correct (G linked to C1's head, Ci's body to the next
    head)."""
    ks = [0]; s = {}; prev = ren(goal, 'g')
    for k in range(1, cap + 1):
        s = unify(prev, ren(head, k), s)
        if s is None: break
        ks.append(k); prev = ren(body, k)
    return ks
def sld_steps(head, body, goal, cap=10):
    """SLD resolution with the one clause, renaming apart each step."""
    g = goal; n = 0
    while n < cap:
        s = unify(g, ren(head, 'c%d' % n), {})
        if s is None: break
        g = subst(ren(body, 'c%d' % n), s); n += 1
    return n
X, Y = 'X', 'Y'
head, body = ('p', ('s', X)), ('p', X)
for n in range(7):
    goal = ('p', s_(('0',), n))
    ks = chain_lengths(head, body, goal); st = sld_steps(head, body, goal)
    line('B1: n = %d: chains containing G with %s copies; SLD steps %d' % (n, ks, st))
    if ks != list(range(n + 1)) or st != n: fail(1, 'n = %d' % n)
alone = chain_lengths(head, body, body)
line('B2: C alone (from its own body, p(X)): chains with %s copies' % alone)
if alone != list(range(11)): fail(2, 'C alone')
head2, body2 = ('p', ('f', X, Y)), ('p', ('f', Y, X))
for g in (('p', ('f', ('a',), ('b',))), ('p', ('f', ('a',), ('a',)))):
    ks = chain_lengths(head2, body2, g); line('B3: swapping clause, goal %s: chains with %s copies' % (g, ks))
    if ks != list(range(11)): fail(3, str(g))
line()
for k in (1, 2, 3): line('B%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'binary_clause.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

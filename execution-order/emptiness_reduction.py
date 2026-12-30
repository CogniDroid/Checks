# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "Deciding the two conditions".
# Devienne, Lebegue and Routier (ILPS 1993, Theorem 5.1): whether a program of one fact p(f), one binary clause
# p(l) <- p(r) and one goal p(g), with f and r linear, has at least one solution is undecidable (the emptiness
# problem). Reduction (Claude's, by hand), staged by colours, p first and then d:
#   F = [+p(f)], C = [+p(l), -p(r)], G = [-p(g), +d(Z)] (Z fresh), B = [-d(W)].
# When g and r each have a possible partner (else the program is decided at once), a correct saturated
# first-stage diagram containing G is a chain G, C, ..., C, F, correct exactly when the program has a solution
# with that many uses of the clause. So no vanished partner holds exactly when the program has a solution; no
# lost partner always holds (Z and W are fresh); B is stranded in the second stage exactly when there is none;
# and the two runs agree exactly when there is one. So none of these can be decided, for four stars.
# Predictions, written before the run (Eng's reading, diagrams up to six stars once expanded, stranded_rays.py):
#  E1. f = 0, l = s(X), r = X, g = s(s(0)): a solution with two uses of the clause. (a) and (b) hold, staged and
#      joint agree with multiplicities, no ray stranded; one result all at once, the empty star.
#  E2. f = 0, l = s(X), r = s(s(X)), g = s(0): no solution (the goal only grows), g and r with partners. F has no
#      partner, so F alone is a result both ways. (a) holds, (b) fails; all at once only [+p(0)]; staged also
#      [-d(W)], one diagram with a stranded ray.
#  E3. E2 with g = 0: a solution with no use of the clause (G meets F). (a), (b) hold, the runs agree.
# Outcome (first run): E1, E2, E3 held.
# Added after the first run, before the second (the occur-check): the ILPS paper does not say whether its
# solutions allow infinite terms; stellar unification has the occur-check. Hanschke and Wurtz (DFKI RR-93-09,
# also Inf. Process. Lett. 45(5), 1993) show the satisfiability of one fact, one binary clause and one goal, all
# finite terms, undecidable, by a reduction of Post's correspondence problem, relying on SLD resolution being
# sound and complete. Their program, rebuilt from section 2 (four arguments, two difference lists of words):
#   goal  p(u1(e):...:um(e):X0, X0, v1(e):...:vm(e):Y0, Y0)
#   rule  p(C:L, u1(C):...:um(C):X, D:R, v1(D):...:vm(D):Y) <- p(L, X, R, Y)
#   fact  p(E:H1, H2, E:H3, H4)
# with each word a nest of one-argument symbols ending in the constant e. After n uses of the rule the two
# queues hold the index sequences in breadth-first order and the fact asks for equal heads.
#  E4. Pairs (b, ab), (aa, a): the first solution is the sequence 2 1 (aab = aab), at the fourth place of the
#      queue, so three uses of the rule (six stars with B). (a), (b) hold, the runs agree, nothing stranded; all
#      at once one result, the empty star.
#  E5. Pairs (a, b), (b, a): no solution (the two words always start with different letters). F has a partner
#      (the rule's body), so nothing all at once; (a) holds, (b) fails; staged only [-d(W)], stranded.
#  E6. A case decided by the occur-check alone: f = (X, X), l = (U, V), r = (U, f(V)), g = (Y, f(Y)). After n
#      uses the goal is (Y, f^(n+1)(Y)), which meets the fact only through Y = f^(n+1)(Y). So no solution with
#      the occur-check, one for every n without it. As E5: (a) holds, (b) fails, [-d(W)] stranded, nothing all
#      at once.
#  E7. Independent of the diagram engine: a separate unifier tests, for n = 0..12, whether the chain goal, n
#      copies of the rule, fact has a solution, with and without the occur-check, and a plain simulation of the
#      two word queues lists the places n <= 12 where the heads are equal. For E4's pairs the three lists are
#      the same and begin with 3; for E5's all three are empty; for E6 the occur-check list is empty and the
#      other holds every n from 0 to 12. So the occur-check plays no part in the rebuilt program.
# Outcome (second run): E1 to E7 held. For E4's pairs the only solution with n <= 12 is n = 3.
# Writes results/emptiness_reduction.txt. Seconds.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sr = {'__file__': os.path.join(HERE, 'stranded_rays.py'), '__name__': 'lib'}
exec(open(sr['__file__']).read(), sr)
stranded_run, enum_c, multiset = sr['stranded_run'], sr['enum_c'], sr['multiset']
out = []; ok = {1: True, 2: True, 3: True}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL E%d: %s' % (k, m))
def R(s, h, *a): return (s, (h,) + tuple(a))
zero = ('0',)
def s_(t, n=1):
    for _ in range(n): t = ('s', t)
    return t
def program(f, l, r, g):
    return [[R('+', 'p', f)], [R('+', 'p', l), R('-', 'p', r)], [R('-', 'p', g), R('+', 'd', 'Z')], [R('-', 'd', 'W')]]
def run(PHI):
    r = stranded_run(PHI, {'p'}, {'d'}, N=6)
    joint, _ = enum_c(PHI, [1] * len(PHI), 6, {'p', 'd'})
    r['joint'] = multiset([d for d in joint if d['actual'] is not None]); return r
r1 = run(program(zero, s_('X'), 'X', s_(zero, 2)))
line('E1: %s' % r1)
if not (r1['a'] and r1['b'] and r1['same_counts'] and r1['stranded'] == 0 and r1['joint'] == {(): 1}): fail(1, 'E1')
r2 = run(program(zero, s_('X'), s_('X', 2), s_(zero)))
line('E2: %s' % r2)
if not (r2['a'] and not r2['b'] and not r2['same_counts'] and r2['stranded'] == 1
        and r2['joint'] == {('+(p 0)',): 1} and r2['keep_counts']): fail(2, 'E2')
r3 = run(program(zero, s_('X'), s_('X', 2), zero))
line('E3: %s' % r3)
if not (r3['a'] and r3['b'] and r3['same_counts'] and r3['stranded'] == 0): fail(3, 'E3')
ok.update({4: True, 5: True, 6: True, 7: True})
EPS = ('e',)
def cons(h, t): return ('cons', h, t)
def word(w, tail=EPS):
    for a in reversed(w): tail = (a, tail)
    return tail
def queue(items, var):
    t = var
    for x in reversed(items): t = cons(x, t)
    return t
def pcp(pairs):
    g = (queue([word(u) for u, _ in pairs], 'X0'), 'X0', queue([word(v) for _, v in pairs], 'Y0'), 'Y0')
    l = (cons('C', 'L'), queue([word(u, 'C') for u, _ in pairs], 'X'),
         cons('D', 'R'), queue([word(v, 'D') for _, v in pairs], 'Y'))
    return (cons('E', 'H1'), 'H2', cons('E', 'H3'), 'H4'), l, ('L', 'X', 'R', 'Y'), g
def program_n(f, l, r, g):
    return [[R('+', 'p', *f)], [R('+', 'p', *l), R('-', 'p', *r)], [R('-', 'p', *g), R('+', 'd', 'Z')],
            [R('-', 'd', 'W')]]
A = [('b', 'ab'), ('aa', 'a')]; B = [('a', 'b'), ('b', 'a')]
OC = (('X', 'X'), ('U', 'V'), ('U', ('f', 'V')), ('Y', ('f', 'Y')))
r4 = run(program_n(*pcp(A)))
line('E4: %s' % r4)
if not (r4['a'] and r4['b'] and r4['same_counts'] and r4['stranded'] == 0 and r4['joint'] == {(): 1}): fail(4, 'E4')
r5 = run(program_n(*pcp(B)))
line('E5: %s' % r5)
if not (r5['a'] and not r5['b'] and not r5['same_counts'] and r5['stranded'] == 1 and r5['joint'] == {}):
    fail(5, 'E5')
r6 = run(program_n(*OC))
line('E6: %s' % r6)
if not (r6['a'] and not r6['b'] and not r6['same_counts'] and r6['stranded'] == 1 and r6['joint'] == {}):
    fail(6, 'E6')
# E7: a unifier of its own (rational trees by a memo of pairs when the occur-check is off)
def isv(t): return isinstance(t, str)
def wk(t, s):
    while isv(t) and t in s: t = s[t]
    return t
def occ(v, t, s):
    t = wk(t, s)
    return t == v if isv(t) else any(occ(v, a, s) for a in t[1:])
def uni(a, b, s, check, seen=frozenset()):
    a = wk(a, s); b = wk(b, s)
    if isv(a) and isv(b) and a == b: return s
    if isv(a):
        if check and occ(a, b, s): return None
        s = dict(s); s[a] = b; return s
    if isv(b): return uni(b, a, s, check, seen)
    if a[0] != b[0] or len(a) != len(b): return None
    if not check:
        if (a, b) in seen: return s
        seen = seen | {(a, b)}
    for x, y in zip(a[1:], b[1:]):
        s = uni(x, y, s, check, seen)
        if s is None: return None
    return s
def rn(t, k): return '%s_%s' % (t, k) if isv(t) else (t[0],) + tuple(rn(a, k) for a in t[1:])
def chain_ok(f, l, r, g, n, check):
    s, cur = {}, ('p',) + tuple(g)
    for k in range(n):
        s = uni(cur, ('p',) + tuple(rn(a, k) for a in l), s, check)
        if s is None: return False
        cur = ('p',) + tuple(rn(a, k) for a in r)
    return uni(cur, ('p',) + tuple(rn(a, 'f') for a in f), s, check) is not None
def heads_equal(pairs, P):
    from collections import deque
    q, hits = deque(pairs), []
    for p in range(P + 1):
        u, v = q.popleft()
        if u == v: hits.append(p)
        for a, b in pairs: q.append((a + u, b + v))
    return hits
for name, prog, pairs in (('E4', pcp(A), A), ('E5', pcp(B), B), ('E6', OC, None)):
    w = [n for n in range(13) if chain_ok(*prog, n, True)]
    wo = [n for n in range(13) if chain_ok(*prog, n, False)]
    q = heads_equal(pairs, 12) if pairs else None
    line('E7 %s: with occur-check %s; without %s; queue heads equal at %s' % (name, w, wo, q))
    if name == 'E4' and not (w == wo == q and w[:1] == [3]): fail(7, name)
    if name == 'E5' and not (w == wo == q == []): fail(7, name)
    if name == 'E6' and not (w == [] and wo == list(range(13))): fail(7, name)
line()
for k in sorted(ok): line('E%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'emptiness_reduction.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

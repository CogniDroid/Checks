# Refers to: Self-Duality and Half-Duality, section 21, "Curvature as polarity" ("Steps and mirrors");
# Before and Together: Execution Order in Stellar Resolution, section 6.
# Dries's question (29 Dec 2026): does flat space meet itself? Spherical space curves in on itself,
# hyperbolic space curves out; can flat space meet itself without curvature? Exact form (Claude's): a
# flat structure is one loop of the map of possible links (k = 2: one directed step, or two mirrors). A
# walk round it meets itself when a closed cycle of copies is correct. Each turn of a directed step
# applies the step's shift to the data, so a cycle of n copies asks the shift, done n times, to come back
# to the start: it closes only at the lengths where the shift has come round. A mirror joins a ray to the
# same ray in a copy, so it carries no shift. Eng's execution (engine/eng_exec.py), copies allowed;
# uncoloured rays connect to matching uncoloured rays only where stated (mirrors).
# Predictions, written before the run (b = the largest number of copies allowed):
#  M1. A step with no shift, [+c(X), -c(X)]: for b = 1 to 6, exactly b empty stars, one closed cycle of
#      each length 1 to b; no failed diagram; the run is cut at every bound.
#  M2. A step with a shift that never comes round, [+c(X), -c(s(X))]: for b = 1 to 6 the result is empty,
#      exactly b diagrams fail (the closed cycle of each length, X = s(...s(X))), and the run is cut.
#  M3. A step with a shift of period 2, A = [-c(a), +c(b)], B = [-c(b), +c(a)]: for b = 1 to 6, exactly
#      floor(b/2) empty stars (cycles of length 2, 4, 6), no failed diagram, cut at every bound.
#  M4. Period 3, A = [-c(a), +c(b)], B = [-c(b), +c(d)], C = [-c(d), +c(a)]: floor(b/3) empty stars
#      (lengths 3, 6), no failed diagram, cut at every bound.
#  M5. Two mirrors, [m(X), n(X)] (m meets m, n meets n, in a copy): floor(b/2) empty stars (closed cycles
#      of every even length, links alternating m and n), no failed diagram, cut at every bound.
#  M6. Two mirrors cannot carry a shift: [m(X), n(s(X))] gives the same as M5.
#  M7. One mirror alone closes at once (k = 1), [m(X)]: for b = 2 to 6, one empty star, not cut; for
#      b = 1, nothing and cut.
# Writes results/flat_meeting.txt. Seconds.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(HERE, '..', 'engine', 'eng_exec.py')
def engine(mirrors):
    ns = {}; exec(open(ENG).read(), ns)
    if mirrors:
        unify, ren = ns['unify'], ns['ren']
        def matchable(r1, r2):
            if r1[0] is None and r2[0] is None: return unify(ren(r1[1], 'L'), ren(r2[1], 'R'), {}) is not None
            if r1[0] is None or r2[0] is None or r1[0] == r2[0]: return False
            return unify(ren(r1[1], 'L'), ren(r2[1], 'R'), {}) is not None
        ns['matchable'] = matchable
    return ns
E, EM = engine(False), engine(True)
def R(s, h, *a): return (s, (h,) + tuple(a))
a, b_, d = ('a',), ('b',), ('d',)
cases = {
    'M1 step, no shift': (E, [[R('+', 'c', 'X'), R('-', 'c', 'X')]], lambda b: (b, 0, True)),
    'M2 step, shift s': (E, [[R('+', 'c', 'X'), R('-', 'c', ('s', 'X'))]], lambda b: (0, b, True)),
    'M3 step, period 2': (E, [[R('-', 'c', a), R('+', 'c', b_)], [R('-', 'c', b_), R('+', 'c', a)]], lambda b: (b // 2, 0, True)),
    'M4 step, period 3': (E, [[R('-', 'c', a), R('+', 'c', b_)], [R('-', 'c', b_), R('+', 'c', d)], [R('-', 'c', d), R('+', 'c', a)]],
                          lambda b: (b // 3, 0, True)),
    'M5 two mirrors': (EM, [[R(None, 'm', 'X'), R(None, 'n', 'X')]], lambda b: (b // 2, 0, True)),
    'M6 two mirrors, shift': (EM, [[R(None, 'm', 'X'), R(None, 'n', ('s', 'X'))]], lambda b: (b // 2, 0, True)),
    'M7 one mirror': (EM, [[R(None, 'm', 'X')]], lambda b: (1, 0, False) if b >= 2 else (0, 0, True)),
}
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
for name, (ns, PHI, want) in cases.items():
    k = name.split()[0]; ok[k] = True
    for b in range(1, 7):
        res, t = ns['execute'](PHI, b); f = ns['execute'].fails
        empties = res.get((), 0); others = {c: n for c, n in res.items() if c != ()}
        got = (empties, f, t)
        line('%-24s b = %d: empty stars %d, other results %s, failed %d, cut %s' % (name, b, empties, others, f, t))
        if got != want(b) or others: ok[k] = False; line('  FAIL %s at b = %d: expected %s' % (k, b, want(b)))
line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'flat_meeting.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

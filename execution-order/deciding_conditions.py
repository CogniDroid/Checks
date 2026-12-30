# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "Deciding the two
# conditions", and section 4, "Staging by colours".
# Exact form (Claude's), staged by colours in Eng's reading:
#  - (a) and (b) speak only of the correct saturated first-stage diagrams. So they can be decided whenever the
#    first stage has finitely many correct diagrams: building correct diagrams one link at a time, failing
#    ones dropped, then ends and lists them all. This holds when the map of possible first-stage links (stars,
#    one edge for each pair of rays of the first colours that can meet, a ray meeting a ray of its own star
#    giving a loop) has no cycle: each star then occurs at most once in a diagram (Eng's thesis, 62.12 and
#    62.13). The second-stage links may form loops; the whole run may then have infinitely many diagrams.
#  - A sufficient form of (a) that can be read off the stars: no ray of the second colours that has a
#    partner shares a variable with a ray of the first colours in its own star. The first stage then only
#    renames its variables, so it still meets its partners.
# Predictions, written before the run (the seed-2026 draw, both colour orders, as in colours_ab_run.py):
#  D1. In every run whose first-stage map has no cycle, the first-stage correct diagrams are found exactly,
#      each with every star at most once (at most 3 occurrences), and the earlier values of (a) and (b),
#      computed up to six stars, are therefore exact. Some of these runs have a cycle in the whole map.
#  D2. In every run where the sufficient form of (a) holds, (a) held in the earlier run.
# Writes results/deciding_conditions.txt. Seconds.
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
ca = {'__file__': os.path.join(HERE, 'colours_ab.py'), '__name__': 'lib'}
exec(open(ca['__file__']).read(), ca)
m0, unify, ren, isvar = ca['matchable'], ca['unify'], ca['ren'], ca['isvar']
def head(r): return r[1][0]
def vars_of(t, acc):
    if isvar(t): acc.add(t)
    else:
        for a in t[1:]: vars_of(a, acc)
    return acc
def links(PHI, colours):
    rays = [(i, j) for i, st in enumerate(PHI) for j, _ in enumerate(st)]
    return [(r, q) for a, r in enumerate(rays) for q in rays[a + 1:]
            if head(PHI[r[0]][r[1]]) in colours and head(PHI[q[0]][q[1]]) in colours
            and m0(PHI[r[0]][r[1]], PHI[q[0]][q[1]])] + \
           [(r, r) for r in rays if head(PHI[r[0]][r[1]]) in colours and m0(PHI[r[0]][r[1]], PHI[r[0]][r[1]])]
def has_cycle(PHI, colours):
    par = list(range(len(PHI)))
    def f(x):
        while par[x] != x: x = par[x]
        return x
    for (r, q) in links(PHI, colours):
        a, b = f(r[0]), f(q[0])
        if a == b: return True
        par[a] = b
    return False
def first_stage_exact(PHI, colours, cap=8):
    """Largest number of occurrences in a correct first-stage diagram, built one link at a time; None if a
    diagram with more than cap occurrences is correct."""
    adj = {}
    for (r, q) in links(PHI, colours):
        adj.setdefault(r, []).append(q)
        if q != r: adj.setdefault(q, []).append(r)
    best = 1; stack = [([i], {}, {}) for i in range(len(PHI))]; seen = set()
    while stack:
        verts, lk, s = stack.pop()
        key = (tuple(verts), tuple(sorted(lk.items())))
        if key in seen: continue
        seen.add(key); best = max(best, len(verts))
        if len(verts) > cap: return None
        for v in range(len(verts)):
            for j in range(len(PHI[verts[v]])):
                if (v, j) in lk: continue
                for (i2, j2) in adj.get((verts[v], j), []):
                    for v2 in range(len(verts)):
                        if verts[v2] == i2 and (v2, j2) not in lk and (v2, j2) != (v, j):
                            s2 = unify(ren(PHI[verts[v]][j][1], v), ren(PHI[i2][j2][1], v2), s)
                            if s2 is not None:
                                l2 = dict(lk); l2[(v, j)] = (v2, j2); l2[(v2, j2)] = (v, j); stack.append((verts, l2, s2))
                    m = len(verts)
                    s2 = unify(ren(PHI[verts[v]][j][1], v), ren(PHI[i2][j2][1], m), s)
                    if s2 is not None:
                        l2 = dict(lk); l2[(v, j)] = (m, j2); l2[(m, j2)] = (v, j); stack.append((verts + [i2], l2, s2))
    return best
def a_readable(PHI, C, D):
    for (r, q) in links(PHI, D):
        for (i, j) in {r, q}:
            vd = vars_of(PHI[i][j][1], set())
            vc = set()
            for j2, ray in enumerate(PHI[i]):
                if j2 != j and head(ray) in C: vars_of(ray[1], vc)
            if vd & vc: return False
    return True
def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_draw.json')))
cases = [[[(r[0], tup(r[1])) for r in part[0]] for part in case] for case in draw['cases']]
ORDERS = {'q_then_p': ({'q'}, {'p'}), 'p_then_q': ({'p'}, {'q'})}
out = []; ok = {1: True, 2: True}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL D%d: %s' % (k, m))
runs = 0; acyc = 0; acyc_whole_cycle = 0; exact_ok = 0; readable = 0; readable_a = 0; a_true = 0
cnt_b = {True: 0, False: 0}
for fn in ('colours_ab_results.jsonl', 'colours_ab_competition.jsonl'):
    for l in open(os.path.join(HERE, 'results', fn)):
        r = json.loads(l); PHI = cases[r['case']]
        for name, (C, D) in ORDERS.items():
            v = r[name]
            if v == 'too slow': continue
            runs += 1; a_true += v['a']
            if not has_cycle(PHI, C):
                acyc += 1; acyc_whole_cycle += has_cycle(PHI, C | D)
                b = first_stage_exact(PHI, C)
                if b is not None and b <= 3: exact_ok += 1
                else: fail(1, 'case %d %s: largest %s' % (r['case'], name, b))
                cnt_b[v['b']] += 1
            if a_readable(PHI, C, D):
                readable += 1; readable_a += v['a']
                if not v['a']: fail(2, 'case %d %s' % (r['case'], name))
line('runs finished before: %d, (a) held in %d' % (runs, a_true))
line('D1: first-stage map without a cycle in %d runs (whole map with a cycle in %d of them); first stage found '
     'exactly, each star at most once, in %d; among them (b) held in %d and failed in %d'
     % (acyc, acyc_whole_cycle, exact_ok, cnt_b[True], cnt_b[False]))
if acyc_whole_cycle == 0: fail(1, 'no run with a cycle in the whole map')
line('D2: sufficient form of (a) holds in %d runs; (a) held in %d of them' % (readable, readable_a))
line()
for k in (1, 2): line('D%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'deciding_conditions.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

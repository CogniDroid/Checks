# Refers to: Before and Together: Execution Order in Stellar Resolution, section 2, "Girard's reading"
# (strong normalisation: what has to be finite).
# Dries's observation (29 Dec 2026): finitely much information makes finitely much matter, and that matter
# could on its own make more information than the original: a loop. Exact form (Claude's): the normal
# form of a run is new matter, a constellation. Does it make more on its own, or only with other matter?
# Eng's reading: engine/eng_exec.py (diagrams with copies, saturation). Girard's reading: trees, a diagram
# kept when correct and complete (no free active ray), as in execution-order/girard_reading.py.
# Predictions, written before the run:
#  F1. Formed matter alone is inert (Eng's reading). In each of the 857 cases of the seed-2026 draw that are
#      judged at four stars (A, M, B all at once, neutral rays inert), no ray of the normal form can meet a
#      ray of the normal form, and running the normal form again, each star as often as it occurs, gives it
#      back with the same multiplicities. (In Girard's reading this holds by definition: a normal form keeps
#      no free active ray.)
#  F2. Two inert pieces that loop together: P = [-p(X), +q(s(X))] and Q = [-q(Y), +p(Y)]. Each alone has
#      one diagram, itself. Together, in Girard's reading (p and q active), there are exactly 2 correct
#      diagrams of each size 1 to 7 and none is complete: the normal form is empty, but the correct
#      diagrams never run out. In Eng's reading the run is cut at every size bound from 2 to 6, its result
#      is empty, and some diagram fails at every even bound (closed cycles, X = s(...s(X))).
#  F3. With a start and an end the result grows too: Phi = {[+p(0)], [-p(X), +q(s(X))]} and
#      Psi = {[-q(Y), +p(Y)], [-q(Z), out(Z)]}. Phi alone has 3 correct trees, finitely many; in Psi alone
#      nothing links. Together, in Girard's reading, exactly one complete diagram at each odd size 3, 5, 7,
#      giving out(s(0)), out(s(s(0))), out(s(s(s(0)))), and none at even sizes. In Eng's reading all at once,
#      up to 7 stars, the same three results, and the run is cut at the bound. In Eng's reading in stages,
#      Phi first: its normal form is the one star [+q(s(0))]; with Psi it gives [+p(s(0))] and [out(s(0))],
#      and is not cut: finite in stages, unbounded all at once. The vanished-partner condition fails (Psi's
#      +p has its only partner, -p, in Phi, and it is used up in every first-stage result).
# Writes results/formed_matter.txt. About a minute.
import os, sys, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(HERE, '..', 'engine', 'eng_exec.py')
ns = {}; exec(open(ENG).read(), ns)
execute, asc, matchable, unify, subst, ren, canon_star = (ns[k] for k in
    ('execute', 'as_constellation', 'matchable', 'unify', 'subst', 'ren', 'canon_star'))
out = []; ok = {k: True for k in (1, 2, 3)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL F%d: %s' % (k, m))
def kept(res):
    o = []
    for c, n in sorted(res.items()): o += [asc({c: 1})[0]] * n
    return o
def girard(PHI, maxw, colours):
    """Correct tree diagrams by size, and the results of the complete ones (Girard's reading)."""
    def act(r): return r[0] is not None and r[1][0] in colours
    def key(verts, edges):
        best = None
        for perm in itertools.permutations(range(len(verts))):
            mp = {p: k for k, p in enumerate(perm)}
            c = (tuple(verts[p] for p in perm),
                 tuple(sorted(tuple(sorted(((mp[a], ja), (mp[b], jb)))) for (a, ja), (b, jb) in edges)))
            if best is None or c < best: best = c
        return best
    def free(verts, edges):
        used = {x for e in edges for x in e}
        return [(v, j) for v, i in enumerate(verts) for j in range(len(PHI[i])) if (v, j) not in used]
    def actual(verts, edges):
        s = {}
        for (a, ja), (b, jb) in edges:
            s = unify(ren(PHI[verts[a]][ja][1], a), ren(PHI[verts[b]][jb][1], b), s)
            if s is None: return None
        return [(PHI[verts[v]][j][0], subst(ren(PHI[verts[v]][j][1], v), s)) for (v, j) in free(verts, edges)]
    seen = set(); correct = {}; complete = {}
    stack = [((i,), ()) for i in range(len(PHI))]
    while stack:
        verts, edges = stack.pop()
        k = key(verts, edges)
        if k in seen: continue
        seen.add(k)
        a = actual(verts, edges)
        if a is None: continue
        n = len(verts); correct[n] = correct.get(n, 0) + 1
        fr = free(verts, edges)
        if not any(act(PHI[verts[v]][j]) for v, j in fr):
            complete.setdefault(n, []).append(canon_star(a))
        if n == maxw: continue
        for (v, j) in fr:
            if not act(PHI[verts[v]][j]): continue
            for i2, st in enumerate(PHI):
                for j2, r2 in enumerate(st):
                    if act(r2) and matchable(PHI[verts[v]][j], r2):
                        stack.append((verts + (i2,), edges + (((v, j), (len(verts), j2)),)))
    return correct, complete
def R(s, h, *a): return (s, (h,) + tuple(a))
X, Y, Z = 'X', 'Y', 'Z'
def s_(t): return ('s', t)
zero = ('0',)

# F1
D = json.load(open(os.path.join(HERE, '..', 'execution-order', 'results', 'fusion_rerun_draw.json')))
RS = json.load(open(os.path.join(HERE, '..', 'execution-order', 'results', 'fusion_rerun_results.json')))
def tup(x): return tuple(tup(a) for a in x) if isinstance(x, list) else x
cases = [[[[(p, tup(t)) for p, t in st] for st in C] for C in case] for case in D['cases']]
judged = [i for i, o in enumerate(RS['inert4']) if o['status'] == 'judged']
links = 0; changed = 0; nonempty = 0; stars_total = 0
for i in judged:
    PHI = [C[0] for C in cases[i]]
    res, t = execute(PHI, 4)
    if t: fail(1, 'case %d now cut at four stars' % i); continue
    nf = kept(res); stars_total += len(nf); nonempty += bool(nf)
    rays = [r for st in nf for r in st]
    if any(matchable(a, b) for a in rays for b in rays): links += 1
    res2, t2 = execute(nf, 4)
    if t2 or res2 != res: changed += 1
line('F1: %d judged cases, %d with a non-empty normal form, %d result stars in all; '
     'cases where two rays of the normal form can meet: %d; run again and changed: %d' % (len(judged), nonempty, stars_total, links, changed))
if links or changed or len(judged) != 857: fail(1, 'see counts')

# F2
P = [R('-', 'p', X), R('+', 'q', s_(X))]; Q = [R('-', 'q', Y), R('+', 'p', Y)]
for name, PHI in (('P alone', [P]), ('Q alone', [Q])):
    res, t = execute(PHI, 6); c, cp = girard(PHI, 6, {'p', 'q'})
    line('F2: %s: Eng %s, cut %s; Girard correct trees by size %s, complete %s' % (name, res, t, c, cp))
    if res != {canon_star(PHI[0]): 1} or t or c != {1: 1}: fail(2, name)
c, cp = girard([P, Q], 7, {'p', 'q'})
line('F2: P and Q together, Girard: correct trees by size %s; complete %s' % (dict(sorted(c.items())), cp))
if c != {n: 2 for n in range(1, 8)} or cp: fail(2, 'Girard counts')
for b in range(2, 7):
    res, t = execute([P, Q], b)
    line('F2: P and Q together, Eng, bound %d: result %s, cut %s, failed diagrams %d' % (b, res, t, execute.fails))
    if res or not t or (b % 2 == 0 and execute.fails == 0): fail(2, 'Eng bound %d' % b)

# F3
S0 = [R('+', 'p', zero)]; P1 = [R('-', 'p', X), R('+', 'q', s_(X))]
Q1 = [R('-', 'q', Y), R('+', 'p', Y)]; Q2 = [R('-', 'q', Z), R(None, 'out', Z)]
Phi, Psi = [S0, P1], [Q1, Q2]
c, cp = girard(Phi, 7, {'p', 'q'}); line('F3: Phi alone, Girard: correct trees by size %s, complete %s' % (c, cp))
if sum(c.values()) != 3: fail(3, 'Phi alone')
c, cp = girard(Psi, 7, {'p', 'q'}); res, t = execute(Psi, 4)
line('F3: Psi alone: Girard correct trees %s; Eng %s, cut %s' % (c, res, t))
if c != {1: 2} or t: fail(3, 'Psi alone')
c, cp = girard(Phi + Psi, 7, {'p', 'q'})
line('F3: together, Girard: correct trees by size %s; complete by size %s' % (dict(sorted(c.items())), dict(sorted(cp.items()))))
want = {3: [canon_star([R(None, 'out', s_(zero))])], 5: [canon_star([R(None, 'out', s_(s_(zero)))])],
        7: [canon_star([R(None, 'out', s_(s_(s_(zero))))])]}
if cp != want: fail(3, 'Girard results')
res, t = execute(Phi + Psi, 7)
line('F3: together, Eng, all at once up to 7 stars: %s, cut %s' % (res, t))
if res != {v[0]: 1 for v in want.values()} or not t: fail(3, 'Eng all at once')
r1, t1 = execute(Phi, 7); r2, t2 = execute(kept(r1) + Psi, 7)
line('F3: Eng in stages: Phi gives %s (cut %s); then with Psi %s (cut %s)' % (r1, t1, r2, t2))
if r1 != {canon_star([R('+', 'q', s_(zero))]): 1} or t1 or t2 or \
   r2 != {canon_star([R('+', 'p', s_(zero))]): 1, canon_star([R(None, 'out', s_(zero))]): 1}: fail(3, 'Eng in stages')
cab = {'__file__': os.path.join(HERE, '..', 'execution-order', 'conditions_ab.py')}
exec(open(cab['__file__']).read(), cab)
cc = cab['check'](Phi + Psi, [0, 1], 5)
line('F3: conditions with Phi first: (a) %s, (b) %s' % (cc['a'], cc['b']))
if cc['b']: fail(3, 'vanished-partner condition holds')
line()
for k in (1, 2, 3): line('F%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'formed_matter.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

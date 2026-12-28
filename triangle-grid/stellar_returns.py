# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns); the idea of a
# point that finds itself again further on (27 Dec 2026, not yet in a document); triangle-grid/angles_returns.py.
# Can a stellar test tell an exact return from an approach? A direction of slope t crosses the grid lines a = n at
# the heights n*t mod 1. For t = p/q these heights are the residues n*p mod q, so the walk is the q stars
# [-h(z_r), +h(z_(r+p mod q))]; a return is the walk closing on itself. An irrational t has no finite walk of this
# kind; the counting walk [-h(X), +h(s(X))] stands for it: every step is new. (It is the same for every irrational
# t, so this test cannot tell one approach from another.)
# Three readings, each from its own file: Eng's execution (engine/eng_exec.py: saturated diagrams, loops and
# copies); Girard's trees (execution-order/girard_reading.py: complete tree diagrams); Girard's completeness with
# loops allowed (execution-order/girard_loops.py). Diagrams up to N = 7 stars.
# Guesses, stated before the run (g = gcd(p, q), L = q/g, the first return of the reduced direction):
#  1. an exact return is a closed cycle: in Eng's reading the walk p/q gives exactly g*floor(N/L) results, each the
#     empty star, and nothing else;
#  2. an approach is silence: the counting walk gives no result in Eng's reading;
#  3. Girard's trees see neither (no complete tree diagram for either walk); Girard's completeness with loops gives
#     the same counts as Eng's reading;
#  4. the reduced direction sets the first return: p/q and gp/gq return at the same L, and the unreduced walk
#     carries g cycles, so g times the count;
#  5. an exact return beyond the bound (L > N) looks like an approach: no result in any reading;
#  6. a near miss (the walk p/q, g = 1, with its last step sent to a height off that no star takes in) gives in Eng's
#     reading one star [-h(z0), +h(off)], its two ends unmet, and nothing in Girard's readings (for q <= N; for
#     q > N nothing, as in 5);
#  7. the far exact return and the approach still differ inside Eng's engine, outside the result: the counting walk
#     tries to close at every size and fails each time (N failed closings), the far walk never gets to try (0);
#  8. in Girard's trees the walk and the counting walk have correct tree diagrams at every size up to N (without a
#     bound the run would not end, so Girard's normal form, which needs it to end, is not defined for them); the
#     near miss has none beyond q stars; likewise Eng's run reaches the bound for the walks and ends by itself for
#     the near miss;
#  9. a walk whose last step lands on a height of its own path, z_(jp), instead of z0 (a rho shape) shows only the
#     loop it joined: floor(N/(q - j)) empty stars in Eng's reading and with loops, and its start z0 in no result.
# Guesses 7 to 9 were added on 28 Dec, before the run.
import os, itertools
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
def load(rel):
    p = os.path.abspath(os.path.join(HERE, '..', rel))
    ns = {'__file__': p, '__name__': 'lib'}
    exec(open(p).read(), ns)
    return ns
ENG = load('engine/eng_exec.py')
GT = load('execution-order/girard_reading.py')
GL = load('execution-order/girard_loops.py')
N = 7

def h(t): return ('h', t)
def z(r): return ('z%d' % r,)
def walk(p, q): return [[('-', h(z(r))), ('+', h(z((r + p) % q)))] for r in range(q)]
COUNT = [[('-', h('X')), ('+', h(('s', 'X')))]]
def last(p, q): return next(r for r in range(q) if (r + p) % q == 0)
def near_miss(p, q):
    W = walk(p, q); r = last(p, q); W[r] = [('-', h(z(r))), ('+', h(('off',)))]; return W
def rho(p, q, j):
    W = walk(p, q); r = last(p, q); W[r] = [('-', h(z(r))), ('+', h(z((j * p) % q)))]; return W

def eng(PHI):
    res, trunc = ENG['execute'](PHI, N)
    return res, ENG['execute'].fails, trunc
def trees(PHI): return len(GT['trees'](PHI, [1] * len(PHI), N, {'h'}))
def loops(PHI): return len(GL['enum_complete'](PHI, [1] * len(PHI), N, GL['trivial'](PHI), {'h'}))

def tree_sizes(PHI):
    """Every correct tree diagram counted by size: the search of girard_reading.trees, not stopped at complete ones."""
    unify, ren, m0 = GT['unify'], GT['ren'], GT['m0']
    def act(r): return r[0] is not None and r[1][0] == 'h'
    def mt(a, b): return act(a) and act(b) and m0(a, b)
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
    def correct(verts, edges):
        s = {}
        for (a, ja), (b, jb) in edges:
            s = unify(ren(PHI[verts[a]][ja][1], a), ren(PHI[verts[b]][jb][1], b), s)
            if s is None: return False
        return True
    seen = set(); sizes = {}
    stack = [((i,), ()) for i in range(len(PHI))]
    while stack:
        verts, edges = stack.pop()
        k = key(verts, edges)
        if k in seen: continue
        seen.add(k)
        if not correct(verts, edges): continue
        sizes[len(verts)] = sizes.get(len(verts), 0) + 1
        if len(verts) == N: continue
        for (v, j) in free(verts, edges):
            r = PHI[verts[v]][j]
            if not act(r): continue
            for i2, st in enumerate(PHI):
                for j2, r2 in enumerate(st):
                    if mt(r, r2):
                        stack.append((verts + (i2,), edges + (((v, j), (len(verts), j2)),)))
    return dict(sorted(sizes.items()))

def show(res): return '{' + ', '.join(('[' + ' '.join(k) + ']') + ' x%d' % n for k, n in sorted(res.items())) + '}'

EXACT = [(1, 1, 's = 1/3, t = 1'), (2, 1, 's = 1/2, t = 2'), (4, 3, 's = 2/5, t = 4/3'),
         (1, 2, ''), (2, 4, ''), (3, 6, ''), (1, 3, ''), (2, 6, ''), (1, 5, ''), (2, 5, ''), (1, 7, ''),
         (3, 2, 'convergent of t = sqrt2'), (7, 5, 'convergent of t = sqrt2'), (17, 12, 'convergent of t = sqrt2'),
         (3, 8, ''), (1, 9, '')]
out = []; ok = {k: True for k in range(1, 10)}; bad = {k: [] for k in range(1, 10)}
def fail(k, msg): ok[k] = False; bad[k].append(msg)
def line(s): out.append(s); print(s)

line('Stellar returns, diagrams up to N = %d stars' % N)
line('')
line('Exact walks p/q: Eng results, failed closings, bound reached | Girard trees complete | Girard loops complete')
counts = {}
for p, q, note in EXACT:
    W = walk(p, q); g = gcd(p, q); L = q // g
    res, fails, trunc = eng(W); nt = trees(W); nl = loops(W)
    pred = g * (N // L)
    counts[(p, q)] = sum(res.values())
    line('  %2d/%-2d g=%d L=%-2d %-26s Eng %-12s fails %d bound %s | trees %d | loops %d   (predicted %d)'
         % (p, q, g, L, note, show(res), fails, trunc, nt, nl, pred))
    if L <= N:
        if res != ({(): pred} if pred else {}): fail(1, '%d/%d: %s' % (p, q, show(res)))
        if nl != pred: fail(3, '%d/%d loops %d' % (p, q, nl))
    else:
        if res or nl or nt: fail(5, '%d/%d: %s, loops %d, trees %d' % (p, q, show(res), nl, nt))
        if fails != 0: fail(7, 'far walk %d/%d fails %d' % (p, q, fails))
    if nt != 0: fail(3, '%d/%d trees %d' % (p, q, nt))
for (a, b) in (((1, 2), (2, 4)), ((1, 2), (3, 6)), ((1, 3), (2, 6))):
    g = gcd(*b)
    if counts[b] != g * counts[a]: fail(4, '%s vs %s: %d, %d' % (a, b, counts[a], counts[b]))
line('')
res, fails, trunc = eng(COUNT); nt = trees(COUNT); nl = loops(COUNT)
line('Counting walk [-h(X), +h(s(X))]: Eng %s, failed closings %d, bound %s | trees %d | loops %d'
     % (show(res), fails, trunc, nt, nl))
if res: fail(2, show(res))
if nt or nl: fail(3, 'counting walk trees %d loops %d' % (nt, nl))
if fails != N: fail(7, 'counting walk fails %d' % fails)
line('')
line('Near misses (last step to h(off)):')
NEAR_KEY = ('+(h off)', '-(h z0)')
for p, q in ((4, 3), (1, 5), (1, 9)):
    W = near_miss(p, q); res, fails, trunc = eng(W); nt = trees(W); nl = loops(W)
    line('  %d/%d: Eng %s, bound %s | trees %d | loops %d' % (p, q, show(res), trunc, nt, nl))
    want = {NEAR_KEY: 1} if q <= N else {}
    if res != want or nt or nl: fail(6, '%d/%d: %s trees %d loops %d' % (p, q, show(res), nt, nl))
    if q <= N and trunc: fail(8, 'near miss %d/%d reached the bound' % (p, q))
line('')
line('Rho shapes (last step to h(z_(jp))):')
for p, q, j in ((1, 5, 1), (1, 5, 2), (1, 5, 4), (2, 5, 3)):
    W = rho(p, q, j); res, fails, trunc = eng(W); nl = loops(W); pred = N // (q - j)
    line('  %d/%d j=%d loop %d: Eng %s | loops %d   (predicted %d)' % (p, q, j, q - j, show(res), nl, pred))
    if res != {(): pred} or nl != pred: fail(9, '%d/%d j=%d: %s loops %d' % (p, q, j, show(res), nl))
line('')
line('Correct tree diagrams by size (Girard trees):')
for name, W, every in (('walk 4/3', walk(4, 3), True), ('counting walk', COUNT, True),
                       ('rho 1/5 j=2', rho(1, 5, 2), True), ('near miss 1/5', near_miss(1, 5), False)):
    sz = tree_sizes(W)
    line('  %-14s %s' % (name, sz))
    if every and set(sz) != set(range(1, N + 1)): fail(8, '%s sizes %s' % (name, sz))
    if not every and max(sz) > 5: fail(8, '%s sizes %s' % (name, sz))
for W, name in ((walk(4, 3), 'walk 4/3'), (COUNT, 'counting walk')):
    if not eng(W)[2]: fail(8, '%s did not reach the bound in Eng' % name)
line('')
for k in range(1, 10):
    line('Guess %d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'stellar_returns.txt'), 'w') as f:
    f.write('\n'.join(out) + '\n')

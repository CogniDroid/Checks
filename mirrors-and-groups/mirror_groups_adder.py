# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3, "Which tests tell the two
# readings apart" (the mirrors bullet: the case of six round an edge).
# Mirror groups read by a constellation whose mirrors add signed counters. A position is four signed
# counters, the weight coordinates (x0, x1, x2, x3), starting at (1, 1, 1, 1). Mirror i negates x_i and
# hands c units of x_i to each neighbour j: x_j -> x_j + c * x_i, with c = -A[i][j] from the integer
# Cartan matrix. For [4,3,n] the last mirror hands over 1, 2 or 3 units for n = 3, 4, 6.
# One mirror step is a chain of stars: position star --go_i--> start --w_i--> step ... step --w_i-->
# done --come_i--> position star. The start star negates x_i and keeps its sign and size; each step
# star moves one unit (c local cases per neighbour, c + 3 cases of a signed counter); the done star
# hands the new position on. Positions are counted by mirror steps, not by stars.
# Walks go forward through each chain (go to come); going back through a chain reaches the same
# positions, since each mirror undoes itself.
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, '..', 'engine', 'eng_exec.py')).read())
sys.setrecursionlimit(100000)

z, o, t, f = ('z',), ('o',), ('t',), ('f',)
def S(x): return ('s', x)
def sk(k, x):
    for _ in range(k): x = S(x)
    return x
def I(sign, mag): return ('int', ('sg',) + sign, mag)
ZERO = I((o, o), z)
def mk(n): return ZERO if n == 0 else I((t, f) if n > 0 else (f, t), sk(abs(n), z))
def val(x):
    s, m = x[1], x[2]; k = 0
    while m != z: m = m[1]; k += 1
    return 0 if s == ('sg', o, o) else (k if s == ('sg', t, f) else -k)
def plus_cases(k, v):
    cs = [(ZERO, I((t, f), sk(k, z))), (I((t, f), v), I((t, f), sk(k, v)))]
    for m in range(1, k): cs.append((I((f, t), sk(m, z)), I((t, f), sk(k - m, z))))
    cs.append((I((f, t), sk(k, z)), ZERO))
    cs.append((I((f, t), sk(k, S(v))), I((f, t), S(v))))
    return cs
def flip(x): return ('int', ('sg', x[1][2], x[1][1]), x[2])
def minus_cases(k, v): return [(flip(p), flip(r)) for p, r in plus_cases(k, v)]

def cartan(ms):
    n = len(ms) + 1; A = np.zeros((n, n), dtype=np.int64)
    for i in range(n): A[i, i] = 2
    pair = {3: (-1, -1), 4: (-1, -2), 6: (-1, -3)}
    for i, m in enumerate(ms):
        a, b = pair[m]; A[i, i + 1] = a; A[i + 1, i] = b
    return A

def design(ms):
    """Star kinds as lists of rays (polarity, term); position kinds also carry ('here', P)."""
    A = cartan(ms); n = len(A); X = ['X%d' % k for k in range(n)]
    P = ('pos',) + tuple(X)
    kinds = [('position', [(None, ('here', P))] + [r for i in range(n) for r in (('+', ('go%d' % i, P)), ('-', ('come%d' % i, P)))])]
    for i in range(n):
        nb = [(j, int(-A[i][j])) for j in range(n) if j != i and A[i][j] != 0]
        # start: negate x_i, keep its sign pair and size
        xin = I(('U', 'V'), 'N'); xout = I(('V', 'U'), 'N')
        Pin = ('pos',) + tuple(xin if k == i else X[k] for k in range(n))
        Pout = ('pos',) + tuple(xout if k == i else X[k] for k in range(n))
        kinds.append(('start%d' % i, [('-', ('go%d' % i, Pin)), ('+', ('w%d' % i, ('sg', 'U', 'V'), Pout, 'N'))]))
        # steps: one unit of x_i, sign (t f) adds c to each neighbour, (f t) subtracts c
        for sign, cases in (((t, f), plus_cases), ((f, t), minus_cases)):
            combos = [[]]
            for j, c in nb:
                combos = [cb + [(j, p, r)] for cb in combos for p, r in cases(c, 'N%d' % j)]
            for cb in combos:
                pin = list(X); pout = list(X)
                for j, p, r in cb: pin[j] = p; pout[j] = r
                kinds.append(('step%d' % i, [('-', ('w%d' % i, ('sg',) + sign, ('pos',) + tuple(pin), S('M'))),
                                             ('+', ('w%d' % i, ('sg',) + sign, ('pos',) + tuple(pout), 'M'))]))
        # done: hand the position on
        kinds.append(('done%d' % i, [('-', ('w%d' % i, ('sg', 'U', 'V'), P, z)), ('+', ('come%d' % i, P))]))
    return kinds

def follow(kinds, ray, cnt):
    """Partner of a ground ray among the kinds: exactly one, or an error. Returns (kind index, ray index, subst)."""
    hits = []
    for k, (name, rays) in enumerate(kinds):
        for j, r in enumerate(rays):
            if r[0] is None or r[0] == ray[0] or r[1][0] != ray[1][0]: continue
            s = unify(ren(r[1], 'n'), ray[1], {})
            if s is not None: hits.append((k, j, s))
    cnt['partners'] = max(cnt.get('partners', 0), len(hits))
    assert len(hits) == 1, (ray, [kinds[h[0]][0] for h in hits])
    return hits[0]

def mirror_step(kinds, P, i, cnt):
    """Run mirror i from ground position P through its chain of stars; return (new position, stars used)."""
    ray = ('+', ('go%d' % i, P)); stars = 0
    while True:
        k, j, s = follow(kinds, ray, cnt)
        name, rays = kinds[k]
        if name == 'position':
            return subst(ren(rays[0][1], 'n'), s)[1], stars
        stars += 1
        other = [r for jj, r in enumerate(rays) if jj != j][0]
        ray = (other[0], subst(ren(other[1], 'n'), s))

def by_mirror_steps(ms, L):
    kinds = design(ms); n = len(ms) + 1; A = cartan(ms)
    start = ('pos',) + tuple(mk(1) for _ in range(n))
    seen = {start}; frontier = [(start, None)]; ball = [1]; cnt = {}; chain = []
    for _ in range(L - 1):
        nxt = []
        for P, arr in frontier:
            for i in range(n):
                if i == arr: continue
                Q, st = mirror_step(kinds, P, i, cnt); chain.append(st)
                x = [val(v) for v in P[1:]]; y = [x[jj] - A[i][jj] * x[i] for jj in range(n)]
                assert [val(v) for v in Q[1:]] == y          # the chain computes the mirror exactly
                if Q not in seen: seen.add(Q); nxt.append((Q, i))
        frontier = nxt; ball.append(len(seen))
    return ball, len(kinds), cnt['partners'], max(chain), sum(chain) / len(chain)

def by_stars(ms, Nmax):
    """Positions within N stars instead of N mirror steps. A mirror step on counter x_i takes
    |x_i| + 2 stars (start, one step per unit, done), as the chains above do; least cost by Dijkstra."""
    import heapq
    A = cartan(ms); n = len(A); start = (1,) * n; dist = {start: 0}; pq = [(0, start)]
    while pq:
        d, x = heapq.heappop(pq)
        if d > dist[x]: continue
        for i in range(n):
            nd = d + abs(x[i]) + 2
            if nd > Nmax: continue
            y = tuple(int(x[j] - A[i][j] * x[i]) for j in range(n))
            if nd < dist.get(y, float('inf')): dist[y] = nd; heapq.heappush(pq, (nd, y))
    ds = sorted(dist.values())
    return [sum(1 for v in ds if v <= N) for N in range(Nmax + 1)]

def cartan_growth(ms, L):
    A = cartan(ms); n = len(A); R = []
    for i in range(n):
        M = np.eye(n, dtype=np.int64)
        for j in range(n): M[i, j] -= A[i, j]
        R.append(M)
    I0 = np.eye(n, dtype=np.int64); seen = {I0.tobytes()}; fr = [I0]; ball = [1]
    for _ in range(L - 1):
        nx = []
        for M in fr:
            for Sm in R:
                Y = M @ Sm; key = Y.tobytes()
                if key not in seen: seen.add(key); nx.append(Y)
        fr = nx; ball.append(len(seen))
    return ball

if __name__ == '__main__':
    import time
    for ms, L in (((4, 3, 3), 18), ((4, 3, 4), 15), ((4, 3, 6), 13)):
        t0 = time.time()
        ball, nk, part, mx, avg = by_mirror_steps(ms, L)
        ref = cartan_growth(ms, L)
        print(list(ms), 'star kinds:', nk, '| most partners of a ray:', part,
              '| stars per mirror step: up to', mx, ', mean', round(avg, 1), '|', round(time.time() - t0, 1), 's')
        print('   by mirror steps:', ball)
        print('   Cartan         :', ref, '| equal:', ball == ref)
    import math
    for ms, N in (((4, 3, 4), 400), ((4, 3, 6), 400)):
        b = by_stars(ms, N)
        print(list(ms), 'positions within N stars:', [(k, b[k]) for k in (25, 50, 100, 200, 400)],
              '| log2 b(2N)/b(N):', [round(math.log2(b[2 * k] / b[k]), 2) for k in (25, 50, 100, 200)])

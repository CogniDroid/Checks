# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3, "Which tests tell the two readings apart" (the mirrors bullet).

# Mirror tests for the cube's groups, read by constellations (Triangle Grid, section 3,
# "Which tests tell the two readings apart"): positions reached within n stars, as in
# Self-Duality 21's "Swaps and counters together", against the exact growth of the groups.
# Signed counters: (int (sg U V) N), zero (o o), positive (t f), negative (f t), size N in s.
#  [4,3,3] = B4: position (pos A B C D), start (1,2,3,4); s0 negates A (swap of the sign pair),
#           s1, s2, s3 swap neighbours. One star kind.
#  [4,3,4] = C~3: signed affine windows, N = 7 (Bjorner-Brenti ch. 8); position (pos A B C),
#           start (1,2,3); s0 negates A, s1, s2 swap neighbours, s3 sends C to 7 - C
#           (10 local cases, one star kind each).
import os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, '..', 'engine', 'eng_exec.py')).read())

def compatible(r1, r2):
    if r1[1][0] != r2[1][0]: return False
    if r1[0] is None and r2[0] is None: return True
    return r1[0] is not None and r2[0] is not None and r1[0] != r2[0]
def ground(t): return (not isvar(t)) and all(ground(a) for a in t[1:])
def positions_by_stars(kinds, start, nmax):
    states = set(); frontier = []
    for k, (h, rs) in enumerate(kinds):
        s = unify(h, start, {})
        if s is not None:
            st = (k, start, None); states.add(st); frontier.append((st, s))
    assert len(frontier) == 1, 'start must match exactly one star kind'
    seen = {start}; counts = [1]
    for _ in range(1, nmax):
        nxt = []
        for (k, pos, arr), s in frontier:
            for j, r in enumerate(kinds[k][1]):
                if j == arr: continue
                ri = (r[0], subst(r[1], s))
                for k2, (h2, rs2) in enumerate(kinds):
                    for j2, r2 in enumerate(rs2):
                        if not compatible(ri, r2): continue
                        s2 = unify(ri[1], ren(r2[1], 'n'), {})
                        if s2 is None: continue
                        np_ = subst(ren(h2, 'n'), s2)
                        if not ground(np_): continue
                        st = (k2, np_, j2)
                        if st in states: continue
                        states.add(st); nxt.append((st, unify(h2, np_, {}))); seen.add(np_)
        frontier = nxt; counts.append(len(seen))
    return counts

z, o, t, f = ('z',), ('o',), ('t',), ('f',)
def S(x): return ('s', x)
def sk(k, x):
    for _ in range(k): x = S(x)
    return x
def I(sign, mag): return ('int', ('sg',) + sign, mag)
ZERO = I((o, o), z)
def mk(n): return ZERO if n == 0 else I((t, f) if n > 0 else (f, t), sk(abs(n), z))
def plus_cases(k, v):
    cs = [(ZERO, I((t, f), sk(k, z))), (I((t, f), v), I((t, f), sk(k, v)))]
    for m in range(1, k): cs.append((I((f, t), sk(m, z)), I((t, f), sk(k - m, z))))
    cs.append((I((f, t), sk(k, z)), ZERO))
    cs.append((I((f, t), sk(k, S(v))), I((f, t), S(v))))
    return cs
def flip(x): return ('int', ('sg', x[1][2], x[1][1]), x[2])
def G(name): return I(('U' + name, 'V' + name), 'N' + name)   # any counter, with its sign pair open

def mirror(tag, a, b): return [(None, (tag, a, b)), (None, (tag, b, a))]
def design_b4(gens=('s0', 's1', 's2', 's3')):
    A, B, C, D = G('A'), 'B', 'C', 'D'
    P = ('pos', A, B, C, D); rays = []
    if 's0' in gens: rays += mirror('r0', P, ('pos', flip(A), B, C, D))
    if 's1' in gens: rays += mirror('r1', P, ('pos', B, A, C, D))
    if 's2' in gens: rays += mirror('r2', P, ('pos', A, C, B, D))
    if 's3' in gens: rays += mirror('r3', P, ('pos', A, B, D, C))
    return [(('here', P), rays)]
def design_c3(gens=('s0', 's1', 's2', 's3'), N=7):
    kinds = []
    for q, q7 in plus_cases(N, 'NC'):            # C = flip(q), and 7 - C = q + 7
        A, B, C = G('A'), 'B', flip(q)
        P = ('pos', A, B, C); rays = []
        if 's0' in gens: rays += mirror('r0', P, ('pos', flip(A), B, C))
        if 's1' in gens: rays += mirror('r1', P, ('pos', B, A, C))
        if 's2' in gens: rays += mirror('r2', P, ('pos', A, C, B))
        if 's3' in gens: rays += mirror('r3', P, ('pos', A, B, q7))
        kinds.append((('here', P), rays))
    return kinds
def start(*xs): return ('here', ('pos',) + tuple(mk(x) for x in xs))

# exact growth of the reflection groups, from integer Cartan matrices (as in the mirror test)
def cartan(ms):
    n = len(ms) + 1; A = np.zeros((n, n), dtype=np.int64)
    for i in range(n): A[i, i] = 2
    pair = {3: (-1, -1), 4: (-1, -2), 6: (-1, -3)}
    for i, m in enumerate(ms):
        a, b = pair[m]; A[i, i + 1] = a; A[i + 1, i] = b
    return A
def growth(ms, L, drop=()):
    A = cartan(ms); n = len(A); R = []
    for i in range(n):
        if i in drop: continue
        M = np.eye(n, dtype=np.int64)
        for j in range(n): M[i, j] -= A[i, j]
        R.append(M)
    I0 = np.eye(n, dtype=np.int64); seen = {I0.tobytes()}; fr = [I0]; ball = [1]
    for _ in range(L - 1):
        nx = []
        for M in fr:
            for Sm in R:
                X = M @ Sm; key = X.tobytes()
                if key not in seen: seen.add(key); nx.append(X)
        fr = nx; ball.append(len(seen))
    return ball

# plain check of the window form of C~3, without stars
def window_growth(L, N=7, gens=(0, 1, 2, 3)):
    def act(w, g):
        a, b, c = w
        return {0: (-a, b, c), 1: (b, a, c), 2: (a, c, b), 3: (a, b, N - c)}[g]
    seen = {(1, 2, 3)}; fr = [(1, 2, 3)]; ball = [1]
    for _ in range(L - 1):
        nx = []
        for w in fr:
            for g in gens:
                v = act(w, g)
                if v not in seen: seen.add(v); nx.append(v)
        fr = nx; ball.append(len(seen))
    return ball

if __name__ == '__main__':
    L = {'b4': 19, 'c3': 17}
    names = ['s0', 's1', 's2', 's3']
    print('[4,3,3] Cartan :', growth((4, 3, 3), L['b4']))
    print('[4,3,3] stars  :', positions_by_stars(design_b4(), start(1, 2, 3, 4), L['b4']))
    print('[4,3,4] Cartan :', growth((4, 3, 4), L['c3']))
    print('[4,3,4] window :', window_growth(L['c3']))
    print('[4,3,4] stars  :', positions_by_stars(design_c3(), start(1, 2, 3), L['c3']))
    print('controls: one mirror left out (stars | Cartan)')
    for d in range(4):
        g = tuple(x for i, x in enumerate(names) if i != d)
        print('  [4,3,3] without', names[d], positions_by_stars(design_b4(g), start(1, 2, 3, 4), 14)[-1],
              growth((4, 3, 3), 14, drop=(d,))[-1])
        print('  [4,3,4] without', names[d], positions_by_stars(design_c3(g), start(1, 2, 3), 14)[-1],
              growth((4, 3, 4), 14, drop=(d,))[-1])

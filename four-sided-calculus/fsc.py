# Refers to: Four-Sided Calculus: First Draft, section 8 (crossings and cut).

import sys, itertools
from functools import lru_cache
sys.setrecursionlimit(20000)
def At(p, s): return ('a', p, s % 4)
def Nd(k, L, R): return ('n', k % 4, L, R)
def shift(F, j):
    if F[0] == 'a': return ('a', F[1], (F[2] + j) % 4)
    return ('n', (F[1] + j) % 4, shift(F[2], j), shift(F[3], j))
def size(F): return 1 if F[0] == 'a' else size(F[2]) + size(F[3])
def ssize(S): return sum(size(f) for f in S)
def key(S): return tuple(sorted(S))
def leaves(F): return [(F[1], F[2])] if F[0] == 'a' else leaves(F[2]) + leaves(F[3])
def submultisets(rest):
    n = len(rest); seen = set()
    for mask in range(1 << n):
        a = tuple(rest[i] for i in range(n) if mask >> i & 1)
        if a in seen: continue
        seen.add(a)
        yield a, tuple(rest[i] for i in range(n) if not mask >> i & 1)
def make_prover(K=(), B=8, H=14, cache=200000):
    @lru_cache(maxsize=cache)
    def pr(S, h):
        if h == 0 or ssize(S) > B: return False
        if len(S) == 2 and S[0][0] == 'a' and S[1][0] == 'a' and S[0][1] == S[1][1] \
           and (S[0][2] - S[1][2]) % 4 == 2:
            return True
        for i, F in enumerate(S):
            if i and S[i - 1] == F: continue
            rest = S[:i] + S[i + 1:]
            if F[0] == 'n':
                L, R = F[2], F[3]
                if F[1] >= 2:
                    if pr(key(rest + (L, R)), h - 1): return True
                else:
                    for a, b in submultisets(rest):
                        if pr(key(a + (L,)), h - 1) and pr(key(b + (R,)), h - 1): return True
            for k in K:
                if pr(key(S + (shift(F, k),)), h - 1): return True
        return False
    f = lambda S: pr(key(S), H)
    f.clear = pr.cache_clear
    return f
def formulas_upto(n, atoms=('p',)):
    FS = {1: [At(a, s) for a in atoms for s in range(4)]}
    for m in range(2, n + 1):
        FS[m] = [Nd(k, L, R) for j in range(1, m) for L in FS[j] for R in FS[m - j] for k in range(4)]
    return FS
def sequents(FS, maxn):
    out = []
    for parts in [(1,),(2,),(3,),(4,),(1,1),(1,2),(1,3),(2,2),(1,1,1),(1,1,2),(1,1,1,1)]:
        if sum(parts) > maxn: continue
        from collections import Counter
        cnt = Counter(parts); groups = []
        for s, c in sorted(cnt.items()):
            groups.append(list(itertools.combinations_with_replacement(range(len(FS[s])), c)))
        for combo in itertools.product(*groups):
            S = []
            for (s, c), idx in zip(sorted(cnt.items()), combo):
                S += [FS[s][i] for i in idx]
            out.append(key(S))
    return out

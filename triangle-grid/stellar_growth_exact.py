# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns); follows
# stellar_growth.py, whose counts above 30 steps are estimates from the growth rate.
# Exact counts with whole numbers. Every closed diagram of m stars is a closed walk of length m up to rotation, so
# the closed walks of length m that start and end in the start's bin, divided by m, are a lower bound for the
# closed diagrams of exactly m stars. For the journey (the path's steps until it first lands back in its start's
# bin, at step r(k)) this is computed for m = r(k). Where the graph is small the total of closed diagrams of at most
# r(k) stars is computed exactly, as a check of how rough the estimate is near growth rate 1.
# Predictions, stated before the run:
#  X1. the exact lower bound at m = r(k) is above 10^100 for sqrt2 - 1 and (sqrt5 - 1)/2 at 12 digits, and its
#      power of ten is within 6 of the estimate of stellar_growth.py (1033 and 234);
#  X2. near growth rate 1 the estimate is far too low: for sqrt2 - 1 at 7 digits (estimate about 1) the exact total
#      is at least the 42 loops the path lives.
# Added on 28 Dec, before the rerun, on the suspicion that X1's estimates (1033, 234) came from growth rates a
# power method got wrong at 12 digits (see stellar_growth.py). X1 stays judged against them. New prediction:
#  X3. with the growth rate from the eigenvalues, the estimate r*log10(rho) - log10(r) sits above the exact lower
#      bound by about the start bin's share of long walks (stellar_gathering.py: 10^-3.5 to 10^-3.9): the gap is
#      between 2.5 and 5 powers of ten for sqrt2 - 1 and (sqrt5 - 1)/2 at 12 digits and e - 2 at 11.
# X3 failed: the eigenvalues gave the same growth rates, and the gaps stayed 22.6 and 23.7 (2.2 for e - 2). The gap
# is not the growth rate and not the start's place (stellar_gathering.py); open.
import os
import numpy as np
from decimal import Decimal, getcontext, ROUND_FLOOR
from math import gcd, log10
HERE = os.path.dirname(os.path.abspath(__file__))
getcontext().prec = 90
PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
DIRS = {'sqrt2 - 1': Decimal(2).sqrt() - 1, '(sqrt5 - 1)/2': (Decimal(5).sqrt() - 1) / 2,
        'e - 2': Decimal(1).exp() - 2, 'pi - 3': PI - 3}
S = 10 ** 78
def alpha_of(s):
    t = 2 * s / (1 - s)
    return int(((t - int(t)) * S).to_integral_value(rounding=ROUND_FLOOR))
def dist(A, d):
    e = d * A % S
    return min(e, S - e)
def first(A, k_shift):
    d = 1
    while dist(A, d) * 2 ** k_shift >= S: d += 1
    return d
def binof(x, M): return ((x * M + S // 2) // S) % M
def journey(name, k):
    A = alpha_of(DIRS[name]); M = 2 ** k; r = first(A, k + 1)
    bs = [binof(n * A % S, M) for n in range(r + 1)]
    E = sorted(set(zip(bs, bs[1:])))
    nodes = sorted({u for e in E for u in e}); ix = {u: i for i, u in enumerate(nodes)}
    return r, bs, [(ix[u], ix[v]) for u, v in E], len(nodes), ix[bs[0]]
def walks_from(E, V, s, m):
    cur = [0] * V; cur[s] = 1; back = []
    for _ in range(m):
        new = [0] * V
        for u, v in E:
            if cur[u]: new[v] += cur[u]
        cur = new; back.append(cur[s])
    return back
def phi(n): return sum(1 for i in range(1, n + 1) if gcd(i, n) == 1)
def digits10(n): return len(str(n)) - 1
def rho_dense(E, V):
    Am = np.zeros((V, V))
    for u, v in E: Am[u, v] = 1
    return max(abs(np.linalg.eigvals(Am)))
out = []; ok = {1: True, 2: True, 3: True}; bad = {1: [], 2: [], 3: []}
def line(s): out.append(s); print(s, flush=True)
for name, k, est in (('sqrt2 - 1', 12, 1033), ('(sqrt5 - 1)/2', 12, 234), ('e - 2', 11, 306)):
    r, bs, E, V, s0 = journey(name, k)
    w = walks_from(E, V, s0, r)[-1]
    lb = w // r
    line('%s at %d digits: r = %d; closed walks of length r through the start bin: a %d-digit number; '
         'closed diagrams of exactly r stars at least 10^%d (estimate 10^%d)' % (name, k, r, len(str(w)), digits10(lb), est))
    if name != 'e - 2' and not (digits10(lb) > 100 and abs(digits10(lb) - est) <= 6):
        ok[1] = False; bad[1].append('%s: 10^%d vs 10^%d' % (name, digits10(lb), est))
    rho = rho_dense(E, V); est2 = r * log10(rho) - log10(r); gap = est2 - (log10(w) - log10(r))
    line('   growth rate from the eigenvalues %.9f; estimate 10^%.1f; gap to the exact lower bound %.2f powers of ten'
         % (rho, est2, gap))
    if not (2.5 <= gap <= 5): ok[3] = False; bad[3].append('%s gap %.2f' % (name, gap))
for name, k, lived in (('sqrt2 - 1', 7, 42), ('sqrt2 - 1', 8, 153)):
    r, bs, E, V, s0 = journey(name, k)
    tr = [0] * (r + 1)
    for s in range(V):
        for m, c in enumerate(walks_from(E, V, s, r), start=1): tr[m] += c
    total = 0
    for m in range(1, r + 1):
        x = sum(phi(m // d) * tr[d] for d in range(1, m + 1) if m % d == 0)
        assert x % m == 0
        total += x // m
    line('%s at %d digits: r = %d; closed diagrams of at most r stars, exactly: %d (about 10^%d); loops the path lives: %d'
         % (name, k, r, total, digits10(total), lived))
    if k == 7 and total < lived: ok[2] = False; bad[2].append('total %d below %d' % (total, lived))
line('')
for k in (1, 2, 3):
    line('X%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'stellar_growth_exact.txt'), 'w') as f:
    f.write('\n'.join(out) + '\n')

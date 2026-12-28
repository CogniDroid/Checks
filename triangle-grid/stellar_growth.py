# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns); the idea of a
# point that finds itself again further on (27 Dec 2026, not yet in a document); follows stellar_blending.py.
# How fast the consequences multiply. With heights blended to k binary digits (as in stellar_blending.py), the
# steps of the path form a graph on bins; its closed diagrams (in Eng's reading and in Girard's completeness with
# loops) are its closed walks counted up to rotation, as stellar_blending.py checked for k <= 3. Their number grows
# like rho^m with the size m, rho the largest eigenvalue of the graph's adjacency matrix (its growth rate).
# The journey: the path's steps until it first lands back in its start's bin, at step r(k). The full blend: every
# bin with both its steps (c = floor(2^k alpha) and c + 1 bins). The loops the path lives itself: its closed
# stretches, pairs i < j <= r(k) with the points i and j in one bin.
# Predictions, stated before the run:
#  C1. (by hand, standard) the journey's graph is one closed walk, so every bin reaches every other; its growth
#      rate rho_J is exactly 1 when the path shares no bin before its return (c(k) = r(k): the only consequences
#      are its own return, wound around), and rho_J > 1 otherwise;
#  C2. (by hand) the full blend grows at exactly rho_F = 2 at every precision and in every direction (every bin has
#      two ways out and two ways in), and its closed walks of length m number exactly
#      M * sum of C(m, I*M - m*c) over whole I with 0 <= I*M - m*c <= m (checked for k <= 6, m <= 16);
#  C3. (sure) 1 <= rho_J <= 2;
#  C4. (guess) log2(rho_J) is close to the share s of the journey's bins that have two ways out: within 0.15,
#      for k = 4..12, sqrt2 - 1 and (sqrt5 - 1)/2;
#  C5. (guess) within the length of the path's own life (closed diagrams of at most r(k) stars) the journey's
#      constellation holds more than 10^100 consequences for sqrt2 - 1 and (sqrt5 - 1)/2 at 12 digits, while the
#      path itself lives at most r(k)(r(k) + 1)/2 loops.
# Counts above 30 steps are estimates from the growth rate (about d * rho^m / m for the largest m <= r(k) that is a
# multiple of the graph's period d); counts up to 30 steps are exact.
# Rerun on 28 Dec: the first run took the growth rate of graphs with more than 2,100 bins (sqrt2 - 1 and
# (sqrt5 - 1)/2 at 12 digits) from a power method, suspected of stopping early; all growth rates now come from the
# eigenvalues (the power method is kept only as the control at 11 digits). Prediction for the rerun, stated before
# it: at 12 digits the growth rate is between 1.500 and 1.508 for sqrt2 - 1 and between 1.092 and 1.100 for
# (sqrt5 - 1)/2. It failed: the eigenvalues give 1.515738 and 1.105338, as the power method did; the suspicion
# was wrong and the results are unchanged. The estimates of counts above 30 steps assume the counts already grow
# like rho^m; at these lengths that is not established (see stellar_growth_exact.py).
import os
from decimal import Decimal, getcontext, ROUND_FLOOR
from math import gcd, comb, log10, log2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
getcontext().prec = 90
PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
DIRS = {
    'sqrt2 - 1': Decimal(2).sqrt() - 1,
    '(sqrt5 - 1)/2': (Decimal(5).sqrt() - 1) / 2,
    'e - 2': Decimal(1).exp() - 2,
    'pi - 3': PI - 3,
}
S = 10 ** 78
INF = float('inf')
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
def adjacency(E):
    adj = {}
    for u, v in E: adj.setdefault(u, set()).add(v)
    return adj
def cycle_through(adj, s, best=INF):
    if s in adj.get(s, ()): return 1
    seen = {s}; frontier = [s]; dd = 0
    while frontier:
        dd += 1
        if dd >= best: return None
        nxt = []
        for u in frontier:
            for v in adj.get(u, ()):
                if v == s: return dd
                if v not in seen: seen.add(v); nxt.append(v)
        frontier = nxt
    return None
def girth(E):
    adj = adjacency(E); best = INF
    for s in sorted({u for e in E for u in e}):
        c = cycle_through(adj, s, best)
        if c is not None and c < best: best = c
    return best
def full(A, k, cap=512):
    M = 2 ** k; c = A * M // S
    seen = set(); x = 0; b = binof(0, M); n = 0
    while len(seen) < 2 * M and n < cap * M:
        x = (x + A) % S; b2 = binof(x, M); seen.add((b, b2)); b = b2; n += 1
    return c, seen
def index(E):
    nodes = sorted({u for e in E for u in e}); ix = {u: i for i, u in enumerate(nodes)}
    src = np.array([ix[u] for u, v in E]); dst = np.array([ix[v] for u, v in E])
    return len(nodes), src, dst
def rho_dense(E):
    V, src, dst = index(E); Am = np.zeros((V, V)); Am[src, dst] = 1
    return max(abs(np.linalg.eigvals(Am)))
def rho_power(E, tol=1e-13, cap=400000):
    V, src, dst = index(E); x = np.full(V, 1.0 / V); lam = 0.0; still = 0
    for it in range(cap):
        y = np.bincount(dst, weights=x[src], minlength=V) + x      # (A + I) x, primitive
        new = y.sum(); x = y / new
        still = still + 1 if abs(new - lam) < tol else 0
        lam = new
        if still >= 200: break
    return lam - 1, it
def rho(E):
    V = len({u for e in E for u in e})
    return (rho_dense(E), 'eig')   # every graph here has at most 4096 bins
def period(E):
    adj = adjacency(E); s = min(adj); lev = {s: 0}; fr = [s]
    while fr:
        nx = []
        for u in fr:
            for v in adj.get(u, ()):
                if v not in lev: lev[v] = lev[u] + 1; nx.append(v)
        fr = nx
    d = 0
    for u, v in E: d = gcd(d, lev[u] + 1 - lev[v])
    return abs(d)
def trace_pow(E, d):
    adj = adjacency(E); tot = 0
    for s in {u for e in E for u in e}:
        cur = {s: 1}
        for _ in range(d):
            nx = {}
            for u, w in cur.items():
                for v in adj.get(u, ()): nx[v] = nx.get(v, 0) + w
            cur = nx
        tot += cur.get(s, 0)
    return tot
def phi(n): return sum(1 for i in range(1, n + 1) if gcd(i, n) == 1)
def necklaces_upto(E, r):
    tr = {d: trace_pow(E, d) for d in range(1, r + 1)}
    return sum(sum(phi(m // d) * tr[d] for d in range(1, m + 1) if m % d == 0) // m for m in range(1, r + 1))
def binom_walks(c, M, m):
    return M * sum(comb(m, I * M - m * c) for I in range(0, m + 2) if 0 <= I * M - m * c <= m)

out = []; ok = {k: True for k in range(1, 6)}; bad = {k: [] for k in range(1, 6)}
def fail(k, msg): ok[k] = False; bad[k].append(msg)
def line(s): out.append(s); print(s, flush=True)
line('Stellar growth: how fast the closed diagrams multiply, heights blended to k binary digits')
for name, sv in DIRS.items():
    A = alpha_of(sv)
    line('')
    line(name)
    line('   k     r  bins  c(k)  share s  rho_J   log2 rho_J  |log2-s|  period  consequences <= r   lived loops | full: rows rho_F')
    for k in range(1, 13):
        M = 2 ** k; r = first(A, k + 1)
        bs = [binof(n * A % S, M) for n in range(r + 1)]
        E = set(zip(bs, bs[1:])); adj = adjacency(E); V = len(adj)
        cj = girth(E)
        s = sum(1 for u in adj if len(adj[u]) == 2) / V
        rj, how = rho(E); d = period(E)
        counts = {}
        for b in bs: counts[b] = counts.get(b, 0) + 1
        lived = sum(n * (n - 1) // 2 for n in counts.values())
        if r <= 30:
            cons = necklaces_upto(E, r); cons_s = 'exactly %d' % cons
        else:
            mstar = (r // d) * d
            x = mstar * log10(rj) + log10(d) - log10(mstar) if rj > 1 + 1e-9 else log10(r // cj)
            cons_s = 'about 10^%.0f' % x
            if name in ('sqrt2 - 1', '(sqrt5 - 1)/2') and k == 12 and not x > 100: fail(5, '%s: 10^%.1f' % (name, x))
        if lived > r * (r + 1) // 2: fail(5, '%s k=%d lived %d' % (name, k, lived))
        if (abs(rj - 1) < 1e-9) != (cj == r): fail(1, '%s k=%d rho %.12f c=%s r=%d' % (name, k, rj, cj, r))
        if not (1 - 1e-9 <= rj <= 2 + 1e-9): fail(3, '%s k=%d rho %.6f' % (name, k, rj))
        gap = abs(log2(rj) - s)
        if name in ('sqrt2 - 1', '(sqrt5 - 1)/2') and k >= 4 and gap > 0.15:
            fail(4, '%s k=%d log2 rho %.3f share %.3f' % (name, k, log2(rj), s))
        c, seen = full(A, k)
        rows = {}
        for u, v in seen: rows[u] = rows.get(u, 0) + 1
        cols = {}
        for u, v in seen: cols[v] = cols.get(v, 0) + 1
        rowsok = len(seen) == 2 * M and set(rows.values()) == {2} and set(cols.values()) == {2}
        if not rowsok: fail(2, '%s k=%d not every bin with two ways out and in' % (name, k))
        rf = rho_dense(seen) if M <= 256 else 2.0
        if abs(rf - 2) > 1e-9: fail(2, '%s k=%d rho_F %.12f' % (name, k, rf))
        if k <= 6:
            for m in range(1, 17):
                if trace_pow(seen, m) != binom_walks(c, M, m): fail(2, '%s k=%d m=%d' % (name, k, m))
        line('  %2d %5d %5d %5s %7.3f %9.6f %9.3f %9.3f %6d  %-18s %8d | %s %s'
             % (k, r, V, cj, s, rj, log2(rj), gap, d, cons_s, lived, 'all 2' if rowsok else 'no',
                ('%.9f' % rf) if M <= 256 else '2 (rows)'))
line('')
# the power method against the dense eigenvalues where both run
for name, sv in DIRS.items():
    A = alpha_of(sv); k = 11; M = 2 ** k; r = first(A, k + 1)
    bs = [binof(n * A % S, M) for n in range(r + 1)]; E = set(zip(bs, bs[1:]))
    if len({u for e in E for u in e}) > 30:
        a = rho_dense(E); b, it = rho_power(E)
        line('control k=11 %s: eigenvalues %.12f, power method %.12f (%d steps)' % (name, a, b, it))
        if abs(a - b) > 1e-8: fail(3, 'power method off for %s: %.12f vs %.12f' % (name, a, b))
line('')
for k in range(1, 6):
    line('C%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:6]) + (' ...' if len(bad[k]) > 6 else '')))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'stellar_growth.txt'), 'w') as f:
    f.write('\n'.join(out) + '\n')

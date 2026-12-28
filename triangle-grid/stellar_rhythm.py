# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns); follows
# stellar_growth_exact.py and stellar_gathering.py: loops through the start bin at the path's own length r came out
# 22.6 (sqrt2 - 1) and 23.7 (golden) powers of ten below rho^r times the start's share, and the start's place does
# not explain it. Reading under test: the gap is about when, not where.
# A closed walk of m steps winds a whole number of times round the circle of heights; each step moves c or c + 1
# bins (M = 2^k bins, c = floor(M*alpha)). The point itself takes the big step (c + 1) at the rate f = J0/r over its
# journey, so it closes exactly at r. A typical long walk of the blended constellation takes it at its own rate mu,
# measured exactly as the share of walks of length 2r + 1 whose middle step is a big one. Its speed in turns per step
# is v = (c + mu)/M. Normalised count: n(m) = log10(closed walks of length m through the start bin) - m*log10(rho),
# rho the growth rate (from the eigenvalues, stellar_growth_exact.py). d(m) = distance of m*v to the nearest whole
# number of turns. Window: every m from r - 400 to r + 400.
# Predictions, stated before the run (sqrt2 - 1 and (sqrt5 - 1)/2 at 12 digits unless said otherwise):
#  R1. the walks' own rate differs from the point's: |mu - f| >= 0.02;
#  R2. the normalised counts swing by at least 10 powers of ten across the window;
#  R3. they follow the walks' rhythm: the length with the largest n(m) has d(m) among the 5 smallest in the window,
#      and n(m) falls as d(m) grows (rank correlation of n and d at most -0.8);
#  R4. the peak sits at least 15 powers of ten above n(r);
#  R5. at the peak the count comes within 3 powers of ten of the start's share (the gap closes at the walks' rhythm);
#  R6. (contrast) for e - 2 at 11 digits, where the gap was only 2.2, n(r) is within 3 powers of ten of the peak.
import os
from decimal import Decimal, getcontext, ROUND_FLOOR
from math import log10
HERE = os.path.dirname(os.path.abspath(__file__))
getcontext().prec = 90
DIRS = {'sqrt2 - 1': Decimal(2).sqrt() - 1, '(sqrt5 - 1)/2': (Decimal(5).sqrt() - 1) / 2,
        'e - 2': Decimal(1).exp() - 2}
RHO = {'sqrt2 - 1': 1.515738350, '(sqrt5 - 1)/2': 1.105337668, 'e - 2': 1.322258759}   # stellar_growth_exact.py
S = 10 ** 78
W = 400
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
def walks(E, V, m, ending):
    cur = [1] * V
    for _ in range(m):
        new = [0] * V
        if ending:
            for u, v in E: new[v] += cur[u]
        else:
            for u, v in E: new[u] += cur[v]
        cur = new
    return cur
def closed_through(E, V, s, mmax):
    cur = [0] * V; cur[s] = 1; back = [1]
    for _ in range(mmax):
        new = [0] * V
        for u, v in E:
            if cur[u]: new[v] += cur[u]
        cur = new; back.append(cur[s])
    return back
def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i]); rk = [0] * len(x)
    for pos, i in enumerate(order): rk[i] = pos
    return rk
def spearman(x, y):
    rx, ry = ranks(x), ranks(y); n = len(x); mx = (n - 1) / 2
    num = sum((a - mx) * (b - mx) for a, b in zip(rx, ry)); den = sum((a - mx) ** 2 for a in rx)
    return num / den
out = []; ok = {k: True for k in range(1, 7)}; bad = {k: [] for k in range(1, 7)}
def fail(k, msg): ok[k] = False; bad[k].append(msg)
def line(s): out.append(s); print(s, flush=True)
for name, k in (('sqrt2 - 1', 12), ('(sqrt5 - 1)/2', 12), ('e - 2', 11)):
    A = alpha_of(DIRS[name]); M = 2 ** k; r = first(A, k + 1); c = A * M // S
    bs = [binof(n * A % S, M) for n in range(r + 1)]
    big = lambda a, b: (b - a) % M == (c + 1) % M
    J0 = sum(1 for a, b in zip(bs, bs[1:]) if big(a, b)); I0, rem = divmod(r * c + J0, M)
    assert rem == 0
    Eb = sorted(set(zip(bs, bs[1:])))
    nodes = sorted({u for e in Eb for u in e}); ix = {u: i for i, u in enumerate(nodes)}
    E = [(ix[u], ix[v]) for u, v in Eb]; V = len(nodes); s0 = ix[bs[0]]
    wend = walks(E, V, r, True); wstart = walks(E, V, r, False)
    allsum = sum(wend[ix[u]] * wstart[ix[v]] for u, v in Eb)
    bigsum = sum(wend[ix[u]] * wstart[ix[v]] for u, v in Eb if big(u, v))
    mu = (bigsum * 10 ** 15 // allsum) / 1e15; f = J0 / r
    tot = sum(a * b for a, b in zip(wend, wstart)); share0 = log10(wend[s0] * wstart[s0]) - log10(tot)
    vv = (c + mu) / M; lr = log10(RHO[name])
    cl = closed_through(E, V, s0, r + W)
    ms = [m for m in range(r - W, r + W + 1) if cl[m] > 0]
    n = {m: log10(cl[m]) - m * lr for m in ms}
    d = {m: abs(m * vv - round(m * vv)) for m in ms}
    mpk = max(ms, key=lambda m: n[m]); dr = sorted(d[m] for m in ms)
    rank_d = dr.index(d[mpk]); rs = spearman([n[m] for m in ms], [d[m] for m in ms])
    swing = n[mpk] - min(n.values())
    line('%s at %d digits: r = %d, M = %d, c = %d; the point: %d big steps, rate f = %.6f, %d whole turns at r'
         % (name, k, r, M, c, J0, f, I0))
    line('  the walks: big-step rate mu = %.6f; speed v = %.9f turns per step (the point %.9f); '
         'offset at r = %.4f turns = %.1f bins' % (mu, vv, I0 / r, d[r], d[r] * M))
    line('  closed walks through the start, m = %d..%d (%d of %d lengths nonzero): normalised count at r %.2f, '
         'peak %.2f at m = %d (d = %.5f, rank %d), lowest %.2f; swing %.2f; start share 10^%.2f; '
         'rank correlation of n and d %.3f' % (r - W, r + W, len(ms), 2 * W + 1, n[r], n[mpk], mpk, d[mpk], rank_d,
                                                 min(n.values()), swing, share0, rs))
    top = sorted(ms, key=lambda m: -n[m])[:8]
    line('  highest lengths: ' + ', '.join('%d (n %.1f, d %.4f)' % (m, n[m], d[m]) for m in top))
    if k == 12:
        if abs(mu - f) < 0.02: fail(1, '%s |mu - f| = %.4f' % (name, abs(mu - f)))
        if swing < 10: fail(2, '%s swing %.2f' % (name, swing))
        if rank_d > 4 or rs > -0.8: fail(3, '%s rank %d, correlation %.3f' % (name, rank_d, rs))
        if n[mpk] - n[r] < 15: fail(4, '%s peak above r by %.2f' % (name, n[mpk] - n[r]))
        if abs(n[mpk] - share0) > 3: fail(5, '%s peak %.2f, share %.2f' % (name, n[mpk], share0))
    else:
        if n[mpk] - n[r] > 3: fail(6, '%s peak above r by %.2f' % (name, n[mpk] - n[r]))
    line('')
for k in range(1, 7):
    line('R%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'stellar_rhythm.txt'), 'w') as fh:
    fh.write('\n'.join(out) + '\n')

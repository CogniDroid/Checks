# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns); follows
# stellar_growth_exact.py, where loops through the start bin came out 23 to 24 powers of ten rarer than the
# growth-rate estimate over all bins. Reading under test: the start sits on a long single track, away from where
# the branching gathers.
# Exact whole-number counts, no estimates. For each bin s of the journey's graph (the path's steps, heights blended
# to k binary digits, until the path first lands back in its start's bin at step r), share(s) = (walks of length r
# ending at s) * (walks of length r starting at s) / (all walks of length 2r): the share of long walks, long
# consequences, that pass through s at their middle step.
# a = steps along the start's single track ahead until a bin with two ways out; b = steps behind until a bin with
# two ways in.
# Predictions, stated before the run:
#  Y1. for sqrt2 - 1 and (sqrt5 - 1)/2 at 12 digits the start bin's share is below 10^-20 (the gap of
#      stellar_growth_exact is the start's own weight); for e - 2 at 11 digits it is above 10^-8;
#  Y2. at 12 digits (sqrt2 - 1, golden) the start bin ranks in the lowest 1% of the journey's bins by share;
#  Y3. (the reading under test) the start sits on a long single track: a + b >= 50, and (a + b) * log10(rho) makes up
#      at least half of the start's shortfall below the median bin (in powers of ten);
#  Y4. (sure, by construction: no point of the path lands in the start's bin before step r) the start bin has
#      exactly one way in and one way out.
# The growth rate is taken from the eigenvalues; the shares are exact counts and do not depend on it.
import os
from decimal import Decimal, getcontext, ROUND_FLOOR
from math import log10
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
getcontext().prec = 90
DIRS = {'sqrt2 - 1': Decimal(2).sqrt() - 1, '(sqrt5 - 1)/2': (Decimal(5).sqrt() - 1) / 2,
        'e - 2': Decimal(1).exp() - 2}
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
def rho_dense(E, V):
    Am = np.zeros((V, V))
    for u, v in E: Am[u, v] = 1
    return max(abs(np.linalg.eigvals(Am)))
out = []; ok = {k: True for k in range(1, 5)}; bad = {k: [] for k in range(1, 5)}
def fail(k, msg): ok[k] = False; bad[k].append(msg)
def line(s): out.append(s); print(s, flush=True)
for name, k in (('sqrt2 - 1', 12), ('(sqrt5 - 1)/2', 12), ('e - 2', 11)):
    A = alpha_of(DIRS[name]); M = 2 ** k; r = first(A, k + 1)
    bs = [binof(n * A % S, M) for n in range(r + 1)]
    Eb = sorted(set(zip(bs, bs[1:])))
    nodes = sorted({u for e in Eb for u in e}); ix = {u: i for i, u in enumerate(nodes)}
    E = [(ix[u], ix[v]) for u, v in Eb]; V = len(nodes); s0 = ix[bs[0]]
    outs = [[] for _ in range(V)]; ins = [[] for _ in range(V)]
    for u, v in E: outs[u].append(v); ins[v].append(u)
    wend = walks(E, V, r, True); wstart = walks(E, V, r, False)
    prod = [a * b for a, b in zip(wend, wstart)]; tot = sum(prod)
    lt = log10(tot)
    share = [(log10(p) - lt) if p else float('-inf') for p in prod]
    srt = sorted(share); med = srt[V // 2]
    rank = sum(1 for x in share if x < share[s0]) / V
    a = 0; x = s0
    while len(outs[x]) == 1 and a <= V: x = outs[x][0]; a += 1
    b = 0; x = s0
    while len(ins[x]) == 1 and b <= V: x = ins[x][0]; b += 1
    rho = rho_dense(E, V)
    track = (a + b) * log10(rho); short = med - share[s0]
    line('%s at %d digits: r = %d, bins %d, growth rate %.6f' % (name, k, r, V, rho))
    line('  start bin: ways in %d, out %d; share of long walks through it 10^%.2f; median bin 10^%.2f; '
         'highest 10^%.2f; rank %.4f (share of bins below it)' % (len(ins[s0]), len(outs[s0]), share[s0], med, srt[-1], rank))
    line('  single track: %d steps ahead to a bin with two ways out, %d behind to a bin with two ways in; '
         '(a + b) * log10(rho) = %.2f of the shortfall %.2f below the median' % (a, b, track, short))
    sectors = {}
    for i, u in enumerate(nodes):
        sc = round(16 * u / M) % 16
        sectors.setdefault(sc, []).append((share[i], len(outs[i]) == 2))
    line('  by height (16 sectors centred on multiples of 1/16; the start is at height 0, sector 0):')
    for sc in range(16):
        L = sectors.get(sc, [])
        if not L: line('    sector %2d: no bins' % sc); continue
        vals = sorted(v for v, _ in L)
        line('    sector %2d: %4d bins, %4d with two ways out, median share 10^%7.2f, highest 10^%7.2f'
             % (sc, len(L), sum(1 for _, t in L if t), vals[len(vals) // 2], vals[-1]))
    if k == 12 and not share[s0] < -20: fail(1, '%s share 10^%.2f' % (name, share[s0]))
    if k == 11 and not share[s0] > -8: fail(1, '%s share 10^%.2f' % (name, share[s0]))
    if k == 12 and not rank < 0.01: fail(2, '%s rank %.4f' % (name, rank))
    if k == 12 and not (a + b >= 50 and track >= short / 2): fail(3, '%s a+b=%d, track %.2f of %.2f' % (name, a + b, track, short))
    if len(ins[s0]) != 1 or len(outs[s0]) != 1: fail(4, '%s ways in %d out %d' % (name, len(ins[s0]), len(outs[s0])))
    line('')
for k in range(1, 5):
    line('Y%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'stellar_gathering.txt'), 'w') as f:
    f.write('\n'.join(out) + '\n')

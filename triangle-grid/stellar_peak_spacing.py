# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns, section 4,
# "They come back at their own rhythm", where why the peaks recur at near-return distances is Open); follows
# stellar_rhythm.py, whose counts and the walks' speed v it recomputes the same way (helpers copied from it).
# Reading under test (Claude's): a closed walk of m steps must wind a whole number of turns, and the walks drift at
# their own speed v turns per step, so the counts peak where m*v is near a whole number (stellar_rhythm.py R3). The
# lengths m with ||m v|| < delta are the return times of the rotation by v to a small window, and those are spaced by
# its near-return distances. So the peak spacings would be the near-return distances of v, the walks' rotation, not of
# alpha, the point's; they agree with alpha's only as far as v and alpha share their continued fraction.
# v is used as an exact fraction, (c + bigsum/allsum)/M. Window: every m from r - 400 to r + 400.
# Predictions, stated before the run (sqrt2 - 1 and (sqrt5 - 1)/2 at 12 digits, e - 2 at 11):
#  Q1. (Established: Slater 1950, return times of a rotation to an interval) for delta = 0.002, 0.005, 0.01, 0.02 the
#      lengths in the window with ||m v|| < delta have consecutive gaps of at most three values, and when there are
#      three the largest is the sum of the other two;
#  Q2. each gap value is the denominator of a convergent or an intermediate fraction of v;
#  Q3. each gap value is also such a denominator for alpha (v and alpha agree far enough at these sizes);
#  Q4. the eight lengths with the highest counts all have ||m v|| < 0.02;
#  Q5. 169 (sqrt2 - 1), 141 (e - 2) and 72 (golden) are convergent denominators of both v and alpha; 161 (golden) is an
#      intermediate denominator of both and a convergent of neither.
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

from fractions import Fraction
def cf_frac(x, terms=40):
    out = []
    while len(out) < terms:
        a = x.numerator // x.denominator; out.append(a); x = x - a
        if x == 0: break
        x = 1 / x
    return out
def dens(a):
    """convergent denominators and intermediate denominators of [a0; a1, ...]"""
    conv, inter = [], []; qm, q0 = 0, 1
    for an in a[1:]:
        for j in range(1, an): inter.append(qm + j * q0)
        qm, q0 = q0, an * q0 + qm; conv.append(q0)
    return conv, inter
out = []; ok = {k: True for k in range(1, 6)}; bad = {k: [] for k in range(1, 6)}
def fail(k, msg): ok[k] = False; bad[k].append(msg)
def line(s): out.append(s); print(s, flush=True)
EXPECT = {'sqrt2 - 1': ([169], []), '(sqrt5 - 1)/2': ([72], [161]), 'e - 2': ([141], [])}
for name, k in (('sqrt2 - 1', 12), ('(sqrt5 - 1)/2', 12), ('e - 2', 11)):
    A = alpha_of(DIRS[name]); M = 2 ** k; r = first(A, k + 1); c = A * M // S
    bs = [binof(n * A % S, M) for n in range(r + 1)]
    big = lambda a, b: (b - a) % M == (c + 1) % M
    Eb = sorted(set(zip(bs, bs[1:])))
    nodes = sorted({u for e in Eb for u in e}); ix = {u: i for i, u in enumerate(nodes)}
    E = [(ix[u], ix[v]) for u, v in Eb]; V = len(nodes); s0 = ix[bs[0]]
    wend = walks(E, V, r, True); wstart = walks(E, V, r, False)
    allsum = sum(wend[ix[u]] * wstart[ix[v]] for u, v in Eb)
    bigsum = sum(wend[ix[u]] * wstart[ix[v]] for u, v in Eb if big(u, v))
    v = (c + Fraction(bigsum, allsum)) / M
    lr = log10(RHO[name])
    cl = closed_through(E, V, s0, r + W)
    ms = [m for m in range(r - W, r + W + 1) if cl[m] > 0]
    n = {m: log10(cl[m]) - m * lr for m in ms}
    def dv(m):
        x = m * v; return float(abs(x - round(x)))
    av = cf_frac(v); aa = cf_frac(Fraction(A, S))
    cv, iv = dens(av); ca, ia = dens(aa)
    agree = 0
    while agree < min(len(cv), len(ca)) and cv[agree] == ca[agree]: agree += 1
    line('%s at %d digits: r = %d; v = %.12f, alpha = %.12f, |v - alpha| = %.3e' % (name, k, r, float(v), A / S, float(abs(v - Fraction(A, S)))))
    line('  convergent denominators of v: %s' % cv[:10])
    line('  convergent denominators of alpha: %s' % ca[:10])
    line('  they agree for the first %d (up to %d)' % (agree, cv[agree - 1] if agree else 0))
    for delta in (0.002, 0.005, 0.01, 0.02):
        R = [m for m in range(r - W, r + W + 1) if dv(m) < delta]
        gaps = sorted(set(b - a for a, b in zip(R, R[1:])))
        line('  delta %.3f: %d lengths, gaps %s' % (delta, len(R), gaps))
        if len(gaps) > 3 or (len(gaps) == 3 and gaps[2] != gaps[0] + gaps[1]): fail(1, '%s delta %s gaps %s' % (name, delta, gaps))
        for g in gaps:
            if g not in cv and g not in iv: fail(2, '%s gap %d' % (name, g))
            if g not in ca and g not in ia: fail(3, '%s gap %d' % (name, g))
    top = sorted(ms, key=lambda m: -n[m])[:8]
    line('  highest lengths: ' + ', '.join('%d (d %.4f)' % (m, dv(m)) for m in sorted(top)))
    if any(dv(m) >= 0.02 for m in top): fail(4, '%s %s' % (name, [(m, round(dv(m), 4)) for m in top if dv(m) >= 0.02]))
    cexp, iexp = EXPECT[name]
    for q in cexp:
        if q not in cv or q not in ca: fail(5, '%s %d not a convergent of both' % (name, q))
    for q in iexp:
        if q in cv or q in ca or q not in iv or q not in ia: fail(5, '%s %d not intermediate-only for both' % (name, q))
    line('')
for k in range(1, 6): line('Q%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:6])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'stellar_peak_spacing.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

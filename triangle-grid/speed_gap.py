# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 4, "The peaks recur at the walks' own
# near-return distances", and its Still-open question why the walks' own speed v comes so close to alpha; follows
# stellar_rhythm.py and stellar_peak_spacing.py.
# Reading by hand (Claude's): each step moves c or c + 1 of the M = 2^k bins. The point takes the big step at the
# rate f = J0/r over its journey, so its speed there is (c + f)/M = I0/r, within 1/(2^(k+1) r) of alpha; the walks
# take it at their own rate mu, so v = (c + mu)/M. Hence v - I0/r = (mu - f)/M exactly: v sits in the same bin as
# alpha, off by the difference of the two rates times the bin width. Two numbers that close share their continued
# fraction up to denominators of about sqrt(1/|v - alpha|) = sqrt(M/|mu - f|).
# Here mu is the limit rate, the big-step share of the measure of maximal entropy (Parry): for the Perron vectors
# u A = rho u, A w = rho w of the journey's graph, the edge i -> j has weight u_i w_j; computed by power iteration on
# A + I in floating point (stellar_rhythm.py measured it on walks of length 2r + 1 instead).
# Cases: sqrt2 - 1, (sqrt5 - 1)/2, e - 2 and pi - 3, k = 8..13.
# Predictions, stated before the run:
#  S1. at the three cases of stellar_rhythm.py (sqrt2 and golden at 12 digits, e - 2 at 11), mu agrees with the value
#      measured there within 0.002;
#  S2. |v - alpha| equals |mu - f|/M within 5 % in every case where the journey's graph is not a single cycle (for a
#      single cycle mu = f and v = I0/r, sharing alpha's convergents up to r);
#  S3. (a guess on the rule of thumb) the last convergent denominator shared by v and alpha, q*, lies below
#      sqrt(1/|v - alpha|), and alpha's next convergent denominator lies above it, in at least 80 % of those cases;
#  S4. (a guess) |mu - f| lies between 0.001 and 0.2 in every such case, so the shared range grows roughly like sqrt(M).
import os, math
import numpy as np
from decimal import Decimal, getcontext, ROUND_FLOOR
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
getcontext().prec = 90
PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
DIRS = {'sqrt2 - 1': Decimal(2).sqrt() - 1, '(sqrt5 - 1)/2': (Decimal(5).sqrt() - 1) / 2,
        'e - 2': Decimal(1).exp() - 2, 'pi - 3': PI - 3}
MEASURED = {('sqrt2 - 1', 12): 0.559517, ('(sqrt5 - 1)/2', 12): 0.884437, ('e - 2', 11): 0.351851}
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
def conv_dens_frac(x, nmax=30):
    out = []; qm, q0 = 0, 1
    for _ in range(nmax):
        a = x.numerator // x.denominator; x = x - a
        if _ > 0: qm, q0 = q0, a * q0 + qm; out.append(q0)
        if x == 0: break
        x = 1 / x
    return out
def perron(src, dst, V, iters=50000, tol=1e-13):
    w = np.ones(V); u = np.ones(V)
    for it in range(iters):
        w2 = w.copy(); np.add.at(w2, src, w[dst]); w2 /= w2.sum()
        u2 = u.copy(); np.add.at(u2, dst, u[src]); u2 /= u2.sum()
        dw = np.abs(w2 - w).max(); du = np.abs(u2 - u).max(); w, u = w2, u2
        if dw < tol and du < tol: break
    return u, w, it
out = []; ok = {k: True for k in range(1, 5)}; bad = {k: [] for k in range(1, 5)}
def fail(k, m): ok[k] = False; bad[k].append(m)
def line(s): out.append(s); print(s, flush=True)
line('   case                 k     r    mu        f        mu-f      |v-alpha|   (mu-f)/M   sqrt(1/|v-a|)  q*   next')
s3_tot = 0; s3_ok = 0
for name, s in DIRS.items():
    A = alpha_of(s); ca = conv_dens_frac(Fraction(A, S))
    for k in range(8, 14):
        M = 2 ** k; r = first(A, k + 1); c = A * M // S
        bs = [binof(n * A % S, M) for n in range(r + 1)]
        J0 = sum(1 for a, b in zip(bs, bs[1:]) if (b - a) % M == (c + 1) % M)
        I0, rem = divmod(r * c + J0, M); assert rem == 0
        Eb = sorted(set(zip(bs, bs[1:])))
        nodes = sorted({x for e in Eb for x in e}); ix = {x: i for i, x in enumerate(nodes)}
        src = np.array([ix[a] for a, b in Eb]); dst = np.array([ix[b] for a, b in Eb]); V = len(nodes)
        f = J0 / r
        single = all(sum(1 for a, b in Eb if a == x) == 1 for x in nodes)
        if single:
            mu = f; its = 0
        else:
            u, w, its = perron(src, dst, V)
            wt = u[src] * w[dst]
            big = np.array([(b - a) % M == (c + 1) % M for a, b in Eb])
            mu = float(wt[big].sum() / wt.sum())
        v = (c + mu) / M; alpha = A / S
        gap = abs(v - alpha)
        if (name, k) in MEASURED and abs(mu - MEASURED[(name, k)]) > 0.002: fail(1, '%s k=%d mu %.6f' % (name, k, mu))
        if single:
            line('   %-18s %3d %6d  single cycle: mu = f = %.6f, v = I0/r' % (name, k, r, f)); continue
        pred = abs(mu - f) / M
        if abs(gap - pred) > 0.05 * pred: fail(2, '%s k=%d gap %.3e pred %.3e' % (name, k, gap, pred))
        cv = conv_dens_frac(Fraction(v))
        sh = 0
        while sh < min(len(cv), len(ca)) and cv[sh] == ca[sh]: sh += 1
        qstar = ca[sh - 1] if sh else 1; nxt = ca[sh] if sh < len(ca) else None
        bound = math.sqrt(1 / gap)
        s3_tot += 1
        if qstar < bound and (nxt is None or nxt > bound): s3_ok += 1
        if not (0.001 <= abs(mu - f) <= 0.2): fail(4, '%s k=%d |mu-f| %.5f' % (name, k, abs(mu - f)))
        line('   %-18s %3d %6d  %.6f  %.6f  %+.5f  %.3e   %.3e   %9.1f  %5d %6s'
             % (name, k, r, mu, f, mu - f, gap, pred, bound, qstar, nxt))
if s3_tot and s3_ok < 0.8 * s3_tot: fail(3, '%d of %d' % (s3_ok, s3_tot))
line('')
line('S3: q* < sqrt(1/|v - alpha|) < next in %d of %d cases' % (s3_ok, s3_tot))
for k in range(1, 5): line('S%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:6])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'speed_gap.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

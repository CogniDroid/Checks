# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns, section 4,
# "Blending" and "Renormalise, then run again"); the word "corenormalisation" (28 Dec 2026), read here (Claude's
# reading) as the reverse of renormalising: refining, one more binary digit at a time; follows stellar_blending.py
# and stellar_renormalising.py.
# At k digits the full blend of a direction returns at the least denominator of a fraction in the bin
# B(k) = [c/M, (c+1)/M], M = 2^k, c = floor(M*alpha) (stellar_blending.py B6, proved by hand). Call that fraction F(k).
# One more digit halves the bin: B(k+1) lies inside B(k).
# Predictions, stated before the run, for the four directions of angles_returns.py (k = 1..40, where c >= 1) and the
# tiny angle (k = 33..70, where c >= 1):
#  C1. (by hand) F(k) lies on the Stern-Brocot path to alpha: alpha lies strictly between the two Farey parents of F(k)
#      (F(k) is the first fraction of the tree in B(k), and B(k) holds alpha);
#  C2. refining only goes down that path: the denominator of F(k+1) is at least that of F(k), and F(k+1) = F(k) or
#      a descendant of it (by hand: B(k+1) lies inside B(k));
#  C3. F(k) is a convergent or an intermediate fraction of alpha, (p_(n-1) + j p_n)/(q_(n-1) + j q_n), 1 <= j <=
#      a_(n+1), found from the continued fraction of alpha directly: the standard step "the Stern-Brocot path to alpha
#      is its convergents and intermediate fractions", checked here on every F(k), not proved;
#  (First run: C3 failed only because the script dropped the first partial quotient a_1 before testing; fixed,
#  predictions untouched.)
#  C4. refining never reaches past the point's own nearer return: the denominator of F(k) is at most r(k), the point's
#      first return closer than half a bin (stellar_blending.py B3, the shadow is never later), for k = 1..20.
import os
from decimal import Decimal, getcontext, ROUND_FLOOR
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
getcontext().prec = 90
PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
def tan_small(x): return x + x ** 3 / 3 + 2 * x ** 5 / 15 + 17 * x ** 7 / 315
DIRS = {
    'sqrt2 - 1': (Decimal(2).sqrt() - 1, range(1, 41)),
    '(sqrt5 - 1)/2': ((Decimal(5).sqrt() - 1) / 2, range(1, 41)),
    'e - 2': (Decimal(1).exp() - 2, range(1, 41)),
    'pi - 3': (PI - 3, range(1, 41)),
    'tiny angle': (tan_small(PI / 180 * Decimal('1e-8')) / Decimal(3).sqrt(), range(33, 71)),
}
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
def cf(A, terms=60):
    out = []; xn, xd = S, A
    while xd and len(out) < terms:
        a = xn // xd; out.append(a); xn, xd = xd, xn - a * xd
    return out
def simplest(lo, hi):
    n = lo.numerator // lo.denominator
    if n == lo: return Fraction(n)
    if n + 1 <= hi: return Fraction(n + 1)
    return n + 1 / simplest(1 / (hi - n), 1 / (lo - n))
def parents(f):
    p, q = f.numerator, f.denominator
    if q == 1: return Fraction(p - 1), (Fraction(1, 0) if False else None)
    b = pow(p, -1, q); a = (p * b - 1) // q
    return Fraction(a, b), Fraction(p - a, q - b)
def on_path(f, A):
    lo, hi = parents(f)
    x = Fraction(A, S)
    return lo < x and (hi is None or x < hi)
def conv_or_inter(f, a):
    p, q = f.numerator, f.denominator
    pm, qm, p0, q0 = 1, 0, 0, 1          # (p_-1, q_-1), (p_0, q_0) for alpha = [0; a1, a2, ...]
    for an in a:                          # an = a_(n+1)
        if (q - qm) % q0 == 0:
            j = (q - qm) // q0
            if 1 <= j <= an and p == pm + j * p0: return True
        pm, qm, p0, q0 = p0, q0, an * p0 + pm, an * q0 + qm
        if qm > q: break
    return False
out = []; ok = {k: True for k in range(1, 5)}; bad = {k: [] for k in range(1, 5)}
def fail(k, msg): ok[k] = False; bad[k].append(msg)
def line(s): out.append(s); print(s, flush=True)
line('Stellar refining: one more binary digit at a time; F(k) = least-denominator fraction in the bin of alpha')
for name, (s, ks) in DIRS.items():
    A = alpha_of(s); a = cf(A)
    line('')
    line('%s: alpha = %.12e, continued fraction [0; %s, ...]' % (name, A / S, ', '.join(map(str, a[:9]))))
    prev = None; row = []
    for k in ks:
        M = 2 ** k; c = A * M // S
        if c < 1: continue
        F = simplest(Fraction(c, M), Fraction(c + 1, M))
        if not on_path(F, A): fail(1, '%s k=%d F=%s' % (name, k, F))
        if prev is not None and (F.denominator < prev.denominator or not (F == prev or on_path(F, A))):
            fail(2, '%s k=%d F=%s after %s' % (name, k, F, prev))
        if not conv_or_inter(F, a): fail(3, '%s k=%d F=%s' % (name, k, F))
        if k <= 20:
            r = first(A, k + 1)
            if F.denominator > r: fail(4, '%s k=%d F=%s r=%d' % (name, k, F, r))
        row.append('%d:%s' % (k, F)); prev = F
    for i in range(0, len(row), 8): line('  ' + '  '.join(row[i:i + 8]))
line('')
for k in range(1, 5): line('C%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:6])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'stellar_refining.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

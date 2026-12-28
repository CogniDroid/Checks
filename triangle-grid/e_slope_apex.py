# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 4 (near-returns) and section 1 (the field);
# follows passing_corners.py, where P6 failed: the first 15 near-returns of the e - 2 line (s = e - 2, slope
# t = 2s/(1 - s)) came near copies of the starting triangle only through a base corner, never an apex.
# Argument by hand, stated before the run:
#  (a) with c = (e + 1)/(e - 1) = coth(1/2) = [2; 6, 10, 14, ...] (Euler), e = (c + 1)/(c - 1), so
#      t = 2(e - 2)/(3 - e) = (3 - c)/(c - 2). Write c - 2 = 1/x, x = [6; 10, 14, 18, ...]; then t = x - 1 =
#      [5; 10, 14, 18, ...]: a_0 = 5 and a_n = 4n + 6 for n >= 1.
#  (b) a near-return (q_n, p_n) (convergent p_n/q_n of t) sits at a copy's apex exactly when q_n - p_n = 0 (mod 3)
#      (the kind moves on by a - b, passing_corners.py P1). d_n = q_n - p_n mod 3 obeys d_n = a_n d_(n-1) + d_(n-2), with
#      a_n = n (mod 3), d_0 = 1 - 5 = 2, d_1 = 10 - 51 = 1. So d = 2, 1, 1, 1, 2, 2, 2, 1, 1, 1, 2, 2, ...: from n = 3
#      a cycle of 6 (the state (n mod 3, d_(n-1), d_n) at n = 9 is the one at n = 3), never 0.
# Predictions:
#  A1. the continued fraction of t is [5; 10, 14, 18, ..., 4n + 6, ...] for n <= 200;
#  A2. d_n is never 0 for n <= 200, and follows the cycle of (b) from n = 3;
#  A3. the corner met at each near-return, read off the field itself (as in passing_corners.py), is bottom right for
#      d_n = 1 and bottom left for d_n = 2, for n <= 200: the e - 2 line never comes near its own apex at a near-return.
#  (First run: A2 failed only because the cycle in the code was copied from (b) starting at the wrong place;
#  fixed to d_3..d_8 = 1, 2, 2, 2, 1, 1, the sequence of (b) unchanged.)
#  Not covered: the points near the line that are not records (intermediate fractions), which can sit at an apex.
import os
from fractions import Fraction
from math import factorial
HERE = os.path.dirname(os.path.abspath(__file__))
def b3(i, j): return (i - j) % 3 != 1
def odd_corner(t):
    bl, br, ap = t
    if bl == br != ap: return 'apex'
    if br == ap != bl: return 'BL'
    if bl == ap != br: return 'BR'
def up_at_apex(q): i, j = q; return (b3(i, j - 1), b3(i + 1, j - 1), b3(i, j))
K = 800
e = sum(Fraction(1, factorial(k)) for k in range(K))     # error below 1/K!, about 10^-1977
t = 2 * (e - 2) / (3 - e)
a = []; x = t
for _ in range(201):
    q = x.numerator // x.denominator; a.append(q); x = 1 / (x - q)
out = []; ok = {1: True, 2: True, 3: True}; bad = {1: [], 2: [], 3: []}
def fail(k, m): ok[k] = False; bad[k].append(m)
def line(s): out.append(s); print(s, flush=True)
want = [5] + [4 * n + 6 for n in range(1, 201)]
if a != want: fail(1, 'first difference at n = %d' % next(n for n in range(201) if a[n] != want[n]))
line('continued fraction of t: [%d; %s, ...]' % (a[0], ', '.join(map(str, a[1:12]))))
pm, qm, p_, q_ = 1, 0, a[0], 1; conv = [(q_, p_)]
for an in a[1:]:
    pm, qm, p_, q_ = p_, q_, an * p_ + pm, an * q_ + qm; conv.append((q_, p_))
lastq = conv[-1][0]
line('q_200 has %d digits; |t - p_200/q_200| q_200^2 = %.3f (a convergent must give < 1)' % (len(str(lastq)), float(abs(t - Fraction(conv[-1][1], lastq)) * lastq * lastq)))
d = [(qq - pp) % 3 for qq, pp in conv]
cycle = [1, 2, 2, 2, 1, 1]   # d_3 .. d_8, as in (b)
if 0 in d: fail(2, 'd = 0 at n = %s' % [n for n in range(201) if d[n] == 0][:5])
if d[:3] != [2, 1, 1] or any(d[n] != cycle[(n - 3) % 6] for n in range(3, 201)): fail(2, 'cycle broken')
corners = [odd_corner(up_at_apex((1 + qq, pp))) for qq, pp in conv]
for n in range(201):
    if corners[n] != {1: 'BR', 2: 'BL'}.get(d[n]): fail(3, 'n = %d: d %d corner %s' % (n, d[n], corners[n]))
line('d_n, n = 0..23: %s' % ' '.join(map(str, d[:24])))
line('corners, n = 0..23: %s' % ' '.join(corners[:24]))
line('counts over n = 0..200: %s' % {c: corners.count(c) for c in ('apex', 'BL', 'BR')})
line('')
for k in (1, 2, 3): line('A%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:5])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'e_slope_apex.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

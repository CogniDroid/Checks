# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns); the idea of a
# point that sets off at a tiny angle and finds itself again further on (27 Dec 2026, not yet in a document).
# A grid point is a*(1, 0) + b*(1/2, sqrt3/2), a and b whole. A direction theta is set by s = tan(theta)/sqrt3; in grid
# coordinates the line through the origin is b*(1 - s) = 2*a*s, of slope t = 2s/(1 - s).
# Predictions, stated before the run (Established mathematics; the script is a control):
#  1. the direction meets a grid point again exactly when s is rational; for s = m/n the first point met is
#     (n - m, 2m) divided by their greatest common divisor (s = 1 is the vertical direction, a = 0);
#  2. the grid points closer to the line than every point with a smaller a (distance proportional to |b - a t|) sit
#     exactly at the denominators of the continued fraction of t (best approximations of the second kind, Lagrange);
#  3. the heights a*t mod 1, a = 0..N-1, where the line crosses the grid lines, leave at most three gap lengths for
#     every N, and when there are three the largest is the sum of the other two (three-gap theorem, Steinhaus).
# Exact arithmetic: 80-digit decimals, turned into a fraction whose error is far below what the checks can see.
from decimal import Decimal, getcontext
from fractions import Fraction
from math import gcd
getcontext().prec = 80
PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
def tan_small(x):  # series, for the tiny angle only
    return x + x ** 3 / 3 + 2 * x ** 5 / 15 + 17 * x ** 7 / 315
SQ3 = Decimal(3).sqrt()
tiny = PI / 180 * Decimal('1e-8')
DIRS = {
    'sqrt2 - 1': Decimal(2).sqrt() - 1,
    '(sqrt5 - 1)/2': (Decimal(5).sqrt() - 1) / 2,
    'e - 2': Decimal(1).exp() - 2,
    'pi - 3': PI - 3,
    '0.00000001 degrees': tan_small(tiny) / SQ3,
}
RATIONAL = {'30 degrees, s = 1/3': Fraction(1, 3), 's = 1/2': Fraction(1, 2), 's = 2/5': Fraction(2, 5),
            '60 degrees, s = 1': Fraction(1, 1)}

def first_return(s):
    m, n = s.numerator, s.denominator
    a, b = n - m, 2 * m
    g = gcd(a, b); a, b = a // g, b // g
    on_line = b * (n - m) == 2 * a * m
    # nothing smaller on the line: every solution is a whole multiple of (a, b)
    smaller = [(x, y) for x in range(-abs(a) - 2, abs(a) + 3) for y in range(0, abs(b) + 1)
               if (x, y) != (0, 0) and y * (n - m) == 2 * x * m and (abs(x) + y) < (abs(a) + b)]
    return (a, b), on_line, smaller

def cf(x, limit=10 ** 30):
    terms, p0, q0, p1, q1 = [], 0, 1, 1, 0
    while True:
        k = int(x)
        p0, q0, p1, q1 = p1, q1, k * p1 + p0, k * q1 + q0
        if q1 > limit: break
        terms.append(k)
        frac = x - k
        if frac == 0: break
        x = 1 / frac
    return terms

def convergents(terms):
    out, p0, q0, p1, q1 = [], 0, 1, 1, 0
    for k in terms:
        p0, q0, p1, q1 = p1, q1, k * p1 + p0, k * q1 + q0
        out.append(Fraction(p1, q1))
    return out

def records(T, A):
    best, rec = None, []
    for a in range(1, A + 1):
        d = abs(a * T - round(a * T))
        if best is None or d < best:
            best = d; rec.append(a)
    return rec

def gaps_ok(T, N):
    pts = sorted((a * T) % 1 for a in range(N))
    g = [pts[i + 1] - pts[i] for i in range(N - 1)] + [1 - pts[-1] + pts[0]]
    lengths = sorted(set(g))
    if len(lengths) > 3: return False, lengths
    if len(lengths) == 3 and lengths[2] != lengths[0] + lengths[1]: return False, lengths
    return True, lengths

if __name__ == '__main__':
    print('1. exact returns, rational directions')
    for name, s in RATIONAL.items():
        (a, b), on, smaller = first_return(s)
        print(f'   {name}: first grid point met (a, b) = ({a}, {b}), on the line: {on}, a smaller one: {smaller or "none"}')
    A, NMAX = 20000, 300
    for name, s in DIRS.items():
        t = 2 * s / (1 - s)
        terms = cf(t)
        conv = convergents(terms)
        T = conv[-1]   # denominator above 10^26: error below 10^-52
        print(f'\n{name}: s = {s:.20E}, t = {t:.20E}')
        print('   continued fraction of t:', terms[:16], '...' if len(terms) > 16 else '')
        qs = sorted({c.denominator for c in conv if c.denominator <= A})
        rec = records(T, A) if t > Decimal('1e-6') else None
        if rec is not None:
            print(f'2. near-return records up to a = {A}:', rec)
            print('   convergent denominators up to the same a:  ', qs, '| equal:', rec == qs)
        else:
            print('2. near-returns: t is too small to reach a near-return by stepping; convergent denominators:',
                  [c.denominator for c in conv[:6]])
        bad = [N for N in range(2, NMAX + 1) if not gaps_ok(T, N)[0]]
        three = sum(len(gaps_ok(T, N)[1]) == 3 for N in range(2, NMAX + 1))
        print(f'3. three gaps, N = 2..{NMAX}: failures {bad or "none"}; N with exactly three lengths: {three}')

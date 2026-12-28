# Refers to: renormalising a direction of the triangle grid by one step of Euclid (The Triangle Grid: Mirrors, Flips
# and Half-Turns, section 4, "Each step of Euclid is a change of grid"); the word "reconormalisation" (28 Dec 2026);
# follows stellar_returns.py and stellar_blending.py.
# Reconormalisation, as read here (Claude's reading of the word, not the author's): renormalise a direction by one
# step of Euclid, run the stellar test again (normalise), and compare with the test on the direction itself.
# The step: alpha = t mod 1 goes to alpha' = 1/alpha - a, a = floor(1/alpha) (the Gauss map: a change of the grid's
# basis by a whole-number matrix, then a swap of the two line families). For a rational alpha = p/q (1 <= p < q) it
# gives (q mod p)/p, so the walk p/q of stellar_returns.py becomes the walk (q mod p)/p.
# Exact walks, all 1 <= p < q <= 7 (unreduced too), Eng's reading and Girard's completeness with loops, up to N = 7
# stars. g = gcd(p, q), L = q/g (first return); after the step g', L' = p/g'.
# Predictions, stated before the run:
#  E1. the kind is kept: after the step every walk is again an exact return: at N = 7 Eng's reading gives only empty
#      stars, g'*floor(7/L') of them, and Girard's completeness with loops gives the same count;
#  E2. the number of loops is kept: g' = g (Euclid keeps the greatest common divisor);
#  E3. at one fixed size the run and the step do not commute: the walk after the step closes sooner, at L' = p/g < L,
#      so at N = L' it gives g results and the walk before the step gives none;
#  E4. with the size renormalised too, they agree: Eng's count of the walk at N = j*L equals that of the walk after
#      the step at N = j*L', both g*j, for every j with j*L <= 7;
#  (by hand, not run) renormalising a result changes nothing, since the results are empty stars; with E4, run then
#      renormalise equals renormalise, size included, then run. The counting walk stands for every irrational
#      direction, and the step keeps a direction irrational, so it is silent before and after.
# Blended walks (heights as k binary digits, as in stellar_blending.py), k = 1..12, for the four directions of
# angles_returns.py and the tiny angle 0.00000001 degrees. p_n/q_n are the convergents of alpha (n >= 1: p_1 = 1,
# q_1 = a_1).
#  F1. sqrt2 - 1 and (sqrt5 - 1)/2 (alpha = sqrt5 - 2) are fixed by the step (to 70 digits), so their journeys and full
#      blends are the same constellations before and after at every k: reconormalising them gives exactly the same
#      answer. e - 2, pi - 3 and the tiny angle are not fixed.
#  R1. (Established: the convergents of alpha' have denominators p_1, p_2, ...) the near-return records
#      of alpha' up to 20,000 steps are the numerators p_1, p_2, ... of alpha's convergents (a repeated 1 counted once).
#      For the tiny angle: 1, 3, 7, 10, 17, 27, 206, 233, 439, 2428, 5295, 7723 (from [0; 4961960058, 3, 2, 1, 1, 1, 7,
#      1, 1, 5, 2, 1, 7, ...]): after one step it comes near itself 3 cells out, not 4,961,960,058.
#  R2. (by hand) the point's own return of alpha' at k digits, r'(k), is p_n for the first n >= 1 with
#      ||q_n alpha|| < alpha * 2^(-k-1), because ||p_n alpha'|| = ||q_n alpha|| / alpha: renormalising once is the same
#      as blending alpha finer by the factor 1/alpha (for the tiny angle about 2^32), and the length of the return
#      becomes the numerator of the same near-return.
#  R3. (by hand, from the fact that the simplest fraction in an interval of positive numbers has both the least
#      denominator and the least numerator) the full-blend return of alpha' at k digits, c'(k) (by the formula of
#      stellar_blending.py B6 and by the shortest loop of the full-blend graph), equals the least numerator I of the
#      fractions in J(k) = [M/(aM + c' + 1), M/(aM + c')], the preimage under the step of the bin of alpha'
#      (M = 2^k, c' = floor(M alpha')); and that least numerator belongs to J's least-denominator fraction (found by
#      the continued-fraction algorithm for the simplest fraction in an interval; a scan was too slow for the tiny
#      angle, so the first run was stopped and this one changed, predictions untouched).
#  After the first full run R3 failed for pi - 3 at k = 5..8, only because the full blend was not complete within
#  512*M steps (alpha' is just above 1/32, so the bigger step is rare: about once in 4,700 steps); the limit was raised
#  to 10^5*M and completeness is now checked. Predictions untouched.
#  R4. the two orders differ: blend first, then step (I_B, the numerator of the simplest fraction in alpha's own bin
#      B = [c/M, (c+1)/M]), against step first, then blend (c'(k)): I_B <= c'(k) whenever J lies inside B (by hand),
#      and I_B differs from c'(k) for at least one k in each direction.
#  R5. the engines agree with plain graph counts after the step too: for e - 2, pi - 3 and the tiny angle, k = 1, 2,
#      3, journey and full blend of alpha', Eng's reading and Girard's completeness with loops give exactly the closed
#      walks counted up to rotation, for m <= 6 stars, only empty stars.
import os
from decimal import Decimal, getcontext, ROUND_FLOOR
from math import gcd
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
def load(rel):
    p = os.path.abspath(os.path.join(HERE, '..', rel))
    ns = {'__file__': p, '__name__': 'lib'}
    exec(open(p).read(), ns)
    return ns
ENG = load('engine/eng_exec.py')
GL = load('execution-order/girard_loops.py')
N = 7
out = []; ok = {}; bad = {}
KEYS = ['E1', 'E2', 'E3', 'E4', 'F1', 'R1', 'R2', 'R3', 'R4', 'R5']
for key in KEYS: ok[key] = True; bad[key] = []
def fail(key, msg): ok[key] = False; bad[key].append(msg)
def line(s): out.append(s); print(s, flush=True)

# ---- exact walks (as in stellar_returns.py)
def h(t): return ('h', t)
def z(r): return ('z%d' % r,)
def walk(p, q): return [[('-', h(z(r))), ('+', h(z((r + p) % q)))] for r in range(q)]
def eng_count(PHI, n):
    res, _ = ENG['execute'](PHI, n)
    return res.get((), 0), any(key != () for key in res)
def loop_count(PHI, n):
    D = GL['enum_complete'](PHI, [1] * len(PHI), n, GL['trivial'](PHI), {'h'})
    return len(D), any(d['actual'] for d in D)

line('Stellar renormalising: one step of Euclid, then the stellar test again')
line('')
line('Exact walks p/q -> (q mod p)/p, N = %d: Eng and loops counts before and after; E3 at N = L\'; E4 at j*L, j*L\'' % N)
for q in range(2, N + 1):
    for p in range(1, q):
        g = gcd(p, q); L = q // g
        p2 = q % p; g2 = gcd(p2, p); L2 = p // g2
        W = walk(p, q); W2 = walk(p2, p)
        c, o = eng_count(W, N); c2, o2 = eng_count(W2, N)
        l, lo = loop_count(W, N); l2, lo2 = loop_count(W2, N)
        if c != g * (N // L) or o or l != c: fail('E1', 'before %d/%d: Eng %d loops %d' % (p, q, c, l))
        if c2 != g2 * (N // L2) or o2 or lo2 or l2 != c2: fail('E1', 'after %d/%d: Eng %d loops %d' % (p2, p, c2, l2))
        if g2 != g: fail('E2', '%d/%d: g %d g\' %d' % (p, q, g, g2))
        a3, _ = eng_count(W, L2); b3, _ = eng_count(W2, L2)
        if not (b3 == g and a3 == 0): fail('E3', '%d/%d at N=%d: before %d after %d' % (p, q, L2, a3, b3))
        e4 = []
        for j in range(1, N // L + 1):
            x, _ = eng_count(W, j * L); y, _ = eng_count(W2, j * L2); e4.append((j, x, y))
            if not (x == y == g * j): fail('E4', '%d/%d j=%d: %d vs %d' % (p, q, j, x, y))
        line('  %d/%d -> %d/%d  g=%d L=%d | g\'=%d L\'=%d | N=7: Eng %d loops %d -> Eng %d loops %d | N=%d: %d -> %d | E4 %s'
             % (p, q, p2, p, g, L, g2, L2, c, l, c2, l2, L2, a3, b3, e4))

# ---- blended walks (helpers as in stellar_blending.py)
getcontext().prec = 90
PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
def tan_small(x): return x + x ** 3 / 3 + 2 * x ** 5 / 15 + 17 * x ** 7 / 315
SQ3 = Decimal(3).sqrt()
DIRS = {
    'sqrt2 - 1': Decimal(2).sqrt() - 1,
    '(sqrt5 - 1)/2': (Decimal(5).sqrt() - 1) / 2,
    'e - 2': Decimal(1).exp() - 2,
    'pi - 3': PI - 3,
    'tiny angle': tan_small(PI / 180 * Decimal('1e-8')) / SQ3,
}
S = 10 ** 78
INF = float('inf')
def alpha_dec(s):
    t = 2 * s / (1 - s)
    return t - int(t)
def scaled(x): return int((x * S).to_integral_value(rounding=ROUND_FLOOR))
def dist(A, d):
    e = d * A % S
    return min(e, S - e)
def convergents(A, qmax=10 ** 30):
    res = []; pm, qm, p0, q0 = 1, 0, 0, 1; xn, xd = S, A
    while xd:
        a = xn // xd
        pm, qm, p0, q0 = p0, q0, a * p0 + pm, a * q0 + qm
        if q0 > qmax: break
        res.append((p0, q0))
        xn, xd = xd, xn - a * xd
    return res
def first(A, k_shift, upto=10 ** 7):
    d = 1
    while dist(A, d) * 2 ** k_shift >= S:
        d += 1
        if d > upto: return None
    return d
def records(A, upto):
    best = None; rec = []
    for d in range(1, upto + 1):
        e = dist(A, d)
        if best is None or e < best: best = e; rec.append(d)
    return rec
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
def c_formula(c, M):
    m = 1
    while True:
        I = -(-m * c // M)
        if I * M <= m * (c + 1): return m, I
        m += 1
def least_num(lo_n, lo_d, hi_n, hi_d):
    """least numerator I of a fraction I/m in [lo_n/lo_d, hi_n/hi_d], with the least m for it"""
    I = 1
    while True:
        mlo = -(-I * hi_d // hi_n); mhi = I * lo_d // lo_n
        if mlo <= mhi: return I, mlo
        I += 1
def least_den(lo_n, lo_d, hi_n, hi_d):
    """the fraction of least denominator in [lo_n/lo_d, hi_n/hi_d] (positive), by the continued-fraction
    algorithm for the simplest fraction in an interval; returns (m, I)"""
    def simplest(lo, hi):
        n = lo.numerator // lo.denominator
        if n == lo: return Fraction(n)
        if n + 1 <= hi: return Fraction(n + 1)
        return n + 1 / simplest(1 / (hi - n), 1 / (lo - n))
    f = simplest(Fraction(lo_n, lo_d), Fraction(hi_n, hi_d))
    return f.denominator, f.numerator
def full(A, k, cap=10 ** 5):
    M = 2 ** k; c = A * M // S
    seen = set(); x = 0; b = binof(0, M); n = 0
    while len(seen) < 2 * M and n < cap * M:
        x = (x + A) % S; b2 = binof(x, M)
        seen.add((b, b2)); b = b2; n += 1
    return seen
def journey(A, k):
    M = 2 ** k; r = first(A, k + 1)
    bs = [binof(n * A % S, M) for n in range(r + 1)]
    return set(zip(bs, bs[1:]))
def digits(b, k):
    t = ('e',)
    for ch in reversed(format(b, '0%db' % k)): t = ('c', ('d' + ch,), t)
    return t
def constellation(E, k):
    return [[('-', ('h', digits(b, k))), ('+', ('h', digits(b2, k)))] for b, b2 in sorted(E)]
def phi(n): return sum(1 for i in range(1, n + 1) if gcd(i, n) == 1)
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
def necklaces(E, m):
    tot = sum(phi(m // d) * trace_pow(E, d) for d in range(1, m + 1) if m % d == 0)
    assert tot % m == 0
    return tot // m
NE = 6
def eng_sizes(PHI):
    prev = 0; res_out = {}; other = False
    for m in range(1, NE + 1):
        res, _ = ENG['execute'](PHI, m)
        if any(key != () for key in res): other = True
        tot = res.get((), 0); res_out[m] = tot - prev; prev = tot
    return [res_out[m] for m in range(1, NE + 1)], other
def loop_sizes(PHI):
    D = GL['enum_complete'](PHI, [1] * len(PHI), NE, GL['trivial'](PHI), {'h'})
    res_out = {m: 0 for m in range(1, NE + 1)}; other = False
    for d in D:
        res_out[d['size']] += 1
        if d['actual']: other = True
    return [res_out[m] for m in range(1, NE + 1)], other

for name, s in DIRS.items():
    al = alpha_dec(s); y = 1 / al; a = int(y); al2 = y - a
    A = scaled(al); A2 = scaled(al2)
    cv = convergents(A)
    line('')
    line('%s: alpha = %.12e, a = %d, alpha\' = %.12f; convergents p_n/q_n of alpha: %s'
         % (name, float(al), a, float(al2), [pq for pq in cv[:8]]))
    fixed = abs(al2 - al) * Decimal(10) ** 70 < 1
    if name in ('sqrt2 - 1', '(sqrt5 - 1)/2'):
        if not fixed: fail('F1', '%s not fixed: %s' % (name, al2 - al))
        for k in range(1, 13):
            if journey(A, k) != journey(A2, k) or full(A, k) != full(A2, k): fail('F1', '%s k=%d differs' % (name, k))
    elif fixed: fail('F1', '%s fixed' % name)
    rec = records(A2, 20000)
    pn = []
    for p_, q_ in cv:
        if p_ <= 20000 and (not pn or pn[-1] != p_): pn.append(p_)
    line('  R1 records of alpha\' up to 20000: %s' % rec)
    line('     numerators of alpha\'s convergents: %s | equal: %s' % (pn, rec == pn))
    if rec != pn: fail('R1', name)
    if name == 'tiny angle' and rec != [1, 3, 7, 10, 17, 27, 206, 233, 439, 2428, 5295, 7723]: fail('R1', 'tiny list')
    line('   k     M   r\'(k) pred | c\'  formula girth  least-num I (den) least-den m (num) | own bin: I_B  J in B')
    neq = 0
    for k in range(1, 13):
        M = 2 ** k
        r2 = first(A2, k + 1)
        pred = next(p_ for p_, q_ in cv if dist(A, q_) * 2 ** (k + 1) < A)
        if r2 != pred: fail('R2', '%s k=%d scan %s pred %s' % (name, k, r2, pred))
        c2 = A2 * M // S
        FE = full(A2, k)
        if len(FE) != 2 * M: fail('R3', '%s k=%d full blend not complete: %d of %d steps seen' % (name, k, len(FE), 2 * M))
        mf, _ = c_formula(c2, M); gf = girth(FE)
        # J = [M/(aM + c2 + 1), M/(aM + c2)]
        I, mI = least_num(M, a * M + c2 + 1, M, a * M + c2)
        md, Imd = least_den(M, a * M + c2 + 1, M, a * M + c2)
        if not (mf == gf == I and Imd == I and mI == md): fail('R3', '%s k=%d formula %d girth %s I %d/%d m %d/%d'
                                                               % (name, k, mf, gf, I, mI, Imd, md))
        c = A * M // S
        mB, IB = c_formula(c, M)
        IB2, _ = least_num(max(c, 0), M, c + 1, M) if c > 0 else (0, 1)
        if c > 0 and IB2 != IB: fail('R3', '%s k=%d own bin: least numerator %d vs simplest %d' % (name, k, IB2, IB))
        JinB = (M * M >= c * (a * M + c2 + 1)) and (M * M <= (c + 1) * (a * M + c2))
        if JinB and IB > I: fail('R4', '%s k=%d I_B %d > c\' %d with J in B' % (name, k, IB, I))
        if IB != I: neq += 1
        line('  %2d %5d %7s %4s | %4d %4d %4s   %5d (%d)   %5d (%d) | %5d   %s'
             % (k, M, r2, pred, mf, mf, gf, I, mI, md, Imd, IB, JinB))
    if neq == 0: fail('R4', '%s: the two orders agree at every k' % name)
    if name in ('e - 2', 'pi - 3', 'tiny angle'):
        for k in (1, 2, 3):
            for kind, E in (('journey', journey(A2, k)), ('full', full(A2, k))):
                PHI = constellation(E, k)
                ge = [necklaces(E, m) for m in range(1, NE + 1)]
                es, eo = eng_sizes(PHI); ls, lo = loop_sizes(PHI)
                line('      engines k=%d %-7s stars %2d: Eng %s | loops %s | graph %s' % (k, kind, len(PHI), es, ls, ge))
                if es != ge or ls != ge or eo or lo: fail('R5', '%s k=%d %s' % (name, k, kind))

line('')
for key in KEYS:
    line('%s: %s' % (key, 'held' if ok[key] else 'FAILED: ' + '; '.join(bad[key][:6])))
with open(os.path.join(HERE, 'results', 'stellar_renormalising.txt'), 'w') as f:
    f.write('\n'.join(out) + '\n')

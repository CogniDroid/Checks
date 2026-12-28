# Refers to: the directions of the triangle grid (The Triangle Grid: Mirrors, Flips and Half-Turns); the idea of a
# point that finds itself again further on (27 Dec 2026, not yet in a document); follows stellar_returns.py.
# Blending: each height n*t mod 1 where the line crosses the grid lines is written into its term as k binary digits,
# rounded (bin j holds the heights within half a bin of j/2^k, so the start, height 0, sits in the middle of bin 0).
# Heights in one bin are the same term: they blend. A step from bin b to bin b' is the star [-h(b), +h(b')], b and
# b' written as lists of k digits; the constellation holds each such step once.
# The journey: the steps of the path from the start until it first lands back in the start's bin, at step r(k).
# The full blend: the steps of a path long enough that every bin has shown both of its steps.
# alpha = t mod 1; M = 2^k; c = floor(M*alpha), so each step moves c or c + 1 bins; d1(k) = the first d with
# ||d*alpha|| < 1/M (an earlier near-return within one bin).
# Predictions, stated before the run:
#  B1. the engines agree with plain graph counts: for k = 1, 2, 3, journey and full blend, in Eng's reading and in
#      Girard's completeness with loops, the closed diagrams of m stars (m <= 6) are exactly as many as the closed
#      walks of length m in the graph of steps, counted up to rotation ((1/m) * sum over d | m of phi(m/d) tr(A^d)),
#      each gives the empty star, and nothing else comes out (no star names the start);
#  B2. the point's own return r(k) is a convergent denominator of t: the first near-return record of
#      angles_returns closer than half a bin, 2^(-k-1);
#  B3. the blended shadow is never later: the shortest closed diagram of the journey, c(k), is at most r(k), and
#      c(k) < r(k) only if two points of the path before its return lie in one bin (and then d1(k) < r(k));
#  B4. (guess) the shadow returns sooner exactly when an earlier near-return comes within one bin:
#      c(k) < r(k) if and only if d1(k) < r(k);
#  B5. (guess) in some direction at some precision the shortest closed diagram of the journey is shorter than every
#      loop the path makes itself (two of its points in one bin): it is stitched from steps of different moments;
#  B6. (exact guess) once every bin has shown both its steps, the shortest closed diagram, through every bin alike,
#      is the smallest denominator m of a fraction I/m in [c/M, (c + 1)/M]: blended, the walk returns as the
#      simplest rational direction its k digits allow;
#  B7. (guess) for sqrt2 - 1 and (sqrt5 - 1)/2 the full-blend return grows about like the square root of the
#      point's own: c_full(k)^2 / r(k) lies between 1/4 and 4 for k = 4..12;
#  B8. the tiny angle 0.00000001 degrees blends with the grid line itself below 32 binary digits: r(k) = 1 for
#      k <= 31 (its first step stays in the start's bin), and r(32) = 4,961,960,058.
# Precisions k = 1..12 for the four directions of angles_returns; k = 1..36 for the tiny angle (by its convergents,
# relying on B2, which is checked on the other four by scanning every step).
import os
from decimal import Decimal, getcontext, ROUND_FLOOR
from fractions import Fraction
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
def load(rel):
    p = os.path.abspath(os.path.join(HERE, '..', rel))
    ns = {'__file__': p, '__name__': 'lib'}
    exec(open(p).read(), ns)
    return ns
ENG = load('engine/eng_exec.py')
GL = load('execution-order/girard_loops.py')
getcontext().prec = 90
PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
def tan_small(x): return x + x ** 3 / 3 + 2 * x ** 5 / 15 + 17 * x ** 7 / 315
SQ3 = Decimal(3).sqrt()
tiny = PI / 180 * Decimal('1e-8')
DIRS = {
    'sqrt2 - 1': Decimal(2).sqrt() - 1,
    '(sqrt5 - 1)/2': (Decimal(5).sqrt() - 1) / 2,
    'e - 2': Decimal(1).exp() - 2,
    'pi - 3': PI - 3,
}
TINY = tan_small(tiny) / SQ3
S = 10 ** 78
INF = float('inf')
def alpha_of(s):
    t = 2 * s / (1 - s)
    return int(((t - int(t)) * S).to_integral_value(rounding=ROUND_FLOOR))
def dist(A, d):
    e = d * A % S
    return min(e, S - e)
def convergent_dens(A, qmax=10 ** 13):
    qs = [1]; q0, q1 = 0, 1; xn, xd = S, A
    while xd:
        a = xn // xd
        q0, q1 = q1, a * q1 + q0
        if q1 > qmax: break
        qs.append(q1)
        xn, xd = xd, xn - a * xd
    return qs
def first(A, k_shift, upto=10 ** 7):
    d = 1
    while dist(A, d) * 2 ** k_shift >= S:
        d += 1
        if d > upto: return None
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
def c_formula(c, M):
    m = 1
    while True:
        I = -(-m * c // M)
        if I * M <= m * (c + 1): return m
        m += 1
def full(A, k, cap=512):
    M = 2 ** k; c = A * M // S
    seen = set(); x = 0; b = binof(0, M); n = 0; odd = 0
    while len(seen) < 2 * M and n < cap * M:
        x = (x + A) % S; b2 = binof(x, M)
        if (b2 - b) % M not in (c % M, (c + 1) % M): odd += 1
        seen.add((b, b2)); b = b2; n += 1
    return c, seen, n, odd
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
    prev = 0; out = {}; other = False
    for m in range(1, NE + 1):
        res, _ = ENG['execute'](PHI, m)
        if any(key != () for key in res): other = True
        tot = res.get((), 0); out[m] = tot - prev; prev = tot
    return out, other
def loop_sizes(PHI):
    D = GL['enum_complete'](PHI, [1] * len(PHI), NE, GL['trivial'](PHI), {'h'})
    out = {m: 0 for m in range(1, NE + 1)}; other = False
    for d in D:
        out[d['size']] += 1
        if d['actual']: other = True
    return out, other

out = []; ok = {k: True for k in range(1, 9)}; bad = {k: [] for k in range(1, 9)}; b5_hits = []
def fail(k, msg): ok[k] = False; bad[k].append(msg)
def line(s): out.append(s); print(s, flush=True)
line('Stellar blending: heights as k binary digits, rounded')
for name, s in DIRS.items():
    A = alpha_of(s); qs = convergent_dens(A)
    line('')
    line('%s: alpha = t mod 1 = %.12f; convergent denominators %s' % (name, A / S, qs[:12]))
    line('   k     M     c  r(k) d1(k) before c(k) start self | full: steps  c_full formula  c_full^2/r')
    for k in range(1, 13):
        M = 2 ** k
        r = first(A, k + 1); rc = next(q for q in qs if dist(A, q) * 2 ** (k + 1) < S)
        if r != rc or r not in qs: fail(2, '%s k=%d scan %s convergents %s' % (name, k, r, rc))
        d1 = first(A, k)
        bs = [binof(n * A % S, M) for n in range(r + 1)]
        if bs[r] != bs[0]: fail(3, '%s k=%d the return is not in the start bin' % (name, k))
        E = set(zip(bs, bs[1:]))
        cj = girth(E); cs = cycle_through(adjacency(E), bs[0])
        last = {}; dself = INF; dbefore = INF
        for n, b in enumerate(bs):
            if b in last:
                dself = min(dself, n - last[b])
                if n < r: dbefore = min(dbefore, n - last[b])
            last[b] = n
        if cj > r: fail(3, '%s k=%d c=%s > r=%d' % (name, k, cj, r))
        if cj < r and (dbefore == INF or d1 >= r): fail(3, '%s k=%d c<r with no shared bin' % (name, k))
        if (cj < r) != (d1 < r): fail(4, '%s k=%d c=%s r=%d d1=%d' % (name, k, cj, r, d1))
        if cj < dself: b5_hits.append('%s k=%d: c=%d, path loops from %d' % (name, k, cj, dself))
        c, seen, steps, odd = full(A, k)
        if odd: fail(6, '%s k=%d %d steps of another size' % (name, k, odd))
        cf_ = c_formula(c, M)
        if len(seen) == 2 * M:
            adj = adjacency(seen); cfull = cycle_through(adj, 0)
            if k <= 8:
                every = {cycle_through(adj, b) for b in range(M)}
                if every != {cfull}: fail(6, '%s k=%d cycles through bins differ %s' % (name, k, every))
            if cfull != cf_: fail(6, '%s k=%d c_full=%s formula=%d' % (name, k, cfull, cf_))
            ratio = Fraction(cfull ** 2, r)
            if name in ('sqrt2 - 1', '(sqrt5 - 1)/2') and k >= 4 and not (Fraction(1, 4) <= ratio <= 4):
                fail(7, '%s k=%d ratio %s' % (name, k, ratio))
            fs = '%7d %6s %7d %10.3f' % (steps, cfull, cf_, float(ratio))
        else:
            fs = 'not every step within %d steps (formula %d)' % (steps, cf_)
            if name in ('sqrt2 - 1', '(sqrt5 - 1)/2') and k >= 4: fail(7, '%s k=%d not full' % (name, k))
        st = lambda v: '-' if v == INF else str(v)
        line('  %2d %5d %5d %5d %5d %6s %4s %5s %4s | %s' % (k, M, c, r, d1, st(dbefore), st(cj), cs, st(dself), fs))
        if k <= 3:
            for label, EE in (('journey', E), ('full', seen)):
                PHI = constellation(EE, k)
                es, eo = eng_sizes(PHI); ls, lo = loop_sizes(PHI)
                nk = {m: necklaces(EE, m) for m in range(1, NE + 1)}
                line('      engines k=%d %-7s stars %2d: Eng %s | loops %s | graph %s'
                     % (k, label, len(PHI), list(es.values()), list(ls.values()), list(nk.values())))
                if es != nk or ls != nk or eo or lo: fail(1, '%s k=%d %s' % (name, k, label))
line('')
A = alpha_of(TINY); qs = convergent_dens(A)
line('0.00000001 degrees: alpha = %.6e; convergent denominators %s' % (A / S, qs[:6]))
rs = {k: next(q for q in qs if dist(A, q) * 2 ** (k + 1) < S) for k in range(1, 37)}
line('  r(k), k = 1..36: %s' % rs)
if any(rs[k] != 1 for k in range(1, 32)) or rs[32] != 4961960058: fail(8, str(rs))
line('')
if not b5_hits: fail(5, 'no stitched loop shorter than the path loops')
line('Stitched loops shorter than every loop of the path: %s' % (b5_hits if b5_hits else 'none'))
line('')
for k in range(1, 9):
    line('B%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:6]) + (' ...' if len(bad[k]) > 6 else '')))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'stellar_blending.txt'), 'w') as f:
    f.write('\n'.join(out) + '\n')

# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("The whole field, rebuilt from the rules",
# "Tilted triangles", "Off the centre") and section 4 (directions); an observation of 28 Dec 2026: a line from the
# apex of the triangle (apex -, bottom left +, bottom right +) at one angle could pass itself in three ways, through
# its apex, its bottom left or its bottom right, infinitely often, and pass its own exact dual.
# The field: the solid layer of section 1's figure, signs on triangle corners. Point (i, j) = i*(1, 0) +
# j*(1/2, sqrt3/2); b(i, j) = + unless (i - j) mod 3 = 1. The up triangle (i, j), (i + 1, j), (i, j + 1) (bottom left,
# bottom right, apex) carries b at its corners; the down triangle (i + 1, j), (i, j + 1), (i + 1, j + 1) carries the
# flipped signs. Start: a star centre p0 = (1, 0), where the up triangle with apex p0 is (apex -, + +).
# "Passing itself through a corner" (Claude's exact form): the line from p0 hits a grid point q, and the up triangle
# with apex at q has its single - at the apex, at the bottom left or at the bottom right; equivalently q is the
# apex, bottom-left or bottom-right corner of a copy of the starting triangle.
# A direction is its first grid step (m, n), gcd 1; the line hits p0 + k*(m, n).
# Predictions, stated before the run:
#  P0. the field keeps the rules on a 60 x 60 patch: every triangle has two equal signs and one odd, and across every
#      shared edge the two triangles carry opposite signs at both shared corners;
#  P1. for every (m, n) with |m|, |n| <= 12 and k = 1..36: all three corners are passed (each at least 12 times)
#      exactly when m - n is not a multiple of 3; otherwise only the apex (by hand: the kind moves on by m - n);
#  P2. when all three are passed they come in a cycle of 3 (apex, X, Y, apex, ...), and the cycle for m - n = 1 (mod 3)
#      runs the other way round from the cycle for m - n = 2 (mod 3);
#  P3. at every point of the patch whose up triangle is (apex -, + +), the down triangle with its tip there is
#      (tip +, - -): the starting triangle mirrored top to bottom with every sign flipped, its exact dual; and at every
#      point, the down triangle at the tip is the up triangle mirrored and flipped;
#  P4. no up triangle anywhere is (apex +, - -): the flip without the mirror never occurs;
#  P5. (control) the alternating-rows field (row j all +, row j + 1 all -; down triangles flipped) also keeps the rules
#      of P0, but there every up triangle has its odd sign at the apex, so a line passes copies of its triangle only
#      through the apex, for every direction;
#  P6. (tangent, a guess) for an irrational slope the near-return points (q_n, p_n) (convergents p/q of t, the line
#      b = a t) come near copies through all three corners: among the first 15 convergents each corner occurs, for
#      t = sqrt2, 1 + sqrt5, the e - 2 slope and the pi - 3 slope; for sqrt2 and 1 + sqrt5 the corner sequence is
#      periodic (the continued fraction is, and the convergents mod 3 follow a linear recurrence).
import os
from math import gcd
from fractions import Fraction
from decimal import Decimal, getcontext
HERE = os.path.dirname(os.path.abspath(__file__))
def b3(i, j): return (i - j) % 3 != 1
def brows(i, j): return j % 2 == 0
def up(f, i, j): return (f(i, j), f(i + 1, j), f(i, j + 1))            # BL, BR, apex
def down(f, i, j): return tuple(not x for x in (f(i + 1, j), f(i, j + 1), f(i + 1, j + 1)))  # tip, upper L, upper R
def odd_corner(t):
    bl, br, ap = t
    if bl == br != ap: return 'apex'
    if br == ap != bl: return 'BL'
    if bl == ap != br: return 'BR'
    return None
def up_at_apex(f, q):
    i, j = q; return up(f, i, j - 1)
def down_at_tip(f, q):
    i, j = q; return down(f, i - 1, j)
out = []; ok = {k: True for k in range(7)}; bad = {k: [] for k in range(7)}
def fail(k, msg): ok[k] = False; bad[k].append(msg)
def line(s): out.append(s); print(s, flush=True)
def rules(f, N=60):
    errs = 0
    for i in range(-N // 2, N // 2):
        for j in range(-N // 2, N // 2):
            U = up(f, i, j); D = down(f, i, j)
            if odd_corner(U) is None: errs += 1
            if len(set(D)) == 1: errs += 1
            # shared edges of the up triangle (i, j): with down (i, j) along BR-apex; with down (i - 1, j) along BL-apex;
            # with down (i, j - 1) along BL-BR
            for (a, sa), (c, sc) in ((((i + 1, j), U[1]), ((i, j + 1), U[2])), (((i, j), U[0]), ((i, j + 1), U[2])),
                                    (((i, j), U[0]), ((i + 1, j), U[1]))):
                pass
            Dh = down(f, i, j)          # corners (i+1, j), (i, j+1), (i+1, j+1)
            if not (Dh[0] != U[1] and Dh[1] != U[2]): errs += 1
            Dl = down(f, i - 1, j)      # corners (i, j), (i-1, j+1), (i, j+1)
            if not (Dl[0] != U[0] and Dl[2] != U[2]): errs += 1
            Db = down(f, i, j - 1)      # corners (i+1, j-1), (i, j), (i+1, j)
            if not (Db[1] != U[0] and Db[2] != U[1]): errs += 1
    return errs
p0 = (1, 0)
assert up_at_apex(b3, p0) == (True, True, False)
e0 = rules(b3); line('P0: rule violations on the 60 x 60 patch: %d' % e0)
if e0: fail(0, 'field %d' % e0)
line('')
line('P1, P2: corners passed from the star centre (1, 0), k = 1..36')
cyc = {1: set(), 2: set()}
for m in range(-12, 13):
    for n in range(-12, 13):
        if (m, n) == (0, 0) or gcd(abs(m), abs(n)) != 1: continue
        seq = [odd_corner(up_at_apex(b3, (p0[0] + k * m, p0[1] + k * n))) for k in range(1, 37)]
        cnt = {c: seq.count(c) for c in ('apex', 'BL', 'BR')}
        three = all(cnt[c] >= 12 for c in cnt)
        if three != ((m - n) % 3 != 0): fail(1, '(%d, %d) %s' % (m, n, cnt))
        if not three and cnt['apex'] != 36: fail(1, '(%d, %d) %s' % (m, n, cnt))
        if three:
            if any(seq[k] != seq[k + 3] for k in range(33)) or seq[2] != 'apex': fail(2, '(%d, %d) %s' % (m, n, seq[:6]))
            cyc[(m - n) % 3].add(tuple(seq[:3]))
line('  cycles for m - n = 1 (mod 3): %s' % sorted(cyc[1]))
line('  cycles for m - n = 2 (mod 3): %s' % sorted(cyc[2]))
if len(cyc[1]) != 1 or len(cyc[2]) != 1 or list(cyc[1])[0][:2][::-1] != list(cyc[2])[0][:2]: fail(2, str(cyc))
line('  examples: (1, 0): %s; (0, 1): %s; (2, 1): %s; (1, 1): %s; (4, 1): %s' % tuple(
    [odd_corner(up_at_apex(b3, (p0[0] + k * m, p0[1] + k * n))) for k in range(1, 4)]
    for m, n in ((1, 0), (0, 1), (2, 1), (1, 1), (4, 1))))
n3 = 0; nall = 0
for i in range(-30, 30):
    for j in range(-30, 30):
        U = up_at_apex(b3, (i, j)); D = down_at_tip(b3, (i, j))
        mirrored_flipped = (not U[2], not U[0], not U[1])   # tip <- apex, upper L <- BL, upper R <- BR
        if D != mirrored_flipped: fail(3, 'at %s: up %s down %s' % ((i, j), U, D))
        nall += 1
        if U == (True, True, False):
            n3 += 1
            if D != (True, False, False): fail(3, 'star centre %s down %s' % ((i, j), D))
        if U == (False, False, True): fail(4, 'flip-only at %s' % ((i, j),))
line('')
line('P3, P4: %d points checked, %d star centres' % (nall, n3))
e5 = rules(brows); kinds = {odd_corner(up(brows, i, j)) for i in range(-20, 20) for j in range(-20, 20)}
line('P5: alternating rows: rule violations %d; odd corners of up triangles: %s' % (e5, sorted(kinds)))
if e5 or kinds != {'apex'}: fail(5, '%d %s' % (e5, kinds))
line('')
getcontext().prec = 80
PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
SL = {'sqrt2': Decimal(2).sqrt(), '1 + sqrt5': 1 + Decimal(5).sqrt()}
for nm, s in (('e - 2 slope', Decimal(1).exp() - 2), ('pi - 3 slope', PI - 3)):
    SL[nm] = 2 * s / (1 - s)
for nm, t in SL.items():
    x = Fraction(t); a = []
    for _ in range(16):
        q = x.numerator // x.denominator; a.append(q); x = x - q
        if x == 0: break
        x = 1 / x
    pm, qm, p_, q_ = 1, 0, a[0], 1; conv = [(q_, p_)]
    for an in a[1:15]:
        pm, qm, p_, q_ = p_, q_, an * p_ + pm, an * q_ + qm; conv.append((q_, p_))
    seq = [odd_corner(up_at_apex(b3, (p0[0] + qq, p0[1] + pp))) for qq, pp in conv]
    line('P6 %s: cf %s; corners at the convergents (a, b) = (q, p): %s' % (nm, a[:10], ' '.join(seq)))
    if set(seq) != {'apex', 'BL', 'BR'}: fail(6, '%s %s' % (nm, set(seq)))
line('')
for k in range(7): line('P%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:5])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'passing_corners.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

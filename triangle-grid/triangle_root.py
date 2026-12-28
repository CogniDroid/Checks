# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 (the field, "Passing itself, in three ways");
# an observation of 28 Dec 2026 (the author's guess): with the apex as reference, a triangle (apex +, base +, -) has
# root +2, a triangle (apex +, base -, -) root +1, and on the negative side -2 and -1.
# Exact form (Claude's): root = s_apex * (1 + number of base corners with the apex's sign); for a down triangle the
# tip is the reference. The field: as in passing_corners.py (solid layer, b(i, j) = + unless (i - j) mod 3 = 1, down
# triangles flipped); star centre p0 = (1, 0).
# Predictions, stated before the run (T1 to T3 by hand, on all six sign patterns that keep the triangle rule):
#  T1. the root takes only the values +1, +2, -1, -2: sign = the apex's sign, size 1 when the apex holds the odd sign,
#      2 when a base corner does;
#  T2. the mirror alone (bottom left <-> bottom right) keeps the root; the flip alone negates it; the exact dual (mirror
#      top to bottom with every sign flipped) negates it;
#  T3. the three roots of one triangle, one from each corner as reference, add up to 3 times its majority sign;
#  T4. on the field: up triangles have root -1 at star centres and +2 at the other two kinds of point; down triangles
#      (tip as reference) +1, -2, -2; at every point the up and the down triangle meeting tip to tip add up to 0
#      (60 x 60 patch); the mean root is +1 over up triangles, -1 over down triangles, 0 over all;
#  T5. along every first step (m, n), |m|, |n| <= 12, from the star centre, the up triangles with apex at the hit points
#      have roots in a cycle of three, two +2 and one -1 (sum +3 per cycle), when m - n is not a multiple of 3, and all
#      -1 otherwise (k = 1..36);
#  T6. (control) in the alternating-rows field every up triangle has root +1 or -1, never 2.
import os
from math import gcd
from itertools import product
HERE = os.path.dirname(os.path.abspath(__file__))
def root(ref, others): return ref * (1 + sum(1 for o in others if o == ref))
def up_root(t):            # t = (BL, BR, apex), signs +1 / -1
    bl, br, ap = t; return root(ap, (bl, br))
def rule(t): return len(set(t)) == 2
out = []; ok = {k: True for k in range(1, 7)}; bad = {k: [] for k in range(1, 7)}
def fail(k, m): ok[k] = False; bad[k].append(m)
def line(s): out.append(s); print(s, flush=True)
pats = [t for t in product((1, -1), repeat=3) if rule(t)]
line('the six sign patterns (BL, BR, apex) -> root from the apex, roots from BL, BR, apex, majority')
for t in pats:
    bl, br, ap = t; R = up_root(t)
    if R not in (1, 2, -1, -2) or (R > 0) != (ap > 0): fail(1, str(t))
    odd_at_apex = (bl == br != ap)
    if abs(R) != (1 if odd_at_apex else 2): fail(1, 'size %s' % (t,))
    mirror = (br, bl, ap); flip = tuple(-x for x in t)
    # exact dual: a down triangle whose tip is -apex and whose upper corners are -BL, -BR; tip is its reference
    dual_root = root(-ap, (-bl, -br))
    if up_root(mirror) != R: fail(2, 'mirror %s' % (t,))
    if up_root(flip) != -R: fail(2, 'flip %s' % (t,))
    if dual_root != -R: fail(2, 'dual %s' % (t,))
    three = (root(bl, (br, ap)), root(br, (bl, ap)), root(ap, (bl, br)))
    maj = 1 if sum(t) > 0 else -1
    if sum(three) != 3 * maj: fail(3, '%s %s' % (t, three))
    line('  %s -> %+d; three roots %s, sum %+d, majority %+d' % (t, R, three, sum(three), maj))
def b3(i, j): return 1 if (i - j) % 3 != 1 else -1
def brows(i, j): return 1 if j % 2 == 0 else -1
def up_at_apex(f, q): i, j = q; return (f(i, j - 1), f(i + 1, j - 1), f(i, j))
def down_root_at_tip(f, q):
    i, j = q; return root(-f(i, j), (-f(i - 1, j + 1), -f(i, j + 1)))
byk_up, byk_dn = {}, {}; su = sd = nu = 0
for i in range(-30, 30):
    for j in range(-30, 30):
        ru = up_root(up_at_apex(b3, (i, j))); rd = down_root_at_tip(b3, (i, j)); kd = (i - j) % 3
        byk_up.setdefault(kd, set()).add(ru); byk_dn.setdefault(kd, set()).add(rd)
        if ru + rd != 0: fail(4, 'at %s: %d %d' % ((i, j), ru, rd))
        su += ru; sd += rd; nu += 1
line('')
line('T4: up-triangle roots by kind of apex point %s; down-triangle roots by kind of tip %s' % (
    {k: sorted(v) for k, v in sorted(byk_up.items())}, {k: sorted(v) for k, v in sorted(byk_dn.items())}))
line('    mean root: up %.3f, down %.3f, all %.3f' % (su / nu, sd / nu, (su + sd) / (2 * nu)))
if byk_up != {1: {-1}, 0: {2}, 2: {2}} or byk_dn != {1: {1}, 0: {-2}, 2: {-2}}: fail(4, 'by kind')
if abs(su / nu - 1) > 1e-9 or abs(sd / nu + 1) > 1e-9: fail(4, 'means')
p0 = (1, 0)
for m in range(-12, 13):
    for n in range(-12, 13):
        if (m, n) == (0, 0) or gcd(abs(m), abs(n)) != 1: continue
        seq = [up_root(up_at_apex(b3, (p0[0] + k * m, p0[1] + k * n))) for k in range(1, 37)]
        if (m - n) % 3:
            if any(sorted(seq[k:k + 3]) != [-1, 2, 2] for k in range(0, 36, 3)) or any(seq[k] != seq[k + 3] for k in range(33)):
                fail(5, '(%d, %d) %s' % (m, n, seq[:6]))
        elif set(seq) != {-1}: fail(5, '(%d, %d) %s' % (m, n, seq[:6]))
line('T5 example (1, 0): %s; (1, 1): %s' % ([up_root(up_at_apex(b3, (1 + k, 0))) for k in range(1, 7)],
                                         [up_root(up_at_apex(b3, (1 + k, k))) for k in range(1, 7)]))
ctl = {up_root(up_at_apex(brows, (i, j))) for i in range(-20, 20) for j in range(-20, 20)}
line('T6: roots in the alternating-rows field: %s' % sorted(ctl))
if ctl - {1, -1}: fail(6, str(ctl))
line('')
for k in range(1, 7): line('T%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:5])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'triangle_root.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

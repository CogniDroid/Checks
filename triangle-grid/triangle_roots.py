# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 (the field, "Passing itself, in three ways")
# and section 3 (the cylinder reading); an observation of 28 Dec 2026: with the apex as reference, a triangle
# (apex +, base + -) has root +2, (apex +, base - -) root +1, and the negative side -2 and -1. The apex is privileged
# because, read on a strip (cylinder) of triangles, it is the one corner that touches the base of the opposite ones.
# Exact form (Claude's): root(T, c) = s_c * (1 + number of the other two corners with the sign s_c), for a triangle T
# and a reference corner c; the root of the observation is root(T, apex).
# Predictions, stated before the run:
#  T1. (by hand) under the triangle rule (two equal signs, one odd) root(T, apex) is one of -2, -1, +1, +2; its sign is
#      the apex's sign, and it is +-1 exactly when the odd sign is at the apex;
#  T2. over all 8 sign patterns: the exact dual (mirrored top to bottom, every sign flipped) and the flip alone both
#      negate root(T, apex); the mirror alone (left and right swapped) keeps it;
#  T3. (by hand) the three roots of a triangle, one from each corner, sum to 3 times its majority sign when the rule
#      holds (and to 9 times the common sign when it does not);
#  T4. on section 1's field, on a 60 x 60 patch: the up triangles have roots -1, +2, +2, one value for each kind of
#      point; the down triangles +1, -2, -2; at every point the up and down triangles that meet tip to tip have roots
#      that sum to 0;
#  T5. from a star centre, along every first step (m, n) with |m|, |n| <= 12, the roots of the copies at the hit points
#      (k = 1..36) run in a cycle of three with values +2, +2, -1 (sum +3 per cycle) when m - n is not a multiple of 3,
#      and are -1 throughout otherwise;
#  T6. (geometry, the reason given) on a strip between two neighbouring grid lines, every triangle has exactly one
#      corner on the far line, its apex for the strips along the first grid direction; for strips along the other two
#      directions that corner is a base corner, and the up triangles' roots taken from it are again -1, +2, +2 by kind,
#      in a different assignment to the kinds.
#  T7. (control) in the alternating-rows field (rows of + and - in turn) every up triangle has root +1 or -1, never 2.
#      Moved here on 29 Dec 2026 from the first draft of this file (triangle_root.py, now deleted), where it was
#      stated as its T6 before its run of 28 Dec and held; the prediction is unchanged.
import os, itertools
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
def b3(i, j): return 1 if (i - j) % 3 != 1 else -1
def root(signs, c):
    s = signs[c]; return s * (1 + sum(1 for k in range(3) if k != c and signs[k] == s))
def rule(signs): return len(set(signs)) == 2
APEX, BL, BR = 2, 0, 1   # signs as (BL, BR, apex)
out = []; ok = {k: True for k in range(1, 8)}; bad = {k: [] for k in range(1, 8)}
def fail(k, m): ok[k] = False; bad[k].append(m)
def line(s): out.append(s); print(s, flush=True)
line('All 8 patterns (BL, BR, apex): root from apex; roots from BL, BR, apex; sum')
for sg in itertools.product((1, -1), repeat=3):
    r = root(sg, APEX); rs = [root(sg, c) for c in (BL, BR, APEX)]
    maj = 1 if sum(sg) > 0 else -1
    line('  %s  root %+d  corner roots %s  sum %+d  %s' % (sg, r, rs, sum(rs), 'rule' if rule(sg) else 'all equal'))
    if rule(sg):
        odd_at_apex = sg[APEX] != sg[BL] and sg[APEX] != sg[BR]
        if r not in (-2, -1, 1, 2) or (r > 0) != (sg[APEX] > 0) or (abs(r) == 1) != odd_at_apex: fail(1, str(sg))
        if sum(rs) != 3 * maj: fail(3, str(sg))
    elif sum(rs) != 9 * sg[0]: fail(3, str(sg))
    dual = tuple(-x for x in sg)                 # mirror top-bottom keeps which corner is the apex; flip all
    flip = tuple(-x for x in sg); mirror = (sg[BR], sg[BL], sg[APEX])
    if root(dual, APEX) != -r or root(flip, APEX) != -r or root(mirror, APEX) != r: fail(2, str(sg))
def up(i, j): return (b3(i, j), b3(i + 1, j), b3(i, j + 1))                       # BL, BR, apex
def down_tip(i, j):   # the down triangle with its tip at (i, j): tip, upper left, upper right; flipped signs
    return (-b3(i - 1, j + 1), -b3(i, j + 1), -b3(i, j))                           # as (L, R, tip)
kinds_up = {}; kinds_dn = {}
for i in range(-30, 30):
    for j in range(-30, 30):
        k = (i - j) % 3
        ru = root(up(i, j - 1), APEX)        # up triangle with its apex at (i, j)
        rd = root(down_tip(i, j), APEX)      # down triangle with its tip at (i, j)
        kinds_up.setdefault(k, set()).add(ru); kinds_dn.setdefault(k, set()).add(rd)
        if ru + rd != 0: fail(4, 'at %s: %d + %d' % ((i, j), ru, rd))
line('')
line('field: up roots by kind %s; down roots by kind %s' % ({k: sorted(v) for k, v in sorted(kinds_up.items())},
                                                          {k: sorted(v) for k, v in sorted(kinds_dn.items())}))
if any(len(v) != 1 for v in kinds_up.values()) or sorted(x for v in kinds_up.values() for x in v) != [-1, 2, 2]: fail(4, 'up')
if any(len(v) != 1 for v in kinds_dn.values()) or sorted(x for v in kinds_dn.values() for x in v) != [-2, -2, 1]: fail(4, 'down')
p0 = (1, 0)
assert root(up(p0[0], p0[1] - 1), APEX) == -1
for m in range(-12, 13):
    for n in range(-12, 13):
        if (m, n) == (0, 0) or gcd(abs(m), abs(n)) != 1: continue
        seq = [root(up(p0[0] + k * m, p0[1] + k * n - 1), APEX) for k in range(1, 37)]
        if (m - n) % 3:
            if sorted(seq[:3]) != [-1, 2, 2] or any(seq[k] != seq[k + 3] for k in range(33)): fail(5, '(%d, %d) %s' % (m, n, seq[:6]))
        elif set(seq) != {-1}: fail(5, '(%d, %d) %s' % (m, n, seq[:6]))
line('line (1, 0): %s; line (1, 1): %s' % ([root(up(p0[0] + k, p0[1] - 1), APEX) for k in range(1, 7)],
                                         [root(up(p0[0] + k, p0[1] + k - 1), APEX) for k in range(1, 7)]))
# T6: strips. Direction d, strips between lines of constant L(point); for an up triangle find the corner alone on its
# side: the one whose L differs from the other two.
FORMS = {'first (rows, j)': lambda p: p[1], 'second (i)': lambda p: p[0], 'third (i + j)': lambda p: p[0] + p[1]}
for nm, L in FORMS.items():
    vals = {}
    for i in range(-20, 20):
        for j in range(-20, 20):
            corners = [(i, j), (i + 1, j), (i, j + 1)]   # BL, BR, apex
            Ls = [L(c) for c in corners]
            alone = [c for c in range(3) if Ls.count(Ls[c]) == 1]
            if len(alone) != 1: fail(6, '%s: %s' % (nm, Ls)); continue
            c = alone[0]
            vals.setdefault((i - j) % 3, set()).add((c, root(up(i, j), c)))
    names = {0: 'BL', 1: 'BR', 2: 'apex'}
    line('strips along %s: corner on the far line and its root, by kind: %s' % (nm, {k: sorted((names[c], r) for c, r in v) for k, v in sorted(vals.items())}))
    corners_used = {c for v in vals.values() for c, r in v}
    roots = sorted(r for v in vals.values() for c, r in v)
    if len(corners_used) != 1 or roots != [-1, 2, 2] or any(len(v) != 1 for v in vals.values()): fail(6, nm)
    if nm.startswith('first') and corners_used != {APEX}: fail(6, 'first not apex')
def brows(i, j): return 1 if j % 2 == 0 else -1
ctl = {root((brows(i, j), brows(i + 1, j), brows(i, j + 1)), APEX) for i in range(-20, 20) for j in range(-20, 20)}
line('control, alternating-rows field: up-triangle roots %s' % sorted(ctl))
if ctl - {1, -1}: fail(7, str(sorted(ctl)))
line('')
for k in range(1, 8): line('T%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:5])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'triangle_roots.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

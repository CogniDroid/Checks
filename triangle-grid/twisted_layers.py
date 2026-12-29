# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 ("A later lead: twisted layers": "a direction
# along which the combined pattern repeats in fours, with every sign flipped halfway. Whether any twist gives one is
# Open"), with the field of section 1 ("The whole field", "Mirror lines, polarity lines and zooming").
# Written on 29 Dec 2026. Predictions written here before the first run; both exact forms are mine.
#
# The field (as in passing_corners.py): point (i, j) = i (1, 0) + j (1/2, sqrt3/2) carries + unless (i - j) mod 3 = 1;
# the up triangle (i, j), (i+1, j), (i, j+1) carries the signs of its corners, the down triangle (i+1, j), (i, j+1),
# (i+1, j+1) the flipped signs. A star centre: (i - j) mod 3 = 1, e.g. (1, 0).
# Reading 1, along a direction: a translation w with w(P) = -P (every sign flipped) and so 2w(P) = P. By hand: every
# up triangle carries two + and one -, a translation keeps up triangles up, so no translation flips every sign of a
# layer; a translation of a twisted pair (twist not a multiple of 60 degrees) is a translation of each layer; so no
# twist gives one. (The same holds for any layer whose triangles of one orientation share their majority sign.)
# Reading 2, as a turn: the second layer is the field turned by theta about a star centre c; g = the turn by theta
# about c. Wanted: g^2 flips every sign of the pair and g^4 returns it, g itself neither.
#
# Predictions (triangles whose corners lie within distance 30 of c; images compared within distance 27):
#  W1. Every up triangle has two + and one -, every down triangle two - and one +; no translation by a grid vector
#      (i, j) with |i|, |j| <= 12, other than 0, maps the field to itself with every sign flipped (none does) -- and
#      the translations by (m, n) with m - n = 0 mod 3 map it to itself.
#  W2. The turn by 60 degrees about a star centre maps every triangle to a triangle with every sign flipped; about a
#      point of either other kind it maps some triangle with its signs neither kept nor flipped.
#  W3. With theta = 30 degrees: g maps the first layer onto the second, signs kept, and the second onto the first with
#      every sign flipped; so g^2 flips every sign of both, g^4 returns both, and g(P) is neither P nor -P.
#  W4. Among theta = 10, 20, 30, 40, 50, 60 degrees, only 30 has g^2 flipping every sign of the first layer (2 theta =
#      60 degrees; 120 degrees keeps the signs, other angles are no turns of the grid).
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in ('W1', 'W2', 'W3', 'W4')}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL %s: %s' % (k, m))
    ok[k] = False
S3 = math.sqrt(3)
def b(i, j): return (i - j) % 3 != 1
def xy(i, j): return (i + j / 2, j * S3 / 2)
def triangles(N=40):
    T = []
    for i in range(-N, N):
        for j in range(-N, N):
            T.append(('up', ((i, j, b(i, j)), (i + 1, j, b(i + 1, j)), (i, j + 1, b(i, j + 1)))))
            T.append(('dn', ((i + 1, j, not b(i + 1, j)), (i, j + 1, not b(i, j + 1)), (i + 1, j + 1, not b(i + 1, j + 1)))))
    return T
T = triangles()
def key(pts):  # a signed triangle as a set of (rounded point, sign)
    return frozenset((round(x, 6), round(y, 6), s) for x, y, s in pts)
def signed(t): return [(*xy(i, j), s) for i, j, s in t[1]]
def within(pts, c, R): return all(math.hypot(x - c[0], y - c[1]) <= R for x, y, _ in pts)
def turn(pts, c, deg, flip=False):
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + ca * (x - c[0]) - sa * (y - c[1]), c[1] + sa * (x - c[0]) + ca * (y - c[1]), (not s) if flip else s) for x, y, s in pts]
# W1
counts = {(t[0], sum(s for _, _, s in t[1])) for t in T}
line('W1. (orientation, number of +) over all triangles: %s' % sorted(counts))
if counts != {('up', 2), ('dn', 1)}: fail('W1', 'counts')
F = {key(signed(t)) for t in T}
flips, keeps = [], []
for di in range(-12, 13):
    for dj in range(-12, 13):
        if di == dj == 0: continue
        sub = [t for t in T if abs(t[1][0][0]) < 20 and abs(t[1][0][1]) < 20]
        img = [[(i + di, j + dj, s) for i, j, s in t[1]] for t in sub]
        if all(key([(*xy(i, j), not s) for i, j, s in p]) in F for p in img): flips.append((di, dj))
        if all(key([(*xy(i, j), s) for i, j, s in p]) in F for p in img): keeps.append((di, dj))
line('W1. translations that flip every sign: %d; that keep it: %d, all with m - n = 0 mod 3: %s' % (len(flips), len(keeps), all((m - n) % 3 == 0 for m, n in keeps)))
if flips or not keeps or not all((m - n) % 3 == 0 for m, n in keeps) or len(keeps) != sum(1 for m in range(-12, 13) for n in range(-12, 13) if (m, n) != (0, 0) and (m - n) % 3 == 0): fail('W1', 'translations')
# W2
def turn_check(c, deg, R=30, r=27):
    kept = flipped = other = 0
    for t in T:
        p = signed(t)
        if not within(p, c, r): continue
        q = turn(p, c, deg)
        k = key(q); kf = key([(x, y, not s) for x, y, s in q])
        if k in F: kept += 1
        elif kf in F: flipped += 1
        else: other += 1
    return kept, flipped, other
for kind, pt in (('star centre', (1, 0)), ('kind (i - j) = 0', (0, 0)), ('kind (i - j) = 2', (2, 0))):
    kp, fl, ot = turn_check(xy(*pt), 60)
    line('W2. turn by 60 degrees about %s %s: kept %d, flipped %d, neither %d' % (kind, pt, kp, fl, ot))
    if kind == 'star centre' and (kp or ot or not fl): fail('W2', 'star centre')
    if kind != 'star centre' and not ot: fail('W2', kind)
# W3, W4
c = xy(1, 0)
L1 = [signed(t) for t in T if within(signed(t), c, 30)]
def layer2(theta): return {key(turn(p, c, theta)) for p in L1}
def check_pair(theta, r=27):
    A = {key(p) for p in L1 if within(p, c, r)}
    Bset = layer2(theta)
    gA = {key(turn(p, c, theta)) for p in L1 if within(p, c, r)}
    gB = {key(turn(turn(p, c, theta), c, theta)) for p in L1 if within(p, c, r)}
    negA_full = {key([(x, y, not s) for x, y, s in p]) for p in L1}
    Afull = {key(p) for p in L1}
    return gA <= Bset, gB <= negA_full, gB <= Afull
gA_B, gB_negA, gB_A = check_pair(30)
line('W3. theta = 30: g(first) = second: %s; g(second) = first flipped: %s; g(second) = first: %s' % (gA_B, gB_negA, gB_A))
if not (gA_B and gB_negA and not gB_A): fail('W3', 'turn by 30')
res = []
for th in (10, 20, 30, 40, 50, 60):
    kp, fl, ot = turn_check(c, 2 * th)
    res.append((th, 'flips' if (fl and not kp and not ot) else 'keeps' if (kp and not fl and not ot) else 'neither'))
line('W4. g^2 = turn by 2 theta about the star centre, on the first layer: %s' % res)
if [th for th, v in res if v == 'flips'] != [30]: fail('W4', 'angles')
line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'twisted_layers.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

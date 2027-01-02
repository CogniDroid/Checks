# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Curved points", "Meetings"), and the reading
# of polarity as space (follows the meeting tests; asks for the fewest points a meeting can leave, with no flip limit).
# Written on 2 Jan 2027. Predictions written here before the first run; the moves, readings and the area argument are
# mine. A test of its own: it imports nothing from the other meeting scripts and reads none of their results; the
# construction is written out again.
#
# Construction as in meeting_pairs.py, written again: edge flips (points never move); a 5-7 pair (5 at a, 7 at b)
# moves one step e by the flip of the edge a+e - b whose third corners are a and b+e; the twelve moving pairs of a fresh
# flip; meetings on crossing lines (shifts 60 or 120 degrees apart), opposite shifts head on 1 or 2 rows apart, equal
# shifts side by side 2 rows apart; each pair from 7 steps away moving by one-flip steps until it stops; here only the
# order "first moves first" (two_ended_meetings.py found every two orders joined inside the window; this script does
# not rely on that and speaks only of that order).
# Window: the triangles whose three points lie within 5 of the meeting point; flips only with all four points within 4
# (inside the boundary ring), so the window's boundary walk and its number of triangles F never change.
# Area (by hand, my argument): walk the window's boundary counterclockwise, laying it out edge by edge in the plane
# (turning left (3 - t)*60 degrees at a point with t window triangles). If the walk closes with no turn, its area A,
# in triangles, is fixed by the boundary alone. If every inner point of the window had six triangles, the window would
# lie flat in the plane with that boundary, so A = F. Hence if A differs from F, no flips inside the window can ever
# make every point six: the meeting can never clear there. Lower bounds (by hand): a shift round the window that is
# not zero needs at least two points (one point alone would turn); a zero shift with A different from F needs at least
# three (two points of opposite curvature always leave a shift, since they are different points).
# Search (my pick, not exhaustive): best first toward fewer points (then a smaller sum of |count - 6|, then fewer
# flips), each flip with a corner at or next to a point whose count is not six, at most 300,000 states seen (64-bit
# hash of all triangles), stopping early once the lower bound above is reached. A state found proves the count can be reached; a search that ends proves nothing.
# Predictions (written before the first run).
#  F0. (method) A flat window: A = F, no shift. A window holding one fresh flip: A = F, no shift. A and F unchanged by
#      200 random flips inside the window.
#  F1. Opposite shifts head on, h rows apart: no shift round the window, and A - F = +-2h (one point too many or too few
#      for each row); so they can never clear inside the window.
#  F2. For those meetings the fewest points is 3, reached by the search in every one of them (the lower bound is 3).
#  F3. Crossing lines, at 60 and at 120 degrees: 2 points reached in every meeting (the lower bound is 2).
#  F4. (a guess) Equal shifts two rows apart (a shift of length 2): 2 points reached (a 3 beside a 9, or a 5 and a 7).
# Outcome (first run): a script error. It allowed flips with corners on the boundary ring (within 5), which change how
# many window triangles meet at a boundary point and so the boundary walk: F0 failed after the 200 random flips, and the
# search could push a point onto the ring, where it was not counted (the "1 point" and some "2 point" results). F1 held
# (A - F = 2, 4, -2, -4 for 1 and 2 rows, in all 24 head-on meetings). The area was also printed for walks that do not
# close, where it means nothing.
# Changed after the first run, before the second: flips need all four corners within 4 (in F0, in the search); the area
# is printed only when the walk closes with no shift. The predictions are as they were.
# Outcome (second run): F0, F1, F3 held; F2, F4 FAILED (the predictions, not the script).
#  F1: in all 24 head-on meetings no shift and A - F = +-2h (2 for one row, 4 for two): they can never clear inside
#      the window, however many flips follow.
#  F3: 2 points reached in all 48 crossing meetings (a 4 and an 8 in 6 of the 24 at 60 degrees, a 5 and a 7 otherwise);
#      with the lower bound, 2 is the fewest exactly.
#  F2: one row apart (A - F = 2 or -2), 3 points reached (5, 5, 8 or 4, 7, 7): exactly the fewest. Two rows apart with
#      A - F = 4, 3 points reached (4, 5, 9); with A - F = -4, no fewer than the 4 they met with (5, 5, 7, 7) within
#      300,000 states, in all 6: whether 3 can be reached there is open.
#  F4: equal shifts two rows apart: 3 points reached (5, 5, 8) in all 24, every search at the cap; whether 2 can be
#      reached is open.
# Writes results/fewest_left.txt.
import os, collections, heapq, random
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
def rot(p, k=1):
    a, b = p
    for _ in range(k % 6): a, b = -b, a + b
    return (a, b)
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def mul(k, p): return (k * p[0], k * p[1])
def nrm(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1]))
def cross(p, q): return p[0] * q[1] - p[1] * q[0]
UNIT = [rot((1, 0), k) for k in range(6)]
R = 14; P = (0, 0); K = 7; RW = 5; CAP = 300000
def canon(t):
    i = t.index(min(t)); return t[i:] + t[:i]
FLAT = []
for i in range(-R - 1, R + 1):
    for j in range(-R - 1, R + 1):
        z = (i, j)
        for t in ((z, add(z, (1, 0)), add(z, (0, 1))), (add(z, (1, 0)), add(z, (1, 1)), add(z, (0, 1)))):
            if all(nrm(p) <= R for p in t): FLAT.append(canon(t))
FLAT = sorted(FLAT); FLATSET = set(FLAT)
ZR = random.Random(20270102); ZT = {}
def Z(t):
    if t not in ZT: ZT[t] = ZR.getrandbits(64)
    return ZT[t]
class Tri:
    def __init__(self, tris=FLAT):
        self.de = {}; self.deg = collections.Counter(); self.out = collections.defaultdict(set); self.h = 0
        for t in sorted(tris): self._add(t)
    def _add(self, t):
        a, b, c = t; self.h ^= Z(canon(t))
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            self.de[(x, y)] = z; self.deg[x] += 1; self.out[x].add(y)
    def _rem(self, t):
        a, b, c = t; self.h ^= Z(canon(t))
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            del self.de[(x, y)]; self.deg[x] -= 1; self.out[x].discard(y)
    def tris(self): return frozenset(canon((x, y, z)) for (x, y), z in self.de.items())
    def copy(self): return Tri(self.tris())
    def can_flip(self, u, v):
        if (u, v) not in self.de or (v, u) not in self.de: return False
        w, x = self.de[(u, v)], self.de[(v, u)]
        if w == x or (w, x) in self.de or (x, w) in self.de: return False
        if self.deg[u] <= 3 or self.deg[v] <= 3: return False
        return all(nrm(p) <= R - 2 for p in (u, v, w, x))
    def flip(self, u, v):
        w, x = self.de[(u, v)], self.de[(v, u)]
        self._rem((u, v, w)); self._rem((v, u, x)); self._add((u, x, w)); self._add((x, v, w))
        return w, x
def inwin(t, c=P, r=RW): return all(nrm(sub(p, c)) <= r for p in t)
def walk(T, c=P, r=RW):
    """(turn in 60-degree steps, shift, area A in triangles, F) round the window; None if no simple loop."""
    D = [t for t in T.tris() if inwin(t, c, r)]
    de = set()
    for (a, b, z) in D: de |= {(a, b), (b, z), (z, a)}
    bnd = [(x, y) for (x, y) in de if (y, x) not in de]
    nxt = {}
    for x, y in bnd:
        if x in nxt: return None
        nxt[x] = y
    tc = collections.Counter(p for t in D for p in t)
    st = sorted(e for e in bnd if canon((e[0], e[1], T.de[e])) in FLATSET and
                ((e[1], e[0]) not in T.de or canon((e[1], e[0], T.de[(e[1], e[0])])) in FLATSET))
    if not st: return None
    x0, y0 = st[0]; d = UNIT.index(sub(y0, x0)); s = (0, 0); pts = [s]; turn = 0; x, y = x0, y0; n = 0
    while True:
        s = add(s, UNIT[d]); pts.append(s); n += 1; t = 3 - tc[y]; turn += t; d = (d + t) % 6
        x, y = y, nxt[y]
        if (x, y) == (x0, y0) or n > len(bnd): break
    if n != len(bnd): return None
    A = sum(cross(pts[k], pts[k + 1]) for k in range(len(pts) - 1))
    return (turn - 6, s, A, len(D))
def glide(T, a, b, e):
    u, v = add(a, e), b
    if not T.can_flip(u, v) or {T.de[(u, v)], T.de[(v, u)]} != {a, add(b, e)}: return False
    if not (T.deg[a] == 5 and T.deg[b] == 7 and T.deg[u] == 6 and T.deg[add(b, e)] == 6): return False
    T.flip(u, v); return True

# ---------- F0 ----------
T = Tri(); w0 = walk(T); line('F0 flat window: turn, shift, A, F = %s' % (w0,))
check('F0', w0[0] == 0 and w0[1] == (0, 0) and w0[2] == w0[3])
T.flip((0, 0), (1, 0)); w1 = walk(T); line('F0 window with one fresh flip: %s' % (w1,))
check('F0', w1[0] == 0 and w1[1] == (0, 0) and w1[2] == w1[3])
rng = random.Random(7); done = 0
while done < 200:
    e = rng.choice(sorted(k for k in T.de if inwin((k[0], k[1], T.de[k]), P, RW - 1)))
    u, v = min(e), max(e)
    if T.can_flip(u, v) and all(nrm(sub(z, P)) <= RW - 1 for z in (u, v, T.de[(u, v)], T.de[(v, u)])):
        T.flip(u, v); done += 1
w2 = walk(T); line('F0 after 200 random flips inside: %s' % (w2,))
check('F0', w2 == w1)

# ---------- moving pairs and meetings ----------
TYPES = []
for o in range(3):
    u, v = (0, 0), UNIT[o]; T0 = Tri(); w, x = T0.flip(u, v)
    for a in (u, v):
        for b in (w, x):
            for k in range(6):
                T = T0.copy()
                if not glide(T, a, b, UNIT[k]): continue
                a2, b2 = add(a, UNIT[k]), add(b, UNIT[k])
                for _ in range(3):
                    glide(T, a2, b2, UNIT[k]); a2, b2 = add(a2, UNIT[k]), add(b2, UNIT[k])
                TYPES.append(dict(o=o, a=a, b=b, e=UNIT[k], s=walk(T, a2, 2)[1]))
line('%d moving pairs found (expected 12)' % len(TYPES))
def ang(s1, s2):
    k = (UNIT.index(s2) - UNIT.index(s1)) % 6; return 60 * min(k, 6 - k)
def meet(t1, c1, t2, c2):
    T = Tri(); T.flip(c1, add(c1, UNIT[t1['o']])); T.flip(c2, add(c2, UNIT[t2['o']]))
    pos = {1: [add(c1, t1['a']), add(c1, t1['b'])], 2: [add(c2, t2['a']), add(c2, t2['b'])]}
    moved = {1: 0, 2: 0}
    for i, t in ((1, t1), (2, t2)):
        while moved[i] < K and glide(T, pos[i][0], pos[i][1], t['e']):
            pos[i] = [add(pos[i][0], t['e']), add(pos[i][1], t['e'])]; moved[i] += 1
    met = moved[1] >= 1 and moved[2] >= 1 and all(nrm(sub(p, P)) <= 4 for i in (1, 2) for p in pos[i])
    return T, met
def search(T0, lb):
    region = [p for p in list(T0.deg) if nrm(sub(p, P)) <= RW - 1]
    T = T0.copy()
    def score():
        c = [(p, T.deg[p]) for p in region if T.deg[p] != 6]
        return len(c), sum(abs(n - 6) for p, n in c), frozenset(c)
    n0, w0, c0 = score(); best = (n0, c0, ())
    heap = [(n0, w0, 0, 0, ())]; seen = {T.h}; cnt = 1
    while heap and len(seen) < CAP:
        n, wt, ln, _, path = heapq.heappop(heap)
        undo = [T.flip(*f) for f in path]
        odd = [p for p in region if T.deg[p] != 6]
        near = set(odd) | {q for p in odd for q in T.out[p]}
        cands = set()
        for p in near:
            for q in T.out[p]:
                a, b = min(p, q), max(p, q)
                if T.can_flip(a, b) and all(nrm(sub(z, P)) <= RW - 1 for z in (a, b, T.de[(a, b)], T.de[(b, a)])):
                    cands.add((a, b))
        for (a, b) in sorted(cands):
            w, x = T.flip(a, b)
            if T.h not in seen:
                seen.add(T.h); n2, w2, c2 = score(); pth = path + ((a, b),)
                if n2 < best[0]: best = (n2, c2, pth)
                heapq.heappush(heap, (n2, w2, ln + 1, cnt, pth)); cnt += 1
            T.flip(w, x)
        for w, x in reversed(undo): T.flip(w, x)
        if best[0] <= lb: break
    return best, len(seen)

cases = []
for i, t1 in enumerate(TYPES):
    for j, t2 in enumerate(TYPES):
        if j > i and t1['e'] not in (t2['e'], mul(-1, t2['e'])):
            cases.append(('crossing', 'crossing %d-%d' % (i, j), t1, sub(sub(P, t1['a']), mul(K, t1['e'])),
                          t2, sub(sub(P, t2['a']), mul(K, t2['e'])), None))
for o in range(3):
    ts = [t for t in TYPES if t['o'] == o]
    for i, tA in enumerate(ts):
        for tB in ts[i + 1:]:
            if tA['a'] == tB['a'] or tA['b'] == tB['b'] or tB['e'] != mul(-1, tA['e']): continue
            e = tA['e']
            for dd in (-3, -2, -1, 0, 1, 2, 3):
                c1 = sub(sub(P, tA['a']), mul(K, e)); c2 = sub(add(add(P, mul(dd, rot(e, 1))), mul(K, e)), tB['a'])
                m1 = add(add(c1, tA['a']), add(c1, tA['b'])); m2 = add(add(c2, tB['a']), add(c2, tB['b']))
                dm = sub(m2, m1); rw = cross(e, dm) / 2
                if 0 < abs(rw) <= 2: cases.append(('head on', 'head on rows %g' % rw, tA, c1, tB, c2, rw))
    for tA in ts:
        for dd in (-2, 2):
            c1 = sub(sub(P, tA['a']), mul(K, tA['e']))
            cases.append(('side by side', 'side by side rows %d' % dd, tA, c1, tA,
                          sub(sub(add(P, mul(dd, rot(tA['e'], 1))), tA['a']), mul(K, tA['e'])), dd))
line('%d meetings (order: first moves first); search cap %d states' % (len(cases), CAP))
tally = collections.defaultdict(collections.Counter)
for fam, label, t1, c1, t2, c2, rw in cases:
    T, met = meet(t1, c1, t2, c2)
    a = ang(t1['s'], t2['s']); ssum = add(t1['s'], t2['s'])
    if not met: line('%-22s did not meet' % label); tally[(fam, a)]['not met'] += 1; continue
    wk = walk(T)
    lb = 2 if wk[1] != (0, 0) else (3 if wk[2] != wk[3] else 0)
    (n, cfg, pth), seen = search(T, lb)
    kinds = '-'.join(str(k) for k in sorted(d for p, d in cfg)) or 'none'
    af = ('A - F = %d' % (wk[2] - wk[3])) if wk[1] == (0, 0) else 'walk does not close'
    line('%-22s %3d deg: shift %s, turn %d, %s; fewest found %d (%s) in %d flips; %d states'
         % (label, a, wk[1], wk[0], af, n, kinds, len(pth), seen))
    check('F0', wk[0] == 0 and wk[1] == ssum, label)
    tk = tally[(fam, a)]; tk['meetings'] += 1; tk['fewest %d' % n] += 1; tk[('A-F %d' % (wk[2] - wk[3])) if wk[1] == (0, 0) else 'open walk'] += 1
    tk['kinds ' + kinds] += 1
    if fam == 'head on':
        check('F1', wk[1] == (0, 0) and abs(wk[2] - wk[3]) == 2 * abs(rw), '%s A-F %d' % (label, wk[2] - wk[3]))
        check('F2', n == 3, label)
    elif fam == 'crossing': check('F3', n == 2, label)
    else: check('F4', n == 2, label)
line(); line('Tally:')
for k in sorted(tally): line('  %s %d degrees: %s' % (k[0], k[1], dict(sorted(tally[k].items()))))
line()
for n in ('F0', 'F1', 'F2', 'F3', 'F4'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'fewest_left.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

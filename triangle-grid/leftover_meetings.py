# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Curved points", "Meetings"), and the reading
# of polarity as space (follows fewest_left.py, whose open cases it takes up).
# Written on 2 Jan 2027. Predictions written here before the first run; the moves, readings and the distance argument are
# mine. A test of its own: it imports nothing from the other meeting scripts and reads none of their results; the
# construction is written out again (as in fewest_left.py: edge flips; the twelve moving pairs of a fresh flip; meetings
# in the order "first moves first"; a window of radius 5 about the meeting, flips with all four corners within 4).
#
# Distance (by hand, my argument): going once round two points with 6 - m and 6 + m triangles, d apart as laid out in
# the plane, turns by -m*60 and then +m*60 degrees about two different centres, which leaves a shift of length
# 2 sin(m*30 degrees) d: d for a 5 and a 7, sqrt(3) d for a 4 and an 8, 2 d for a 3 and a 9. An edge lies out with
# length 1.
# Predictions (written before the first run).
#  L1. Crossing lines at 60 degrees (a shift of length sqrt(3)): in every two-point remainder found, a 5 and a 7 never
#      share an edge (they lie sqrt(3) apart; by hand), and a 4 and an 8 always do (they lie 1 apart; a guess that lying 1
#      apart here means an edge).
#  L2. (a guess) Equal shifts two rows apart (a shift of length 2): with the larger search, two points are reached (a 5
#      and a 7, 2 apart, or a 3 beside a 9).
#  L3. (a guess) Opposite shifts two rows apart with two points too many (A - F = -4): three points are reached, as with
#      two too few.
# Search (my pick, not exhaustive): best first, twice, toward fewer points, once next by a smaller sum of |count - 6|
# and once next by fewer flips only; each flip with a corner at or next to a point whose count is not six; at most
# 500,000 states seen each (64-bit hash). For L1, the search goes on for 20,000 states after the first two-point state
# and keeps every two-point state seen. A state found proves the count can be reached; an ended search proves nothing.
# Outcome (first run): L1 held; L2, L3 FAILED (the guesses, within the searches). L1: in all 24 meetings at 60 degrees,
# 228 two-point states kept: the 84 with a 5 and a 7 never share an edge, the 144 with a 4 and an 8 always do. L2: equal
# shifts two rows apart go no lower than 3 points (5, 5, 8) in all 24, both searches stopping at 500,000 states. L3:
# opposite shifts two rows apart with two points too many stay at the 4 they met with (5, 5, 7, 7) in all 6, both
# searches at the cap. Whether fewer can be reached there (in a larger window, or with more flips) stays open.
# Writes results/leftover_meetings.txt.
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
R = 14; P = (0, 0); K = 7; RW = 5; CAP = 500000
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
def search(T0, lb, by_weight, keep_after=0):
    region = [p for p in list(T0.deg) if nrm(sub(p, P)) <= RW - 1]
    T = T0.copy()
    def score():
        c = [(p, T.deg[p]) for p in region if T.deg[p] != 6]
        return len(c), sum(abs(n - 6) for p, n in c), frozenset(c)
    n0, w0, c0 = score(); best = (n0, c0, ())
    heap = [(n0, w0 if by_weight else 0, 0, 0, ())]; seen = {T.h}; cnt = 1
    twos = {}; stop_at = None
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
                if n2 == 2 and keep_after:
                    (p1, d1), (p2, d2) = sorted(c2)
                    twos[c2] = ((p1, p2) in T.de)
                    if stop_at is None: stop_at = len(seen) + keep_after
                heapq.heappush(heap, (n2, w2 if by_weight else 0, ln + 1, cnt, pth)); cnt += 1
            T.flip(w, x)
        for w, x in reversed(undo): T.flip(w, x)
        if keep_after:
            if stop_at is not None and len(seen) >= stop_at: break
        elif best[0] <= lb: break
    return best, len(seen), twos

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
line('%d moving pairs found (expected 12)' % len(TYPES))
tally = collections.defaultdict(collections.Counter)
for fam, label, t1, c1, t2, c2, rw in cases:
    a = ang(t1['s'], t2['s'])
    want = (fam == 'crossing' and a == 60) or fam == 'side by side' or fam == 'head on'
    if not want: continue
    T, met = meet(t1, c1, t2, c2)
    if not met: continue
    wk = walk(T)
    if fam == 'head on' and wk[2] - wk[3] != -4: continue
    if fam == 'crossing':
        (n, cfg, pth), seen, twos = search(T, 2, True, keep_after=20000)
        kinds = collections.Counter(tuple(sorted(d for p, d in c)) for c in twos)
        shared = collections.Counter((tuple(sorted(d for p, d in c)), e) for c, e in twos.items())
        line('%-22s 60 deg: %d two-point states kept: %s' % (label, len(twos), ', '.join(
            '%s-%s %s an edge: %d' % (k[0][0], k[0][1], 'sharing' if k[1] else 'not sharing', v) for k, v in sorted(shared.items()))))
        for (k, e), v in shared.items():
            tally['L1'][('%s-%s' % k) + (' share' if e else ' apart')] += v
            if k == (5, 7): check('L1', not e, label)
            if k == (4, 8): check('L1', e, label)
        continue
    lb = 2 if wk[1] != (0, 0) else 3
    res = []
    for by_w in (True, False):
        (n, cfg, pth), seen, _ = search(T, lb, by_w)
        res.append((n, '-'.join(str(d) for d in sorted(dd for p, dd in cfg)), len(pth), seen))
    fewest = min(r[0] for r in res)
    line('%-22s %s, shift %s, %s: by weight %d (%s) in %d flips, %d states; by flips %d (%s) in %d flips, %d states'
         % (label, fam, wk[1], ('A - F = %d' % (wk[2] - wk[3])) if wk[1] == (0, 0) else 'open walk',
            res[0][0], res[0][1], res[0][2], res[0][3], res[1][0], res[1][1], res[1][2], res[1][3]))
    tally['L2' if fam == 'side by side' else 'L3']['fewest %d' % fewest] += 1
    if fam == 'side by side': check('L2', fewest == 2, label)
    else: check('L3', fewest == 3, label)
line(); line('Tally: %s' % {k: dict(v) for k, v in tally.items()})
line()
for n in ('L1', 'L2', 'L3'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'leftover_meetings.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

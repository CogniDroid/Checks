# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Curved points"), and the reading of polarity
# as space (follows meeting_pairs.py and deeper_meetings.py, where what a meeting could leave seemed to differ by order).
# Written on 2 Jan 2027. Predictions written here before the first run; the moves and readings are mine. A test of its
# own: it imports nothing from the other two scripts and reads none of their results; the construction is written out
# again, and it takes every meeting, not those the earlier tests picked out.
#
# What it asks: where two orders of one meeting stop, are the two states joined by flips inside a fixed window about
# the meeting? If they are, the same remainders can be reached from both, and the order changes only how many flips it
# takes. (By hand: every flip can be undone, so in the whole patch the stopping states of all orders are joined through
# the start; inside a window whose boundary stays fixed that argument fails, since the pairs came in from outside.)
# Construction as in meeting_pairs.py, written again here: edge flips; a 5-7 pair (5 at a, 7 at b) moves one step e by
# the flip of the edge a+e - b whose third corners are a and b+e; the twelve moving pairs of a fresh flip; meetings on
# crossing lines, opposite shifts head on 1 or 2 rows apart, equal shifts side by side 2 rows apart; each pair from 7
# steps away, moving by one-flip steps until it stops; three orders (first moves first, second first, taking turns).
# Window: the triangles whose three points lie within 5 of the meeting point; a flip is allowed when its four points all
# lie within 5, which keeps the window's boundary as it is.
# Search (my pick, not exhaustive): from both ends in turn, best first from one stopping state toward the other (and,
# if that finds nothing, from the other toward the first), ordered by how many window triangles still differ, each flip on an edge of a triangle that still differs; states seen are
# known by a 64-bit hash of their triangles; at most 20,000 states expanded each way. A path found joins the two states for
# certain; a search that stops without one proves nothing. Lower bound: a flip takes away two triangles, so it needs at
# least half the differing triangles in flips.
# Predictions (written before the first run).
#  E0. (method) For every meeting the stopping states of the three orders agree outside the window; a state is joined
#      to itself in 0 flips.
#  E1. For every meeting, every two orders' stopping states are joined by flips inside the window (so the route never
#      decides what can be left there, only how many flips it takes).
#  E2. (a guess) Each path found is no longer than the number of one-flip steps by which the two orders' moves differ
#      inside the window, and never longer than 12 flips.
# Outcome (first run): all held. In all 96 meetings every order met and the three stopping states agree outside the
# window. Of the 288 pairs of orders, 153 stop in the very same state and the other 135 are joined inside the window,
# each by the first path tried: 12 in 1 flip, 57 in 2, 42 in 3, 15 in 4, 6 in 5, 3 in 6; never more flips than the
# one-flip steps by which the two orders differ. So inside the window the same remainders can be reached from every
# order; the differences found by meeting_pairs.py (3 flips) and deeper_meetings.py (capped) were the searches' limits.
# Writes results/two_ended_meetings.txt.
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
UNIT = [rot((1, 0), k) for k in range(6)]
R = 14; P = (0, 0); K = 7; RW = 5; CAP = 20000
def canon(t):
    i = t.index(min(t)); return t[i:] + t[:i]
FLAT = []
for i in range(-R - 1, R + 1):
    for j in range(-R - 1, R + 1):
        z = (i, j)
        for t in ((z, add(z, (1, 0)), add(z, (0, 1))), (add(z, (1, 0)), add(z, (1, 1)), add(z, (0, 1)))):
            if all(nrm(p) <= R for p in t): FLAT.append(canon(t))
FLAT = sorted(FLAT)
ZR = random.Random(20270102); ZT = {}
def Z(t):
    if t not in ZT: ZT[t] = ZR.getrandbits(64)
    return ZT[t]
def inwin(t): return all(nrm(sub(p, P)) <= RW for p in t)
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
def circuit_shift(T, c, r):
    D = [t for t in T.tris() if all(nrm(sub(p, c)) <= r for p in t)]
    de = set()
    for (a, b, z) in D: de |= {(a, b), (b, z), (z, a)}
    bnd = [(x, y) for (x, y) in de if (y, x) not in de]
    nxt = {x: y for x, y in bnd}
    tc = collections.Counter(p for t in D for p in t)
    flat = set(FLAT)
    st = sorted(e for e in bnd if canon((e[0], e[1], T.de[e])) in flat and
                ((e[1], e[0]) not in T.de or canon((e[1], e[0], T.de[(e[1], e[0])])) in flat))
    x0, y0 = st[0]; d = UNIT.index(sub(y0, x0)); s = (0, 0); x, y = x0, y0
    while True:
        s = add(s, UNIT[d]); t = 3 - tc[y]; d = (d + t) % 6; x, y = y, nxt[y]
        if (x, y) == (x0, y0): break
    return s
def glide(T, a, b, e):
    u, v = add(a, e), b
    if not T.can_flip(u, v) or {T.de[(u, v)], T.de[(v, u)]} != {a, add(b, e)}: return False
    if not (T.deg[a] == 5 and T.deg[b] == 7 and T.deg[u] == 6 and T.deg[add(b, e)] == 6): return False
    T.flip(u, v); return True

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
                TYPES.append(dict(o=o, a=a, b=b, e=UNIT[k], s=circuit_shift(T, a2, 2)))
line('%d moving pairs found (expected 12)' % len(TYPES))
def meet(t1, c1, t2, c2, order):
    T = Tri(); T.flip(c1, add(c1, UNIT[t1['o']])); T.flip(c2, add(c2, UNIT[t2['o']]))
    pos = {1: [add(c1, t1['a']), add(c1, t1['b'])], 2: [add(c2, t2['a']), add(c2, t2['b'])]}
    e = {1: t1['e'], 2: t2['e']}; moved = {1: 0, 2: 0}; stop = set(); steps = []
    def step(i):
        if i in stop or moved[i] >= K: return False
        a0 = pos[i][0]
        if glide(T, pos[i][0], pos[i][1], e[i]):
            steps.append((i, a0)); pos[i] = [add(pos[i][0], e[i]), add(pos[i][1], e[i])]; moved[i] += 1; return True
        stop.add(i); return False
    if order == 0:
        while step(1): pass
        while step(2): pass
    elif order == 1:
        while step(2): pass
        while step(1): pass
    else:
        while step(1) | step(2): pass
    met = moved[1] >= 1 and moved[2] >= 1 and all(nrm(sub(p, P)) <= 4 for i in (1, 2) for p in pos[i])
    return T, met, moved
def window(T): return frozenset(t for t in T.tris() if inwin(t))
def join(TA, TB):
    """Best-first search from TA toward TB by flips inside the window. Returns (path length or None, expanded, lower)."""
    target = window(TB); T = TA.copy(); goal_h = TB.h
    def diff(): return len(window(T) - target)
    d0 = diff(); lower = (d0 + 1) // 2
    if T.h == goal_h: return 0, 0, 0
    heap = [(d0, 0, 0, ())]; seen = {T.h}; cnt = 1; expanded = 0
    while heap and expanded < CAP:
        dd, ln, _, path = heapq.heappop(heap); expanded += 1
        undo = [T.flip(*f) for f in path]
        cur = window(T); bad = cur - target
        cands = set()
        for (a, b, c) in bad:
            for uu, vv in ((a, b), (b, c), (c, a)):
                p, q = min(uu, vv), max(uu, vv)
                if T.can_flip(p, q) and all(nrm(sub(z, P)) <= RW for z in (p, q, T.de[(p, q)], T.de[(q, p)])):
                    cands.add((p, q))
        found = None
        for (p, q) in sorted(cands):
            r1 = canon((p, q, T.de[(p, q)])); r2 = canon((q, p, T.de[(q, p)]))
            w, x = T.flip(p, q)
            if T.h == goal_h: found = path + ((p, q),)
            elif T.h not in seen:
                seen.add(T.h)
                n1 = canon((p, x, w)); n2 = canon((x, q, w))
                nd = dd - (r1 in bad) - (r2 in bad) + (n1 not in target) + (n2 not in target)
                heapq.heappush(heap, (nd, ln + 1, cnt, path + ((p, q),))); cnt += 1
            T.flip(w, x)
            if found: break
        for w, x in reversed(undo): T.flip(w, x)
        if found: return len(found), expanded, lower
    return None, expanded, lower

cases = []
for i, t1 in enumerate(TYPES):
    for j, t2 in enumerate(TYPES):
        if j > i and t1['e'] not in (t2['e'], mul(-1, t2['e'])):
            cases.append(('crossing %d-%d' % (i, j), t1, sub(sub(P, t1['a']), mul(K, t1['e'])),
                          t2, sub(sub(P, t2['a']), mul(K, t2['e']))))
for o in range(3):
    ts = [t for t in TYPES if t['o'] == o]
    for i, tA in enumerate(ts):
        for tB in ts[i + 1:]:
            if tA['a'] == tB['a'] or tA['b'] == tB['b'] or tB['e'] != mul(-1, tA['e']): continue
            e = tA['e']
            for dd in (-3, -2, -1, 0, 1, 2, 3):
                c1 = sub(sub(P, tA['a']), mul(K, e)); c2 = sub(add(add(P, mul(dd, rot(e, 1))), mul(K, e)), tB['a'])
                m1 = add(add(c1, tA['a']), add(c1, tA['b'])); m2 = add(add(c2, tB['a']), add(c2, tB['b']))
                dm = sub(m2, m1); rw = (e[0] * dm[1] - e[1] * dm[0]) / 2
                if 0 < abs(rw) <= 2: cases.append(('head on rows %g' % rw, tA, c1, tB, c2))
    for tA in ts:
        for dd in (-2, 2):
            c1 = sub(sub(P, tA['a']), mul(K, tA['e']))
            cases.append(('side by side rows %d' % dd, tA, c1, tA,
                          sub(sub(add(P, mul(dd, rot(tA['e'], 1))), tA['a']), mul(K, tA['e']))))
line('%d meetings; every two orders that stop differently are searched (window radius %d, cap %d states)'
     % (len(cases), RW, CAP))
ORD = ('first moves first', 'second moves first', 'taking turns')
tally = collections.Counter(); lengths = collections.Counter()
for label, t1, c1, t2, c2 in cases:
    st = [meet(t1, c1, t2, c2, o) for o in range(3)]
    if not all(s[1] for s in st):
        line('%-22s not every order met; skipped' % label); tally['skipped'] += 1; continue
    outside = {frozenset(t for t in s[0].tris() if not inwin(t)) for s in st}
    check('E0', len(outside) == 1, '%s outside the window' % label)
    check('E0', join(st[0][0], st[0][0])[0] == 0, '%s to itself' % label)
    rows = []
    for a, b in ((0, 1), (0, 2), (1, 2)):
        if st[a][0].h == st[b][0].h: rows.append('%d=%d' % (a, b)); tally['same state'] += 1; continue
        n, ex, lo = join(st[a][0], st[b][0])
        if n is None:
            n, ex2, lo = join(st[b][0], st[a][0]); ex += ex2
        stepdiff = sum(abs(st[a][2][i] - st[b][2][i]) for i in (1, 2))
        rows.append('%d-%d: %s (at least %d; steps differ by %d; %d expanded)'
                    % (a, b, 'joined in %d flips' % n if n is not None else 'NOT JOINED', lo, stepdiff, ex))
        if n is None: tally['not joined'] += 1
        else:
            tally['joined'] += 1; lengths[n] += 1
            check('E2', n <= stepdiff and n <= 12, '%s %d-%d: %d flips, steps differ by %d' % (label, a, b, n, stepdiff))
        check('E1', n is not None, '%s %d-%d' % (label, a, b))
    line('%-22s %s' % (label, '; '.join(rows)))
line(); line('pairs of orders: %s; path lengths found: %s' % (dict(tally), dict(sorted(lengths.items()))))
line()
for n in ('E0', 'E1', 'E2'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'two_ended_meetings.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

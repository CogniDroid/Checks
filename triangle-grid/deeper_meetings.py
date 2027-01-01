# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("Curved points"), and the reading of polarity
# as space (follows meeting_pairs.py, whose "what is left differs by order" rested on a search of only three flips).
# Written on 1 Jan 2027. Predictions written here before the first run; the moves and readings are mine. A test of its
# own: it imports nothing from meeting_pairs.py and reads none of its results; the construction is written out again.
#
# What it asks: is what a meeting of two 5-7 pairs leaves really set by the route, or only how many flips it takes?
# Moves and readings as in meeting_pairs.py, written again here: an edge flip replaces the two triangles on an edge u-v
# (third corners w, x) by the two on w-x; points never move. A 5-7 pair (5 at a, 7 at b) moves one step e by the flip
# of the edge a+e - b whose third corners are a and b+e. Shift round a disk: walk its boundary counterclockwise, one
# unit step per edge, turning left (3 - t)*60 degrees at a point with t triangles of the disk; the step left over is the
# shift. Pairs: the four ways a fresh flip's points part (two ways of pairing, each along its own line).
# Meetings: the same three families (crossing lines; opposite shifts head on, 0 to 2 rows apart; equal shifts side by
# side, 2 rows apart), each pair from 7 steps away moving by one-flip steps until it stops, in three orders (first moves
# first, second first, taking turns).
# Search (my pick, not exhaustive): from where the pairs stop, breadth first, up to 6 flips, each flip having at least
# one of its four corners at, or next to, a point whose count is not six, inside radius 5 of the meeting; states already
# seen are not visited again; at most 40,000 states per meeting and order (a run that hits the cap is marked).
# Predictions (written before the first run).
#  D0. (method) Round every state reached, the shift is the sum of the two pairs' shifts and there is no turn.
#  D1. With up to 6 flips, the three orders of a meeting reach the same fewest number of points, and the same kinds of
#      remainder (the multisets of counts): the route changes how many flips are needed, not what can be left.
#  D2. Fewest points: 120 degrees, 2 (one 5-7 pair); 60 degrees, 2; opposite shifts one or two rows apart, 0 (they clear,
#      their shifts summing to nothing); equal shifts two rows apart, 2.
# Outcome (first run): stopped by the machine for lack of memory before its first meeting (it kept a full copy of the
# patch for every state), so no prediction was tried.
# Changed after the first run, before the second: a state is kept as its flips from where the pairs stopped, replayed
# when it is expanded; states already seen are known by a 64-bit hash of all their triangles (each triangle a fixed
# random number, the hash their exclusive or; two different states sharing a hash is possible but not expected).
# Nothing else changed.
# Outcome (second run): every one of the 288 searches (96 meetings, three orders, all met) stopped at the cap of 40,000
# states before reaching 6 flips (the log does not say at which depth), so D1 and D2 are tried only within those states.
# D0 held. D1 FAILED in 18 of 96 meetings: at 60 degrees the three orders always reach 2 points, but in 12 of 24 not the
# same kinds (a 4 and an 8 found from one order and not another); at 120 degrees 2 points in 66 runs and 4 in 6, the
# orders disagreeing in 6 of 24; head on and side by side the orders always agree. D2 FAILED: opposite shifts one or two
# rows apart never clear (3 points in 54 runs, 4 in 18); equal shifts two rows apart leave 4 points in all 72 runs, never
# 2. Since every search was capped, whether any of this is the route or the cap is not settled here.
# Writes results/deeper_meetings.txt.
import os, collections, time, random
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
R = 14; P = (0, 0); K = 7; DEPTH = 6; CAP = 40000
def canon(t):
    i = t.index(min(t)); return t[i:] + t[:i]
FLAT = []
for i in range(-R - 1, R + 1):
    for j in range(-R - 1, R + 1):
        z = (i, j)
        for t in ((z, add(z, (1, 0)), add(z, (0, 1))), (add(z, (1, 0)), add(z, (1, 1)), add(z, (0, 1)))):
            if all(nrm(p) <= R for p in t): FLAT.append(canon(t))
FLAT = frozenset(FLAT)
ZR = random.Random(20270101); ZT = {}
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
def circuit(T, c, r):
    D = [t for t in T.tris() if all(nrm(sub(p, c)) <= r for p in t)]
    de = set()
    for (a, b, z) in D: de |= {(a, b), (b, z), (z, a)}
    bnd = [(x, y) for (x, y) in de if (y, x) not in de]
    nxt = {}
    for x, y in bnd:
        if x in nxt: return None
        nxt[x] = y
    tc = collections.Counter(p for t in D for p in t)
    st = sorted(e for e in bnd if canon((e[0], e[1], T.de[e])) in FLAT and
                ((e[1], e[0]) not in T.de or canon((e[1], e[0], T.de[(e[1], e[0])])) in FLAT))
    if not st: return None
    x0, y0 = st[0]; d = UNIT.index(sub(y0, x0)); s = (0, 0); turn = 0; x, y = x0, y0; n = 0
    while True:
        s = add(s, UNIT[d]); n += 1; t = 3 - tc[y]; turn += t; d = (d + t) % 6
        x, y = y, nxt[y]
        if (x, y) == (x0, y0) or n > len(bnd): break
    return (turn - 6, s) if n == len(bnd) else None
def glide(T, a, b, e):
    u, v = add(a, e), b
    if not T.can_flip(u, v) or {T.de[(u, v)], T.de[(v, u)]} != {a, add(b, e)}: return False
    if not (T.deg[a] == 5 and T.deg[b] == 7 and T.deg[u] == 6 and T.deg[add(b, e)] == 6): return False
    T.flip(u, v); return True

# the moving pairs of a fresh flip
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
                TYPES.append(dict(o=o, a=a, b=b, e=UNIT[k], s=circuit(T, a2, 2)[1]))
line('%d moving pairs found (expected 12)' % len(TYPES))
def ang(s1, s2):
    k = (UNIT.index(s2) - UNIT.index(s1)) % 6; return 60 * min(k, 6 - k)
def meet(t1, c1, t2, c2, order):
    T = Tri(); T.flip(c1, add(c1, UNIT[t1['o']])); T.flip(c2, add(c2, UNIT[t2['o']]))
    pos = {1: [add(c1, t1['a']), add(c1, t1['b'])], 2: [add(c2, t2['a']), add(c2, t2['b'])]}
    e = {1: t1['e'], 2: t2['e']}; moved = {1: 0, 2: 0}; stop = set()
    def step(i):
        if i in stop or moved[i] >= K: return False
        if glide(T, pos[i][0], pos[i][1], e[i]):
            pos[i] = [add(pos[i][0], e[i]), add(pos[i][1], e[i])]; moved[i] += 1; return True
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
    return T, met
def search(T0):
    region = [p for p in list(T0.deg) if nrm(sub(p, P)) <= 5]
    T = T0.copy()
    def pts(): return frozenset((p, T.deg[p]) for p in region if T.deg[p] != 6)
    seen = {T.h}; layer = [()]
    c0 = pts(); best = [len(c0), 0, {c0: ()}]; capped = False
    for d in range(1, DEPTH + 1):
        nxt = []
        for path in layer:
            undo = [T.flip(*f) for f in path]
            odd = {p for p, n in pts()}
            near = set(odd) | {q for p in odd for q in T.out[p]}
            cands = set()
            for p in near:
                for q in T.out[p]:
                    if nrm(sub(p, P)) <= 5 and nrm(sub(q, P)) <= 5:
                        for (uu, vv) in ((p, q), (q, p)):
                            if uu < vv and T.can_flip(uu, vv) and nrm(sub(T.de[(uu, vv)], P)) <= 5 \
                                    and nrm(sub(T.de[(vv, uu)], P)) <= 5:
                                cands.add((uu, vv))
            for (uu, vv) in sorted(cands):
                w, x = T.flip(uu, vv)
                if T.h not in seen:
                    seen.add(T.h); c = pts(); pth = path + ((uu, vv),)
                    if len(c) < best[0]: best = [len(c), d, {c: pth}]
                    elif len(c) == best[0] and c not in best[2]: best[2][c] = pth
                    nxt.append(pth)
                    if len(seen) >= CAP: capped = True
                T.flip(w, x)
                if capped: break
            for w, x in reversed(undo): T.flip(w, x)
            if capped: break
        layer = nxt
        if capped or not layer: break
    return tuple(best), len(seen), capped
def kinds(cfgs): return frozenset(tuple(sorted(n for p, n in c)) for c in cfgs)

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
            cases.append(('side by side rows %d' % dd, tA, c1, tA, sub(sub(add(P, mul(dd, rot(tA['e'], 1))), tA['a']), mul(K, tA['e']))))
line('%d meetings, three orders each, search up to %d flips, cap %d states' % (len(cases), DEPTH, CAP))
t0 = time.time(); tally = collections.defaultdict(collections.Counter)
for label, t1, c1, t2, c2 in cases:
    a = ang(t1['s'], t2['s']); ssum = add(t1['s'], t2['s']); fam = label.split(' rows')[0].split(' ')[0]
    rows = []
    for order in range(3):
        T, met = meet(t1, c1, t2, c2, order)
        if not met: rows.append(None); continue
        (m, d, cfgs), n, capped = search(T)
        sh = set()
        for c, pth in cfgs.items():
            T2 = T.copy()
            for f in pth: T2.flip(*f)
            sh.add(circuit(T2, P, 6))
        check('D0', sh == {(0, ssum)}, '%s order %d %s' % (label, order, sh))
        rows.append((m, d, kinds(cfgs), n, capped))
    done = [r for r in rows if r]
    same_m = len({r[0] for r in done}) == 1; same_k = len({r[2] for r in done}) == 1
    line('%-22s %3d deg: %s; same fewest %s, same kinds %s' % (label, a, ' | '.join(
        'not met' if r is None else '%d points (first at %d flips; %s; %d states%s)' % (
            r[0], r[1], ' or '.join('-'.join(map(str, k)) or 'none' for k in sorted(r[2])), r[3], ', CAP' if r[4] else '')
        for r in rows), same_m, same_k))
    if len(done) >= 2: check('D1', same_m and same_k, label)
    fk = (fam, a); tally[fk]['meetings'] += 1
    for r in done:
        tally[fk]['fewest %d' % r[0]] += 1; tally[fk]['capped'] += r[4]
    if len(done) >= 2: tally[fk]['orders agree'] += same_m and same_k
    want = {('crossing', 120): 2, ('crossing', 60): 2, ('head', 180): 0, ('side', 0): 2}[fk]
    check('D2', all(r[0] == want for r in done), label)
line(); line('Tally (runs are meetings times orders that met):')
for k in sorted(tally): line('  %s %d degrees: %s' % (k[0], k[1], dict(tally[k])))
line('time %.0f s' % (time.time() - t0)); line()
for n in ('D0', 'D1', 'D2'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'deeper_meetings.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

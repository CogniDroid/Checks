# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 1 ("What folding allows"), and the reading of
# polarity as space (follows curvature_points.py: going round a 5-7 pair leaves a shift and no turn).
# Written on 31 Dec 2026. Predictions written here before the first run; the moves and readings are mine. A test of its
# own: it shares no code or result with curvature_points.py, field_curved_points.py or one_sided.py.
#
# What it asks: when 5-7 pairs meet, what is left, and does it depend on the route?
# Move (my construction): an edge flip. The two triangles that share an edge u-v, with third corners w and x, are
# replaced by the two triangles that share the edge w-x. Points never move; only which triangles meet at them changes.
# In the flat grid one flip leaves 5 triangles at u and v and 7 at w and x. A 5-7 pair (5 at a, 7 at b, next to each
# other) moves one step e when the flip of the edge a+e - b, whose third corners are a and b+e, turns a and b back to
# six and a+e, b+e into 5 and 7; nothing else changes.
# Readings:
#  - points: inner points where the number of triangles is not six;
#  - turn and shift round a disk (a Burgers circuit): walk the disk's boundary counterclockwise, laying each edge in
#    the plane as a unit step, turning left by (3 - t)*60 degrees at a boundary point with t triangles of the disk; the
#    total turn less 360 degrees is the turn, the step left over on return is the shift. The first edge is laid as it
#    lies in the flat grid (an edge never touched);
#  - carried signs (my reading of the field as one sign per point): each point keeps the sign of its own place,
#    + unless (i - j) mod 3 = 1, through every flip; the triangle rule asks that no triangle has three equal signs (in
#    the flat grid each triangle has one point of each kind, so exactly one -);
#  - places: where every inner point has six triangles, the triangles laid out in the plane from the boundary give each
#    point a place, compared with its own.
# Predictions (written before the first run).
#  C0. (method) The flat patch: no points; the carried signs keep the triangle rule in every triangle; every disk: no
#      turn and no shift; laid out from the boundary, every point lands on its own place. Round the whole patch: no
#      turn and no shift after any flips (its boundary is never touched).
#  P1. One flip: 5 triangles at the two ends of the flipped edge, 7 at its two third corners, all others six; round a
#      disk holding them, no turn and no shift. The carried signs fail the triangle rule in exactly one of the two new
#      triangles, or in none when the two 7-points are star centres (by hand: each new triangle lacks one kind of point).
#  P2. The four points of one flip pair off into two 5-7 pairs that move apart along one line, one flip a step. Once
#      apart, a pair moves by one flip in exactly two directions, opposite, along that line; the shift round it is a
#      unit step along the line, opposite for the two pairs of one flip, and moving keeps it.
#  P3. (my claim of today) Round a disk that holds two meeting pairs and nothing else: no turn, and the shift is the sum
#      of the two pairs' shifts, before and after they meet, whatever the route and whatever flips follow inside.
#  P4. Two pairs of one flip that meet again on their line clear by one flip, whatever the route (back the way it came;
#      the partner following; both moving apart and one coming back past the start), and the patch is then exactly as
#      at first: the same triangles, every point at its own place. While they are apart the carried signs fail the
#      triangle rule somewhere between them (a trace); the trace goes when they clear.
#  P5. Pairs on crossing lines: with shifts at 120 degrees they can end as one pair whose shift is the sum (a unit
#      step); at 60 degrees at least four points stay (a guess: one 5 next to one 7 carries only a unit step, by P2).
#  P6. Opposite shifts, head on: on one line they clear completely; on lines one or two rows apart at least four points
#      stay. Equal shifts side by side, one or two rows apart: at least four points stay.
#  P7. For each meeting, the points left are the same whichever pair moves first, or if they take turns (a guess); the
#      shift left is the same by P3.
# "Stay" and "can end" mean: within three flips inside a window of radius 2 about the meeting, after the pairs have
# moved as far as one-flip steps take them (at most 7 steps each).
# Changed after the first run, before the second: the first run stopped at P6 with a script error (its code took the
# movable pairs of one flip to be two; the run found four, two ways of pairing); P6 now takes the two pairs of each way
# of pairing in turn. Nothing else changed.
# Outcome (second run): P1 held. P2 FAILED in part: the four points of one flip pair off in both ways, and each way
# parts along its own line (the two lines 60 degrees apart); the rest of P2 held (once apart, a pair moves only along
# its line, both ways; the shift round it is a unit step along the line, opposite for the two pairs of one way). Four
# failures were the script's, not the grid's: C0 (the walk round the whole patch wanted an outer triangle beside its
# first edge, and the patch's boundary has none); P4 (the partner was taken from the other way of pairing, so two of the
# three routes never ran); P3 (it failed only where the two pairs never moved, two flips side by side blocking each
# other, so nothing met); P6 ("one line" was coded as the two 5-points on one line, not the two pairs). P5 FAILED at 60
# degrees: two points stay in every meeting, never four. P7 as coded also compared where the pairs stop, which the
# prediction does not speak of.
# Changed after the second run, before the third: the first edge of a walk may lie on the patch's boundary; the partner
# is the other pair of the same way of pairing; a meeting counts only if both pairs have moved and all four of their
# points are within 4 of the meeting point (otherwise it is listed as not met and not checked); "rows apart" is read
# from the pairs' midpoints (the offset of the line through one midpoint from the line through the other); P7 compares
# the fewest points left, and where the pairs stop is listed beside it. The predictions are as they were.
# Outcome (third run): C0, P1, P3, P4 held; P2, P5, P6, P7 FAILED (the predictions, not the script).
#  P2: as in the second run (both ways of pairing, each along its own line; the rest held).
#  P3: in every meeting that happened, in every order: no turn, and the shift round it is the sum of the two pairs'
#      shifts, also after up to three more flips.
#  P4: all three routes clear by one flip and give back the same triangles, every point at its own place; the trace (4
#      or 6 triangles failing the rule) goes. Not predicted: coming back past the start, the trace was gone before the
#      last flip.
#  P5: at 120 degrees one 5-7 pair with the summed shift stays, except in 9 of the 72 runs (24 meetings, three orders),
#      where the pairs stopped too far apart and four points stay within three flips; at 60 degrees two points stay in
#      68 runs and three in 4: a 4 and an 8, or a 5 and a 7 whose shift is not a unit step.
#  P6: opposite shifts head on clear on the pairs' own line in every order (6 meetings); one or two rows apart, three
#      points stay in 63 of 72 runs and four in 9 (for instance 5, 5, 8 or 4, 7, 7). Equal shifts one row apart never
#      met (the two flips side by side block both pairs from the first step); two rows apart, three points stay in 36
#      runs and four in 36.
#  P7: the shift left never depends on the order (P3); the fewest points left differ by order in 54 of the 102 meetings
#      (all 24 crossings at 60 degrees, 18 of 24 at 120, 12 of 24 head on off the line; none of the 6 head on on the line
#      or the 24 side by side).
# Writes results/meeting_pairs.txt.
import os, collections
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
def sgn(p): return -1 if (p[0] - p[1]) % 3 == 1 else 1
UNIT = [rot((1, 0), k) for k in range(6)]      # (1,0) (0,1) (-1,1) (-1,0) (0,-1) (1,-1), at 0, 60, ..., 300 degrees
def deg_of(s): return 60 * UNIT.index(s) if s in UNIT else None
R = 14

def canon(t):
    i = t.index(min(t)); return t[i:] + t[:i]
def flat_tris():
    T = []
    for i in range(-R - 1, R + 1):
        for j in range(-R - 1, R + 1):
            z = (i, j)
            for t in ((z, add(z, (1, 0)), add(z, (0, 1))), (add(z, (1, 0)), add(z, (1, 1)), add(z, (0, 1)))):
                if all(nrm(p) <= R for p in t): T.append(canon(t))
    return T
FLAT = frozenset(flat_tris())

class Tri:
    def __init__(self, tris=FLAT):
        self.de = {}; self.deg = collections.Counter(); self.out = collections.defaultdict(set)
        for t in tris: self._add(t)
    def _add(self, t):
        a, b, c = t
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            assert (x, y) not in self.de
            self.de[(x, y)] = z; self.deg[x] += 1; self.out[x].add(y)
    def _rem(self, t):
        a, b, c = t
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            assert self.de[(x, y)] == z
            del self.de[(x, y)]; self.deg[x] -= 1; self.out[x].discard(y)
    def copy(self): return Tri(self.tris())
    def tris(self): return frozenset(canon((x, y, z)) for (x, y), z in self.de.items())
    def can_flip(self, u, v):
        if (u, v) not in self.de or (v, u) not in self.de: return False
        w, x = self.de[(u, v)], self.de[(v, u)]
        if w == x or (w, x) in self.de or (x, w) in self.de: return False
        if self.deg[u] <= 3 or self.deg[v] <= 3: return False
        return all(nrm(p) <= R - 2 for p in (u, v, w, x))
    def flip(self, u, v):
        assert self.can_flip(u, v)
        w, x = self.de[(u, v)], self.de[(v, u)]
        self._rem((u, v, w)); self._rem((v, u, x))
        self._add((u, x, w)); self._add((x, v, w))
        return w, x

def points(T, c=(0, 0), r=None):
    return {p: T.deg[p] for p in list(T.deg)
            if nrm(p) < R and T.deg[p] != 6 and (r is None or nrm(sub(p, c)) <= r)}
def broken(T): return sorted(t for t in T.tris() if sgn(t[0]) == sgn(t[1]) == sgn(t[2]))
def circuit(T, c, r):
    """(turn in steps of 60 degrees, shift) round the disk of triangles within r of c; None if its boundary is not
    one simple loop or no untouched edge is on it."""
    D = [t for t in T.tris() if all(nrm(sub(p, c)) <= r for p in t)]
    de = set()
    for (a, b, z) in D: de |= {(a, b), (b, z), (z, a)}
    bnd = [(x, y) for (x, y) in de if (y, x) not in de]
    nxt = {}
    for x, y in bnd:
        if x in nxt: return None
        nxt[x] = y
    tc = collections.Counter(p for t in D for p in t)
    starts = sorted(e for e in bnd if canon((e[0], e[1], T.de[e])) in FLAT and
                    ((e[1], e[0]) not in T.de or canon((e[1], e[0], T.de[(e[1], e[0])])) in FLAT))
    if not starts: return None
    x0, y0 = starts[0]; d = UNIT.index(sub(y0, x0))
    s = (0, 0); turn = 0; x, y = x0, y0; n = 0
    while True:
        s = add(s, UNIT[d]); n += 1
        t = 3 - tc[y]; turn += t; d = (d + t) % 6
        x, y = y, nxt[y]
        if (x, y) == (x0, y0) or n > len(bnd): break
    if n != len(bnd): return None
    return (turn - 6, s)
def places(T):
    tris = T.tris()
    t0 = min(t for t in tris if t in FLAT and any(nrm(p) == R for p in t))
    pos = {p: p for p in t0}; seen = {t0}; stack = [t0]; bad = 0
    while stack:
        a, b, c = stack.pop()
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            if (y, x) not in T.de: continue
            w = T.de[(y, x)]; q = sub(add(pos[x], pos[y]), pos[z])
            if w in pos: bad += pos[w] != q
            else: pos[w] = q
            nt = canon((y, x, w))
            if nt not in seen: seen.add(nt); stack.append(nt)
    moved = sorted(p for p in pos if pos[p] != p)
    return bad, moved
def glide(T, a, b, e):
    u, v = add(a, e), b
    if not T.can_flip(u, v): return False
    if {T.de[(u, v)], T.de[(v, u)]} != {a, add(b, e)}: return False
    if not (T.deg[a] == 5 and T.deg[b] == 7 and T.deg[u] == 6 and T.deg[add(b, e)] == 6): return False
    T.flip(u, v); return True
def clearing_flips(T):
    """Single flips after which no inner point is left with a count other than six."""
    pts = points(T); res = []
    for u in sorted(pts):
        for v in sorted(T.out[u]):
            if u < v and T.can_flip(u, v):
                w, x = T.flip(u, v)
                if not points(T): res.append((u, v))
                T.flip(w, x)
    return res
def fmt_pts(P): return ' '.join('%s:%d' % (p, n) for p, n in sorted(P.items())) or 'none'
def fmt_c(c): return 'not one loop' if c is None else 'turn %d, shift %s' % (c[0] * 60, c[1])

# ---------- C0: the flat patch ----------
line('C0 the flat patch, radius %d: %d triangles' % (R, len(FLAT)))
T = Tri()
c0 = [circuit(T, c, r) for c in ((0, 0), (3, -1), (-2, 5)) for r in (1, 3, 6)]
bad, moved = places(T)
line('  points: %s; triangles failing the triangle rule (carried signs): %d; disks: %s; layout: %d clashes, %d points '
     'off their place' % (fmt_pts(points(T)), len(broken(T)), sorted(set(c0)), bad, len(moved)))
check('C0', not points(T) and not broken(T) and set(c0) == {(0, (0, 0))} and bad == 0 and not moved)
w, x = T.flip((0, 0), (1, 0)); T.flip(w, x)
check('C0', T.tris() == FLAT, 'flip and back')

# ---------- P1: one flip, three directions of edge, three kinds of point at its first end ----------
line(); line('P1 one flip of the edge u - u+e (e at 0, 60, 120 degrees; u of kind 0, 1, 2)')
for o in range(3):
    for u in ((0, 0), (1, 0), (2, 0)):
        T = Tri(); v = add(u, UNIT[o]); w, x = T.flip(u, v)
        P = points(T); br = broken(T); c = circuit(T, u, 3); star = sgn(w) == -1 and sgn(x) == -1
        line('  e=%3d u=%s kind %d: points %s; disk: %s; failing triangles %d %s; both 7-points star centres: %s'
             % (60 * o, u, (u[0] - u[1]) % 3, fmt_pts(P), fmt_c(c), len(br), br, star))
        check('P1', P == {u: 5, v: 5, w: 7, x: 7} and c == (0, (0, 0)) and len(br) == (0 if star else 1),
              '%d %s' % (o, u))
        check('C0', circuit(T, (0, 0), R) == (0, (0, 0)), 'whole patch')

# ---------- P2: which ways a pair moves ----------
line(); line('P2 moving one pair (5 at a, 7 at b) of a fresh flip at the origin, one flip a step')
TYPES = []
for o in range(3):
    u = (0, 0); v = UNIT[o]
    T0 = Tri(); w, x = T0.flip(u, v)
    found = []
    for a in (u, v):
        for b in (w, x):
            for k in range(6):
                e = UNIT[k]; T = T0.copy()
                if not glide(T, a, b, e): continue
                a2, b2, steps = add(a, e), add(b, e), 1
                for _ in range(3):
                    if glide(T, a2, b2, e): a2, b2, steps = add(a2, e), add(b2, e), steps + 1
                dirs = [60 * j for j in range(6) if glide(T.copy(), a2, b2, UNIT[j])]
                s = circuit(T, a2, 2)
                found.append(dict(o=o, a=a, b=b, e=e, s=s, dirs=dirs, steps=steps))
                line('  e=%3d: pair 5 at %s, 7 at %s leaves its partner going %3d degrees; after %d steps it moves '
                     'by one flip going %s degrees; round it: %s'
                     % (60 * o, a, b, 60 * k, steps, dirs, fmt_c(s)))
    TYPES += found
    two = len(found) == 2 and found[0]['e'] == mul(-1, found[1]['e'])
    ok2 = two and all(f['steps'] == 4 and sorted(f['dirs']) == sorted([deg_of(f['e']), deg_of(mul(-1, f['e']))])
                      and f['s'] is not None and f['s'][0] == 0 and f['s'][1] in (f['e'], mul(-1, f['e']))
                      for f in found)
    ok2 = ok2 and found[0]['s'][1] == mul(-1, found[1]['s'][1])
    check('P2', ok2, 'e=%d' % (60 * o))

# ---------- P4: one flip, routes on its own line ----------
line(); line('P4 one flip at the origin (edge at 0 degrees); its two pairs part and meet again')
o0 = [t for t in TYPES if t['o'] == 0]
A0 = o0[0]; B0 = [t for t in o0 if t['a'] != A0['a'] and t['b'] != A0['b']][0]
line('  pair A: 5 at %s, 7 at %s, leaving going %d; its partner B: 5 at %s, 7 at %s, leaving going %d'
     % (A0['a'], A0['b'], deg_of(A0['e']), B0['a'], B0['b'], deg_of(B0['e'])))
def route(name, moves):
    A, B = A0, B0
    T = Tri(); T.flip((0, 0), UNIT[0])
    pos = {'A': [A['a'], A['b']], 'B': [B['a'], B['b']]}
    dirn = {'A': A['e'], 'B': B['e']}
    rows = []
    for who, sign, n in moves:
        e = mul(sign, dirn[who]); k = 0
        while k < n and glide(T, pos[who][0], pos[who][1], e):
            pos[who] = [add(pos[who][0], e), add(pos[who][1], e)]; k += 1
        rows.append('%s %s %d' % (who, 'out' if sign > 0 else 'back', k))
        line('    after %s: points %s; failing triangles %d; round the whole patch: %s'
             % (rows[-1], fmt_pts(points(T)), len(broken(T)), fmt_c(circuit(T, (0, 0), R))))
        check('C0', circuit(T, (0, 0), R) == (0, (0, 0)), 'whole patch')
    apart_trace = len(broken(T))
    cl = clearing_flips(T)
    line('  %s: single flips that clear: %s' % (name, cl))
    if cl:
        T.flip(*cl[0])
        bad, moved = places(T); same = T.tris() == FLAT
        diff = len(T.tris() - FLAT)
        line('    after clearing: points %s; same triangles as at first: %s (%d differ); failing triangles %d; layout: '
             '%d clashes, %d points off their place %s' % (fmt_pts(points(T)), same, diff, len(broken(T)), bad,
                                                           len(moved), moved[:12]))
        return dict(cleared=True, same=same, trace=apart_trace, after=len(broken(T)), moved=moved, T=T)
    return dict(cleared=False, same=False, trace=apart_trace, after=None, moved=None, T=T)
r1 = route('back the way it came', [('A', 1, 4), ('A', -1, 4)])
r2 = route('the partner following', [('A', 1, 4), ('B', -1, 20)])
r3 = route('both apart, one back past the start', [('A', 1, 4), ('B', 1, 4), ('A', -1, 20)])
for nm, r in (('back', r1), ('follow', r2), ('past', r3)):
    check('P4', r['cleared'] and r['same'] and r['after'] == 0, nm)
check('P4', r2['trace'] > 0 or r3['trace'] > 0, 'trace while apart')

# ---------- meetings of pairs from two flips ----------
def least(T, P, depth=3, rw=2, rr=4):
    region = [p for p in list(T.deg) if nrm(sub(p, P)) <= rr and nrm(p) < R]
    pts = [p for p in region if T.deg[p] != 6]
    if not pts: return 0, {frozenset(): (0, ())}, P
    ma = round(sum(p[0] for p in pts) / len(pts)); mb = round(sum(p[1] for p in pts) / len(pts))
    center = min(pts, key=lambda p: (nrm(sub(p, (ma, mb))), p))
    W = {p for p in region if nrm(sub(p, center)) <= rw}
    found = {}; path = []
    def visit(d):
        c = frozenset((p, T.deg[p]) for p in region if T.deg[p] != 6)
        if c not in found or found[c][0] > len(path): found[c] = (len(path), tuple(path))
        if d == depth: return
        cands = sorted((u, v) for u in W for v in T.out[u] if u < v and v in W and T.de.get((u, v)) in W
                       and T.de.get((v, u)) in W and T.can_flip(u, v))
        for u, v in cands:
            w, x = T.flip(u, v); path.append((u, v))
            visit(d + 1)
            path.pop(); T.flip(w, x)
    visit(0)
    m = min(len(c) for c in found)
    return m, {c: found[c] for c in found if len(c) == m}, center
def meet(t1, c1, t2, c2, P, order, K=7):
    T = Tri(); T.flip(c1, add(c1, UNIT[t1['o']])); T.flip(c2, add(c2, UNIT[t2['o']]))
    pos = {1: [add(c1, t1['a']), add(c1, t1['b'])], 2: [add(c2, t2['a']), add(c2, t2['b'])]}
    e = {1: t1['e'], 2: t2['e']}; moved = {1: 0, 2: 0}; stop = set()
    def step(i):
        if i in stop or moved[i] >= K: return False
        if glide(T, pos[i][0], pos[i][1], e[i]):
            pos[i] = [add(pos[i][0], e[i]), add(pos[i][1], e[i])]; moved[i] += 1; return True
        stop.add(i); return False
    if order == 'first moves first':
        while step(1): pass
        while step(2): pass
    elif order == 'second moves first':
        while step(2): pass
        while step(1): pass
    else:
        while True:
            a = step(1); b = step(2)
            if not (a or b): break
    return T, moved, pos
def ang(s1, s2):
    k = (UNIT.index(s2) - UNIT.index(s1)) % 6; return 60 * min(k, 6 - k)
def cross(p, q): return p[0] * q[1] - p[1] * q[0]
def rows_apart(t1, c1, t2, c2):
    """How many rows the line of the second pair lies from the line of the first (lines through the pairs' midpoints,
    along the first pair's way of moving)."""
    m1 = add(add(c1, t1['a']), add(c1, t1['b'])); m2 = add(add(c2, t2['a']), add(c2, t2['b']))
    return cross(t1['e'], sub(m2, m1)) / 2
ORDERS = ('first moves first', 'second moves first', 'taking turns')
results = []
def run_case(label, t1, c1, t2, c2, P):
    s1, s2 = t1['s'][1], t2['s'][1]; ssum = add(s1, s2)
    line('  %s: shifts %s and %s (%d degrees apart), sum %s' % (label, s1, s2, ang(s1, s2), ssum))
    rows = {}
    for order in ORDERS:
        T, moved, pos = meet(t1, c1, t2, c2, P, order)
        met = moved[1] >= 1 and moved[2] >= 1 and all(nrm(sub(p, P)) <= 4 for i in (1, 2) for p in pos[i])
        if not met:
            rows[order] = None
            line('    %-18s steps %d and %d: did not meet (not checked)' % (order, moved[1], moved[2])); continue
        Pm = points(T, P, 4); cm = circuit(T, P, 5)
        m, mins, center = least(T, P)
        shifts = set()
        for cfg, (d, pth) in mins.items():
            T2 = T.copy()
            for f in pth: T2.flip(*f)
            shifts.add(circuit(T2, P, 5))
        rows[order] = dict(Pm=Pm, cm=cm, m=m, mins=set(mins), shifts=shifts, moved=moved)
        line('    %-18s steps %d and %d; points met: %s; round the meeting: %s; fewest points within 3 flips: %d '
             '(%d way(s): %s); round them: %s'
             % (order, moved[1], moved[2], fmt_pts(Pm), fmt_c(cm), m, len(mins),
                ' | '.join(fmt_pts(dict(c)) for c in sorted(mins, key=sorted))[:300], sorted(map(fmt_c, shifts))))
        check('P3', cm == (0, ssum) and shifts == {(0, ssum)}, '%s %s' % (label, order))
    done = [r for r in rows.values() if r is not None]
    if len(done) >= 2:
        same_met = len({frozenset(r['Pm'].items()) for r in done}) == 1
        same_left = len({frozenset(r['mins']) for r in done}) == 1
        line('    the same whichever moves first or taking turns: where they stop %s; fewest points left %s'
             % (same_met, same_left))
        check('P7', same_left, label)
    results.append((label, ang(s1, s2), rows))
    return done

line(); line('P5 pairs from two flips meeting on crossing lines (each from 7 steps away toward the origin)')
P = (0, 0); K = 7
for i, t1 in enumerate(TYPES):
    for j, t2 in enumerate(TYPES):
        if j <= i or t1['e'] in (t2['e'], mul(-1, t2['e'])): continue
        c1 = sub(sub(P, t1['a']), mul(K, t1['e'])); c2 = sub(sub(P, t2['a']), mul(K, t2['e']))
        a = ang(t1['s'][1], t2['s'][1])
        done = run_case('crossing %d-%d' % (i, j), t1, c1, t2, c2, P)
        if a == 120: check('P5', all(r['m'] == 2 for r in done), 'crossing %d-%d' % (i, j))
        if a == 60: check('P5', all(r['m'] >= 4 for r in done), 'crossing %d-%d' % (i, j))

line(); line('P6 opposite shifts head on (one from 7 steps behind, one from 7 steps ahead), lines some rows apart')
for o in range(3):
  ts = [t for t in TYPES if t['o'] == o]
  for i, tA in enumerate(ts):
   for tB in ts[i + 1:]:
    if tA['a'] == tB['a'] or tA['b'] == tB['b']: continue       # the two pairs of one way of pairing
    if tB['e'] != mul(-1, tA['e']): line('  pairing %s-%s %s-%s does not part along one line' % (tA['a'], tA['b'], tB['a'], tB['b'])); continue
    e = tA['e']; perp = rot(e, 1)
    for d in (-3, -2, -1, 0, 1, 2, 3):
        c1 = sub(sub(P, tA['a']), mul(K, e))
        c2 = sub(add(add(P, mul(d, perp)), mul(K, e)), tB['a'])
        rw = rows_apart(tA, c1, tB, c2)
        if abs(rw) > 2: continue
        done = run_case('head on e=%d rows apart %g' % (deg_of(e), rw), tA, c1, tB, c2, P)
        if rw == 0: check('P6', all(r['m'] == 0 for r in done), 'head on %d rows 0' % o)
        else: check('P6', all(r['m'] >= 4 for r in done), 'head on %d rows %g' % (o, rw))
line(); line('P6 equal shifts side by side (both from 7 steps behind), lines some rows apart')
for o in range(3):
    for tA in [t for t in TYPES if t['o'] == o]:
        e = tA['e']; perp = rot(e, 1)
        for d in (-2, -1, 1, 2):
            c1 = sub(sub(P, tA['a']), mul(K, e))
            c2 = sub(sub(add(P, mul(d, perp)), tA['a']), mul(K, e))
            rw = rows_apart(tA, c1, tA, c2)
            done = run_case('side by side e=%d rows apart %g' % (deg_of(e), rw), tA, c1, tA, c2, P)
            check('P6', all(r['m'] >= 4 for r in done), 'side %d rows %g' % (o, rw))

line()
line('Summary of fewest points left within 3 flips, by angle between the shifts (all orders that met):')
summ = collections.defaultdict(list)
for label, a, rows in results:
    ms = sorted({r['m'] for r in rows.values() if r is not None})
    summ[a].append((label, '/'.join(map(str, ms)) or 'did not meet'))
for a in sorted(summ): line('  %3d degrees: %s' % (a, ', '.join('%s: %s' % x for x in summ[a])))
line()
for n in ('C0', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'meeting_pairs.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

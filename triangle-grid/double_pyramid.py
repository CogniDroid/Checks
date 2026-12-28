# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 ("Every arrangement on the two triangles",
# "Fused or attracted, kind by kind"); an observation of 28 Dec 2026: two pyramids, each two triangles a quarter-turn
# apart sharing their apex, each triangle keeping its own three signs: 12 signs on 6 points, and whether each point
# is fused or attracted.
# Geometry: base points b1 = (+1, 0, 0), b2 = (0, +1, 0), b3 = (-1, 0, 0), b4 = (0, -1, 0); apexes U = (0, 0, +1) and
# D = (0, 0, -1). Upper pyramid: triangles U1 = (U, b1, b3) and U2 = (U, b2, b4); lower: L1 = (D, b1, b3) and
# L2 = (D, b2, b4). Each triangle keeps the triangle rule (two equal signs, one odd). A point is fusable when every
# triangle through it gives it the same sign, otherwise it stays attracted.
# Moves: R, the quarter-turn about the vertical axis (b1 -> b2 -> b3 -> b4 -> b1, apexes kept), with signs kept or
# flipped; T, the top-bottom mirror (U <-> D, base points kept) with every sign flipped (the dual, as in the field).
# Predictions, stated before the run:
#  D1. 6^4 = 1,296 arrangements;
#  D2. R with signs kept leaves exactly 4 arrangements as they are, and R with every sign flipped another 4; in all of
#      them every one of the four triangles has its odd sign at the apex (section 3, one pyramid at a time: 2 each);
#  D3. T leaves exactly 36 arrangements as they are (the upper pyramid free, the lower its mirrored flip), and in all of
#      them the four base points stay attracted (each carries + from one pyramid and - from the other);
#  D4. some arrangements are fusable at all six points, but none of them is left as it is by T;
#  D5. exactly 2 arrangements are kept by both R (signs kept) and T, and exactly 2 by both R (signs flipped) and T.
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
TRI = {'U1': ('U', 'b1', 'b3'), 'U2': ('U', 'b2', 'b4'), 'L1': ('D', 'b1', 'b3'), 'L2': ('D', 'b2', 'b4')}
POINTS = ['U', 'D', 'b1', 'b2', 'b3', 'b4']
PAT = [p for p in itertools.product((1, -1), repeat=3) if len(set(p)) == 2]   # (apex, base, base)
def arrangements():
    for ps in itertools.product(PAT, repeat=4):
        yield {t: dict(zip(TRI[t], p)) for t, p in zip(('U1', 'U2', 'L1', 'L2'), ps)}
def key(a): return tuple(a[t][c] for t in ('U1', 'U2', 'L1', 'L2') for c in TRI[t])
RP = {'U': 'U', 'D': 'D', 'b1': 'b2', 'b2': 'b3', 'b3': 'b4', 'b4': 'b1'}
TP = {'U': 'D', 'D': 'U', 'b1': 'b1', 'b2': 'b2', 'b3': 'b3', 'b4': 'b4'}
def tri_of(points):
    s = set(points)
    return next(t for t, c in TRI.items() if set(c) == s)
def move(a, P, flip):
    out = {t: {} for t in TRI}
    for t, signs in a.items():
        t2 = tri_of(P[c] for c in TRI[t])
        for c, s in signs.items(): out[t2][P[c]] = -s if flip else s
    return out
def fusable(a):
    res = {}
    for p in POINTS:
        vals = {a[t][p] for t in TRI if p in TRI[t]}
        res[p] = len(vals) == 1
    return res
def odd_at_apex(a): return all(a[t][TRI[t][1]] == a[t][TRI[t][2]] != a[t][TRI[t][0]] for t in TRI)
out = []; ok = {k: True for k in range(1, 6)}; bad = {k: [] for k in range(1, 6)}
def fail(k, m): ok[k] = False; bad[k].append(m)
def line(s): out.append(s); print(s, flush=True)
A = list(arrangements())
line('D1: %d arrangements' % len(A))
if len(A) != 1296: fail(1, str(len(A)))
Rk = [a for a in A if key(move(a, RP, False)) == key(a)]
Rf = [a for a in A if key(move(a, RP, True)) == key(a)]
line('D2: kept by R with signs kept: %d, with signs flipped: %d; all with odd sign at every apex: %s'
     % (len(Rk), len(Rf), all(odd_at_apex(a) for a in Rk + Rf)))
if len(Rk) != 4 or len(Rf) != 4 or not all(odd_at_apex(a) for a in Rk + Rf): fail(2, '%d %d' % (len(Rk), len(Rf)))
Tk = [a for a in A if key(move(a, TP, True)) == key(a)]
base_att = all(not fusable(a)[b] for a in Tk for b in ('b1', 'b2', 'b3', 'b4'))
line('D3: kept by T (mirror top-bottom, every sign flipped): %d; base points all attracted in each: %s' % (len(Tk), base_att))
if len(Tk) != 36 or not base_att: fail(3, str(len(Tk)))
Fall = [a for a in A if all(fusable(a).values())]
Fnone = [a for a in A if not any(fusable(a).values())]
FT = [a for a in Fall if key(move(a, TP, True)) == key(a)]
line('D4: fusable at all six points: %d; attracted at all six: %d; fusable everywhere and kept by T: %d' % (len(Fall), len(Fnone), len(FT)))
if not Fall or FT: fail(4, '%d %d' % (len(Fall), len(FT)))
both_k = [a for a in Rk if key(move(a, TP, True)) == key(a)]
both_f = [a for a in Rf if key(move(a, TP, True)) == key(a)]
line('D5: kept by R (signs kept) and T: %d; by R (signs flipped) and T: %d' % (len(both_k), len(both_f)))
if len(both_k) != 2 or len(both_f) != 2: fail(5, '%d %d' % (len(both_k), len(both_f)))
line('')
line('fusable points, counted over all 1,296 arrangements: %s' % {n: sum(1 for a in A if sum(fusable(a).values()) == n) for n in range(7)})
for nm, L in (('R kept', Rk), ('R flipped', Rf), ('R kept and T', both_k), ('R flipped and T', both_f)):
    for a in L:
        f = fusable(a)
        line('  %-15s %s  fusable: %s' % (nm, {t: tuple(a[t][c] for c in TRI[t]) for t in TRI}, [p for p in POINTS if f[p]]))
line('')
for k in range(1, 6): line('D%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:5])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'double_pyramid.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

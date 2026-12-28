# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 (cubes and pyramids); follows double_pyramid.py.
# The cube around the double pyramid: the six points U, D, b1..b4 are its face centres; each of its 8 corners sits
# above one triangle (a, x, y) with a in {U, D}, x in {b1, b3}, y in {b2, b4}. A corner "traps" (meaning (1), agreed
# 28 Dec 2026; a combinatorial reading, the same in flat, spherical or hyperbolic space) when all three of its points
# stay attracted (none can be fused).
# Predictions, stated before the run:
#  K1. (by hand) the trapping corners always form a box: their number is 0, 1, 2, 4 or 8, never 3, 5, 6 or 7, and they
#      are a corner, an edge, a face or the whole cube;
#  K2. all 8 trap exactly in the 26 arrangements attracted at all six points, which include the 2 kept by both the
#      quarter-turn with flip and the top-bottom dual;
#  K3. none traps in the 2 kept by both the plain quarter-turn and the dual (their apexes are fused);
#  K4. (a guess) in the 36 self-dual arrangements the number of trapping corners is always even.
import os, itertools, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('dp', os.path.join(HERE, 'double_pyramid.py'))
src = open(os.path.join(HERE, 'double_pyramid.py')).read()
ns = {'__file__': os.path.join(HERE, 'double_pyramid.py')}
exec(src[:src.index("out = []; ok")], ns)
A = list(ns['arrangements']()); fusable = ns['fusable']; move = ns['move']; key = ns['key']; RP, TP = ns['RP'], ns['TP']
CORNERS = [(a, x, y) for a in ('U', 'D') for x in ('b1', 'b3') for y in ('b2', 'b4')]
def trapping(a):
    f = fusable(a); return [c for c in CORNERS if not any(f[p] for p in c)]
def is_box(cs):
    if not cs: return True
    sa = {c[0] for c in cs}; sx = {c[1] for c in cs}; sy = {c[2] for c in cs}
    return set(cs) == set(itertools.product(sa, sx, sy))
out = []; ok = {k: True for k in range(1, 5)}; bad = {k: [] for k in range(1, 5)}
def fail(k, m): ok[k] = False; bad[k].append(m)
def line(s): out.append(s); print(s, flush=True)
dist = {}
for a in A:
    t = trapping(a); dist[len(t)] = dist.get(len(t), 0) + 1
    if not is_box(t) or len(t) not in (0, 1, 2, 4, 8): fail(1, str(t))
    if (len(t) == 8) != (not any(fusable(a).values())): fail(2, 'mismatch')
line('trapping corners over all 1,296 arrangements: %s' % dict(sorted(dist.items())))
if dist.get(8, 0) != 26: fail(2, str(dist.get(8)))
Rk = [a for a in A if key(move(a, RP, False)) == key(a)]; Rf = [a for a in A if key(move(a, RP, True)) == key(a)]
Tk = [a for a in A if key(move(a, TP, True)) == key(a)]
bk = [a for a in Rk if a in Tk]; bf = [a for a in Rf if a in Tk]
line('kept by quarter-turn with flip and dual: %s trapping corners' % [len(trapping(a)) for a in bf])
line('kept by plain quarter-turn and dual: %s trapping corners' % [len(trapping(a)) for a in bk])
if any(len(trapping(a)) != 8 for a in bf): fail(2, 'bf')
if any(len(trapping(a)) != 0 for a in bk): fail(3, 'bk')
dT = {}
for a in Tk:
    n = len(trapping(a)); dT[n] = dT.get(n, 0) + 1
    if n % 2: fail(4, str(n))
line('self-dual arrangements (36): trapping corners %s' % dict(sorted(dT.items())))
line('')
for k in range(1, 5): line('K%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:5])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'cube_corners.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

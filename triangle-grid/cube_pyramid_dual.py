# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3 ("Two triangles a quarter-turn apart", Figure 8;
# "The cube and its two spheres", Figure 15). Redoes, for the document's cube, what double_pyramid.py and cube_corners.py
# did for two pyramids placed base to base, which is not the cube of the document (29 Dec 2026).
# Those two scripts were removed on 29 Dec 2026, since no document uses two pyramids base to base; the predictions
# below still name them. They are in the repository history: commits 7b745b6 (double_pyramid.py) and 9cc7a85
# (cube_corners.py).
# The figure, as in the document: a pyramid P made of two triangles a quarter-turn apart sharing their apex, each triangle
# keeping its own three signs; its dual P', turned upside down and shifted half a height, so that the two pass through
# each other. P's base is the bottom face of a cube and P's apex the centre of the top face; P''s base is the top face and
# P''s apex the centre of the bottom face. 12 signs on 10 points: the 8 cube corners and the 2 apexes.
# Points: bottom corners a1 = (1, 0, 0), a2 = (0, 1, 0), a3 = (-1, 0, 0), a4 = (0, -1, 0); top corners t1..t4 straight
# above them (z = 1); T = (0, 0, 1), P's apex; O = (0, 0, 0), P''s apex. Triangles P1 = (T; a1, a3), P2 = (T; a2, a4),
# Q1 = (O; t1, t3), Q2 = (O; t2, t4), each keeping the triangle rule (two equal signs, one odd). Cube edges: the four sides
# of each face square (a1a2, a2a3, a3a4, a4a1 and the same on top) and the four verticals a_k t_k.
# Moves: R, the quarter-turn about the vertical axis (a_k -> a_k+1, t_k -> t_k+1, T and O kept), signs kept or flipped.
# The document words the dual two ways, each with every sign flipped: M, upside down and shifted half a height
# (a_k <-> t_k, T <-> O; Figure 8), and C, the flip through the cube's centre (a_k <-> t_k+2, T <-> O; Figure 15,
# "opposite corners reversed").
# Readings that are Claude's, not the document's: (i) a point is fusable when every sign it carries is the same; only the
# apexes carry two signs, so only they can be fused or attracted; (ii) carrying over meaning (1) of cube_corners.py,
# agreed 28 Dec for the old figure: a corner's neighbours here are the three corners joined to it by cube edges, and a
# corner "traps" when its sign is reversed along all three edges.
# Predictions, stated before the run:
#  C1. (by hand) 1,296 arrangements; every corner lies on exactly one triangle and each apex on two; no point is shared by
#      the pyramid and its dual;
#  C2. R keeps 4 arrangements with signs kept and 4 with every sign flipped, all with the odd sign at every apex (as D2
#      of double_pyramid.py: the turn acts on each pyramid apart);
#  C3. M keeps exactly 36 arrangements and C exactly 36; both keep exactly 4, those where all four triangles have the odd
#      sign at the apex; under M every vertical edge joins opposite signs; under C the vertical edge at a_k does exactly
#      when the triangle through a_k has its odd sign at the apex;
#  C4. fusable at both apexes: 324 (18 x 18); attracted at both: 324; among the 36 kept by M, and among the 36 kept by C,
#      18 are fusable at both apexes and 18 attracted at both, none mixed (D4 of double_pyramid.py: no arrangement
#      fusable everywhere was self-dual there);
#  C5. kept by R with signs kept and by M: 2; by R with every sign flipped and by M: 2; the same 2 and 2 with C; these 4
#      are the 4 kept by both M and C;
#  C6. (by hand) all 256 patterns of corner signs occur; all 8 corners trap in exactly 2 arrangements (the cube's
#      chessboard), the 2 kept by R with every sign flipped and by both duals; none traps in the 2 kept by plain R and the
#      duals; 6 or 7 trapping corners never occur; the trapping corners need not form a box (two opposite corners alone
#      can trap), unlike K1 of cube_corners.py;
#  C7. (by hand) among the 36 kept by M the numbers of trapping corners are 0: 18, 2: 16, 8: 2; among the 36 kept by C,
#      0: 34, 8: 2;
#  C8. Figure 15's corner signs (front face +, back face -: a1, a2, t1, t2 + and a3, a4, t3, t4 -) occur in exactly 4
#      arrangements kept by C and in none kept by M; no corner traps there, and each has exactly one reversed edge.
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
TRI = {'P1': ('T', 'a1', 'a3'), 'P2': ('T', 'a2', 'a4'), 'Q1': ('O', 't1', 't3'), 'Q2': ('O', 't2', 't4')}
ORDER = ('P1', 'P2', 'Q1', 'Q2')
CORNERS = ['a1', 'a2', 'a3', 'a4', 't1', 't2', 't3', 't4']
POINTS = CORNERS + ['T', 'O']
PAT = [p for p in itertools.product((1, -1), repeat=3) if len(set(p)) == 2]   # (apex, end, end)
def nxt(k, d): return (k - 1 + d) % 4 + 1
RP = {**{'a%d' % k: 'a%d' % nxt(k, 1) for k in range(1, 5)}, **{'t%d' % k: 't%d' % nxt(k, 1) for k in range(1, 5)}, 'T': 'T', 'O': 'O'}
MP = {**{'a%d' % k: 't%d' % k for k in range(1, 5)}, **{'t%d' % k: 'a%d' % k for k in range(1, 5)}, 'T': 'O', 'O': 'T'}
CP = {**{'a%d' % k: 't%d' % nxt(k, 2) for k in range(1, 5)}, **{'t%d' % k: 'a%d' % nxt(k, 2) for k in range(1, 5)}, 'T': 'O', 'O': 'T'}
EDGES = [('a%d' % k, 'a%d' % nxt(k, 1)) for k in range(1, 5)] + [('t%d' % k, 't%d' % nxt(k, 1)) for k in range(1, 5)] \
      + [('a%d' % k, 't%d' % k) for k in range(1, 5)]
NB = {v: [u for e in EDGES for u in e if v in e and u != v] for v in CORNERS}
POS = {'a1': (0, 0, 0), 'a2': (1, 0, 0), 'a3': (1, 1, 0), 'a4': (0, 1, 0), 't1': (0, 0, 1), 't2': (1, 0, 1), 't3': (1, 1, 1), 't4': (0, 1, 1)}
def arrangements():
    for ps in itertools.product(PAT, repeat=4):
        yield {t: dict(zip(TRI[t], p)) for t, p in zip(ORDER, ps)}
def key(a): return tuple(a[t][c] for t in ORDER for c in TRI[t])
def tri_of(points):
    s = set(points); return next(t for t, c in TRI.items() if set(c) == s)
def move(a, P, flip):
    out = {t: {} for t in TRI}
    for t, signs in a.items():
        t2 = tri_of(P[c] for c in TRI[t])
        for c, s in signs.items(): out[t2][P[c]] = -s if flip else s
    return out
def kept(a, P, flip): return key(move(a, P, flip)) == key(a)
def apex_state(a, ap):
    vals = {a[t][ap] for t in TRI if ap in TRI[t]}; return 'fused' if len(vals) == 1 else 'attracted'
def cs(a, v): return next(a[t][v] for t in TRI if v in TRI[t])
def odd_at_apex(a, t): c = TRI[t]; return a[t][c[1]] == a[t][c[2]] != a[t][c[0]]
def trapping(a): return [v for v in CORNERS if all(cs(a, v) != cs(a, u) for u in NB[v])]
def reversed_edges(a, v): return sum(1 for u in NB[v] if cs(a, u) != cs(a, v))
def is_box(vs):
    if not vs: return True
    sets = [{POS[v][i] for v in vs} for i in range(3)]
    return {POS[v] for v in vs} == set(itertools.product(*sets))
out = []; ok = {k: True for k in range(1, 9)}; bad = {k: [] for k in range(1, 9)}
def fail(k, m): ok[k] = False; bad[k].append(m)
def line(s): out.append(s); print(s, flush=True)
# the moves carry the figure onto itself
for nm, P in (('R', RP), ('M', MP), ('C', CP)):
    E = {frozenset(e) for e in EDGES}
    assert {frozenset((P[u], P[v])) for u, v in EDGES} == E, nm
    assert all(any(set(P[c] for c in TRI[t]) == set(TRI[s]) for s in TRI) for t in TRI), nm
A = list(arrangements())
inc = {p: sum(1 for t in TRI if p in TRI[t]) for p in POINTS}
shared = [p for p in POINTS if any(p in TRI[t] for t in ('P1', 'P2')) and any(p in TRI[t] for t in ('Q1', 'Q2'))]
line('C1: %d arrangements; triangles through each point %s; points shared by the pyramid and its dual: %s' % (len(A), inc, shared))
if len(A) != 1296 or any(inc[v] != 1 for v in CORNERS) or inc['T'] != 2 or inc['O'] != 2 or shared: fail(1, 'incidence')
Rk = [a for a in A if kept(a, RP, False)]; Rf = [a for a in A if kept(a, RP, True)]
allodd = lambda a: all(odd_at_apex(a, t) for t in TRI)
line('C2: kept by R with signs kept: %d; with every sign flipped: %d; odd sign at every apex in all: %s' % (len(Rk), len(Rf), all(allodd(a) for a in Rk + Rf)))
if len(Rk) != 4 or len(Rf) != 4 or not all(allodd(a) for a in Rk + Rf): fail(2, '%d %d' % (len(Rk), len(Rf)))
Mk = [a for a in A if kept(a, MP, True)]; Ck = [a for a in A if kept(a, CP, True)]
MC = [a for a in Mk if kept(a, CP, True)]
m_vert = all(cs(a, 'a%d' % k) != cs(a, 't%d' % k) for a in Mk for k in range(1, 5))
c_vert = all((cs(a, 'a%d' % k) != cs(a, 't%d' % k)) == odd_at_apex(a, 'P1' if k % 2 else 'P2') for a in Ck for k in range(1, 5))
line('C3: kept by M: %d; by C: %d; by both: %d (all four triangles odd at the apex in each: %s); M: every vertical edge reversed: %s; '
     'C: vertical edge at a_k reversed exactly when its triangle is odd at the apex: %s' % (len(Mk), len(Ck), len(MC), all(allodd(a) for a in MC), m_vert, c_vert))
if len(Mk) != 36 or len(Ck) != 36 or len(MC) != 4 or not all(allodd(a) for a in MC) or not m_vert or not c_vert: fail(3, '%d %d %d' % (len(Mk), len(Ck), len(MC)))
def apexes(a): return (apex_state(a, 'T'), apex_state(a, 'O'))
cnt = {}
for a in A: cnt[apexes(a)] = cnt.get(apexes(a), 0) + 1
def tally(L):
    d = {}
    for a in L: d[apexes(a)] = d.get(apexes(a), 0) + 1
    return d
line('C4: apexes (T, O) over all 1,296: %s; among those kept by M: %s; by C: %s' % (cnt, tally(Mk), tally(Ck)))
want = {('fused', 'fused'): 18, ('attracted', 'attracted'): 18}
if cnt.get(('fused', 'fused')) != 324 or cnt.get(('attracted', 'attracted')) != 324 or tally(Mk) != want or tally(Ck) != want: fail(4, 'counts')
kM = [a for a in Rk if a in Mk]; fM = [a for a in Rf if a in Mk]; kC = [a for a in Rk if a in Ck]; fC = [a for a in Rf if a in Ck]
same = sorted(map(key, kM + fM)) == sorted(map(key, MC)) and sorted(map(key, kC + fC)) == sorted(map(key, MC))
line('C5: kept by R (signs kept) and M: %d; R (flipped) and M: %d; R (kept) and C: %d; R (flipped) and C: %d; these are the 4 kept by M and C: %s'
     % (len(kM), len(fM), len(kC), len(fC), same))
if (len(kM), len(fM), len(kC), len(fC)) != (2, 2, 2, 2) or not same: fail(5, 'counts')
corner_pats = {tuple(cs(a, v) for v in CORNERS) for a in A}
dist = {}; nonbox = []
for a in A:
    t = trapping(a); dist[len(t)] = dist.get(len(t), 0) + 1
    if not is_box(t) and tuple(sorted(t)) not in nonbox: nonbox.append(tuple(sorted(t)))
all8 = [a for a in A if len(trapping(a)) == 8]
line('C6: corner sign patterns that occur: %d; trapping corners over all 1,296: %s' % (len(corner_pats), dict(sorted(dist.items()))))
line('    all 8 trap in %d arrangements; these are the ones kept by R flipped and both duals: %s; kept by plain R and the duals: trapping %s'
     % (len(all8), sorted(map(key, all8)) == sorted(map(key, fM)) and sorted(map(key, all8)) == sorted(map(key, fC)), [len(trapping(a)) for a in kM]))
line('    trapping sets that are not a box (%d kinds), e.g. %s' % (len(nonbox), nonbox[:6]))
if len(corner_pats) != 256 or len(all8) != 2 or sorted(map(key, all8)) != sorted(map(key, fM)) or sorted(map(key, all8)) != sorted(map(key, fC)) \
   or any(trapping(a) for a in kM) or dist.get(6) or dist.get(7) or ('a1', 't3') not in nonbox: fail(6, 'see above')
def tdist(L):
    d = {}
    for a in L: n = len(trapping(a)); d[n] = d.get(n, 0) + 1
    return dict(sorted(d.items()))
line('C7: trapping corners among those kept by M: %s; by C: %s' % (tdist(Mk), tdist(Ck)))
if tdist(Mk) != {0: 18, 2: 16, 8: 2} or tdist(Ck) != {0: 34, 8: 2}: fail(7, 'counts')
F15 = {'a1': 1, 'a2': 1, 't1': 1, 't2': 1, 'a3': -1, 'a4': -1, 't3': -1, 't4': -1}
F = [a for a in A if all(cs(a, v) == F15[v] for v in CORNERS)]
FC = [a for a in F if a in Ck]; FM = [a for a in F if a in Mk]
line('C8: arrangements with Figure 15 corner signs: %d; kept by C: %d; by M: %d; trapping corners %s; reversed edges per corner %s'
     % (len(F), len(FC), len(FM), sorted({len(trapping(a)) for a in F}), sorted({reversed_edges(a, v) for a in F for v in CORNERS})))
if len(FC) != 4 or FM or any(trapping(a) for a in F) or {reversed_edges(a, v) for a in F for v in CORNERS} != {1}: fail(8, 'see above')
line('')
for nm, L in (('R kept and M', kM), ('R flipped and M', fM), ('R kept and C', kC), ('R flipped and C', fC), ('Figure 15, kept by C', FC)):
    for a in L:
        line('  %-20s %s  apexes %s  trapping %s' % (nm, {t: tuple(a[t][c] for c in TRI[t]) for t in ORDER}, apexes(a), trapping(a)))
line('')
for k in range(1, 9): line('C%d: %s' % (k, 'held' if ok[k] else 'FAILED: ' + '; '.join(bad[k][:5])))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'cube_pyramid_dual.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: Before and Together: Execution Order in Stellar Resolution, section 5 (Girard's reading against
# Eng's, staged by colours);
# Girard, Transcendental syntax I, sections 2.2-2.4 (diagrams are trees, normal form = uncoloured residuals).
# Girard's execution: diagrams are trees (every link joins a new occurrence; no link inside the diagram),
# correct when the links unify, kept when no free ray of the active colours is left (complete); no
# saturation. Staged by colours: first links of colours C, keep results with no free C-ray; then links of
# colours D on those results. Compared with the run all at once (colours C and D), as sets and as multisets,
# diagrams up to six stars once expanded. Eng's reading on the same cases comes from colours_ab.py.
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'colours_ab.py')}
exec(open(ns['__file__']).read(), ns)
unify, subst, ren, canon, m0, isvar = ns['unify'], ns['subst'], ns['ren'], ns['canon'], ns['matchable'], ns['isvar']

def trees(PHI, weights, maxw, colours):
    """Correct complete tree diagrams: links only between rays of the given colours, each to a new occurrence;
    kept when no free signed ray of those colours is left. Returns the list of result stars (ray lists)."""
    def act(r): return r[0] is not None and r[1][0] in colours
    def mt(r1, r2): return act(r1) and act(r2) and m0(r1, r2)
    def key(verts, edges):
        best = None
        for perm in itertools.permutations(range(len(verts))):
            mp = {p: k for k, p in enumerate(perm)}
            c = (tuple(verts[p] for p in perm),
                 tuple(sorted(tuple(sorted(((mp[a], ja), (mp[b], jb)))) for (a, ja), (b, jb) in edges)))
            if best is None or c < best: best = c
        return best
    def free(verts, edges):
        used = {x for e in edges for x in e}
        return [(v, j) for v, i in enumerate(verts) for j in range(len(PHI[i])) if (v, j) not in used]
    def actual(verts, edges):
        s = {}
        for (a, ja), (b, jb) in edges:
            s = unify(ren(PHI[verts[a]][ja][1], a), ren(PHI[verts[b]][jb][1], b), s)
            if s is None: return None
        return [(PHI[verts[v]][j][0], subst(ren(PHI[verts[v]][j][1], v), s)) for (v, j) in free(verts, edges)]
    seen = set(); out = []
    stack = [((i,), ()) for i in range(len(PHI)) if weights[i] <= maxw]
    while stack:
        verts, edges = stack.pop()
        k = key(verts, edges)
        if k in seen: continue
        seen.add(k)
        if actual(verts, edges) is None: continue          # a tree that fails cannot be completed correctly
        fr = free(verts, edges); w = sum(weights[i] for i in verts)
        if not any(act(PHI[verts[v]][j]) for v, j in fr):
            out.append(actual(verts, edges)); continue      # complete: no free active ray left
        for (v, j) in fr:
            r = PHI[verts[v]][j]
            if not act(r): continue
            for i2, st in enumerate(PHI):
                if w + weights[i2] > maxw: continue
                for j2, r2 in enumerate(st):
                    if mt(r, r2):
                        stack.append((verts + (i2,), edges + (((v, j), (len(verts), j2)),)))
    return out

def ms(L):
    m = {}
    for st in L:
        c = canon(st); m[c] = m.get(c, 0) + 1
    return m

def girard_runs(PHI, C, D, N=6):
    """All at once (colours C and D) against C first, then D; multisets of result stars."""
    J = trees(PHI, [1] * len(PHI), N, set(C) | set(D))
    S1 = trees_sized(PHI, [1] * len(PHI), N, set(C))
    S2 = trees([st for st, _ in S1], [w for _, w in S1], N, set(D))
    return ms(J), ms(S2)

def trees_sized(PHI, weights, maxw, colours):
    """As trees, with the size of each result."""
    res = []
    def act(r): return r[0] is not None and r[1][0] in colours
    # reuse trees() by tagging: run per size bound
    prev = []
    for b in range(1, maxw + 1):
        cur = trees(PHI, weights, b, colours)
        # results of size exactly b: multiset difference cur - prev
        mc = {}
        for st in cur: mc[canon(st)] = mc.get(canon(st), []) + [st]
        mp = {}
        for st in prev: mp[canon(st)] = mp.get(canon(st), 0) + 1
        for c, L in mc.items():
            for st in L[mp.get(c, 0):]: res.append((st, b))
        prev = cur
    return res

def admissible(PHI):
    """Girard's conditions (TS I 2.2): each star's rays share exactly the same variables; rays of the
    constellation pairwise not matchable (same sign and head counted as the same colour)."""
    def vs(t, acc):
        if isvar(t): acc.add(t)
        else:
            for a in t[1:]: vs(a, acc)
        return acc
    for st in PHI:
        sets = [vs(r[1], set()) for r in st]
        if any(s != sets[0] for s in sets): return False
    rays = [r for st in PHI for r in st]
    for a in range(len(rays)):
        for b in range(a + 1, len(rays)):
            r1, r2 = rays[a], rays[b]
            if r1[0] == r2[0] and unify(ren(r1[1], 'L'), ren(r2[1], 'R'), {}) is not None: return False
    return True

def sets_of(m): return set(m)

A = [('-', ('q', 'Y')), ('+', ('p', 'Y'))]
M = [('+', ('q', ('f', 'X'))), ('-', ('q', ('a',)))]
M2 = [('+', ('q', ('f', 'X'))), (None, ('r', 'X'))]
B = [('-', ('p', ('a',)))]
if __name__ == '__main__':
    for name, PHI in (('late clash A, M, B', [A, M, B]), ("uniform variant A, M', B", [A, M2, B])):
        print(name, '| Girard-admissible:', admissible(PHI))
        for C, D in (({'q'}, {'p'}), ({'p'}, {'q'})):
            J, S = girard_runs(PHI, C, D)
            e = ns['check_colours'](PHI, C, D, 6)
            print('   ', sorted(C)[0], 'first | Girard: joint', J, 'staged', S, '| Eng: joint', e['joint'], 'staged', e['staged'])

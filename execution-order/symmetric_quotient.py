# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4, "Diagrams one to one,
# and multiplicities" (multiplicities: do the diagrams of the two runs match up to the symmetries of the
# pieces?).
# Staged diagrams are counted up to isomorphism and, for each occurrence of a first-stage result
# star, up to the symmetries of its piece: the automorphisms of the piece (relabellings of its
# occurrences that keep stars and links) permute its free rays, hence the rays of its result star.
# Predictions: symmetric example 15 -> 11, control 3, random cases without competition unchanged.
import os, sys, json, itertools, signal
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'colours_ab.py')}
exec(open(ns['__file__']).read(), ns)
unify, subst, ren, canon, multiset = ns['unify'], ns['subst'], ns['ren'], ns['canon'], ns['multiset']
m0 = ns['matchable']
def head(r): return r[1][0]

def enum_sym(PHI, weights, maxw, groups, colours):
    """enum of conditions_ab.py, links only for colours, isomorphism also up to the ray
    permutations in groups[i] (a list of tuples, each a permutation of star i's ray indices)."""
    def mt(r1, r2): return head(r1) in colours and head(r2) in colours and m0(r1, r2)
    rays = [(i, j) for i, st in enumerate(PHI) for j, _ in enumerate(st)]
    adj = {r: [q for q in rays if mt(PHI[r[0]][r[1]], PHI[q[0]][q[1]])] for r in rays}
    def key(verts, edges):
        best = None
        for perm in itertools.permutations(range(len(verts))):
            mp = {p: k for k, p in enumerate(perm)}
            for gs in itertools.product(*[groups[verts[v]] for v in range(len(verts))]):
                c = (tuple(verts[p] for p in perm),
                     tuple(sorted(tuple(sorted(((mp[a], gs[a][ja]), (mp[b], gs[b][jb]))))
                                  for (a, ja), (b, jb) in edges)))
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
        return [((verts[v], j), (PHI[verts[v]][j][0], subst(ren(PHI[verts[v]][j][1], v), s)))
                for (v, j) in free(verts, edges)]
    seen = set(); out = []
    stack = [((i,), ()) for i in range(len(PHI)) if weights[i] <= maxw]
    while stack:
        verts, edges = stack.pop()
        k = key(verts, edges)
        if k in seen: continue
        seen.add(k); fr = free(verts, edges); ext = False; w = sum(weights[i] for i in verts)
        for (v, j) in fr:
            for (i2, j2) in adj[(verts[v], j)]:
                ext = True
                for (v2, jj) in fr:
                    if verts[v2] == i2 and jj == j2 and (v2, jj) != (v, j):
                        stack.append((verts, edges + (((v, j), (v2, jj)),)))
                if w + weights[i2] <= maxw:
                    stack.append((verts + (i2,), edges + (((v, j), (len(verts), j2)),)))
        if not ext: out.append(dict(verts=verts, edges=edges, size=w, actual=actual(verts, edges)))
    return out

def piece_group(PHI, p):
    """Permutations of the free rays of piece p (in the order of p['actual']) induced by its
    automorphisms."""
    verts, edges = p['verts'], p['edges']
    E = {tuple(sorted(e)) for e in edges}
    fr = [slot_v for slot_v in [(v, j) for v in range(len(verts)) for j in range(len(PHI[verts[v]]))]
          if not any(slot_v in e for e in edges)]
    idx = {x: n for n, x in enumerate(fr)}
    G = set()
    for perm in itertools.permutations(range(len(verts))):
        if any(verts[perm[v]] != verts[v] for v in range(len(verts))): continue
        if {tuple(sorted(((perm[a], ja), (perm[b], jb)))) for (a, ja), (b, jb) in edges} != E: continue
        G.add(tuple(idx[(perm[v], j)] for (v, j) in fr))
    return sorted(G)

def staged_sym(PHI, C, D, N=6, first=None):
    """Staged run (by colours C then D; or by stars with `first`, all colours) counted up to
    isomorphism and piece symmetries. Returns the multiset of results."""
    n = len(PHI); allc = set(C) | set(D)
    if first is None:
        P = ns['enum_c'](PHI, [1] * n, N, set(C)); rest = []
        stage2 = set(D)
    else:
        F = [PHI[i] for i in first]; P = ns['enum_c'](F, [1] * len(F), N, allc)
        rest = [i for i in range(n) if i not in first]; stage2 = allc
    P = P[0] if isinstance(P, tuple) else P
    Pc = [p for p in P if p['actual'] is not None]
    src = PHI if first is None else [PHI[i] for i in first]
    Psi = [[r for _, r in p['actual']] for p in Pc] + [PHI[i] for i in rest]
    W = [p['size'] for p in Pc] + [1] * len(rest)
    G = [piece_group(src, p) for p in Pc] + [[tuple(range(len(PHI[i])))] for i in rest]
    out = enum_sym(Psi, W, N, G, stage2)
    return multiset(out), [len(g) for g in G]

def joint(PHI, N=6):
    out, _ = ns['enum_c'](PHI, [1] * len(PHI), N, {h for st in PHI for (_, (h, *_)) in st})
    return multiset(out)

S  = [('+', ('c', 'X')), ('-', ('c', 'X')), ('+', ('p', 'X'))]
B  = [('-', ('p', 'Y')), ('+', ('b', 'Y')), ('-', ('b', 'Y'))]
B0 = [('-', ('p', 'Y'))]
def tot(m): return sum(m.values())

def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
class Slow(Exception): pass
def _al(s, f): raise Slow()
def random_case(i, case):
    signal.signal(signal.SIGALRM, _al); out = {'case': i}
    J = None
    for name, kw in (('AM_then_B', dict(first=[0, 1], C=set(), D=set())),
                     ('A_then_MB', dict(first=[1, 2], C=set(), D=set())),
                     ('q_then_p', dict(first=None, C={'q'}, D={'p'})),
                     ('p_then_q', dict(first=None, C={'p'}, D={'q'}))):
        signal.alarm(60)
        try:
            if J is None: J = joint(case)
            cs = {'p', 'q'} if kw['first'] is not None else None
            St, g = staged_sym(case, kw['C'] or {'p', 'q'}, kw['D'] or {'p', 'q'}, 6, kw['first'])
            out[name] = {'same': St == J, 'max_group': max(g) if g else 1}
        except Slow:
            out[name] = 'too slow'
        finally:
            signal.alarm(0)
    return out

if __name__ == '__main__':
    for name, PHI in (('symmetric (S, B)', [S, B]), ('control (S, B0)', [S, B0])):
        J = joint(PHI)
        St, g1 = staged_sym(PHI, {'p', 'b', 'c'}, {'p', 'b', 'c'}, 6, first=[0])
        Sc, g2 = staged_sym(PHI, {'c'}, {'p', 'b'}, 6)
        print(name, '| all at once', tot(J), '| staged by stars, up to piece symmetries', tot(St),
              '| by colours', tot(Sc), '| largest piece symmetry group', max(g1 + g2))

# Refers to: Before and Together: Execution Order in Stellar Resolution, section 5 (Girard's reading with
# loops and copies); StellarExecution/GirardReading.lean (cut_complete, PartnerClosed).
# Girard's completeness with Eng's diagrams: loops and copies allowed (a link may join two free rays already in
# the diagram, also two rays of one occurrence), correct when the links unify, kept when no free ray of the
# active colours is left (complete); no saturation. A diagram that fails is not extended (more links only add
# equations). Each search step links one chosen free active ray in every possible way: every complete
# diagram links it somehow, so every complete diagram is reached. Diagrams are counted up to isomorphism.
# Staged by colours (C first, then D on the result stars), or by stars (some stars first with some colours,
# then all colours on the result stars and the other stars), against the run all at once, as sets and as
# multisets; where the plain multisets differ, staged diagrams are also counted up to the symmetries of their
# pieces (piece_group of symmetric_quotient.py). Diagrams up to six stars once expanded.
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'symmetric_quotient.py'), '__name__': 'lib'}
exec(open(ns['__file__']).read(), ns)
unify, subst, ren, m0, multiset, piece_group = (ns['unify'], ns['subst'], ns['ren'], ns['m0'],
                                                ns['multiset'], ns['piece_group'])
def head(r): return r[1][0]

def enum_complete(PHI, weights, maxw, groups, colours):
    """Correct complete diagrams, loops and copies allowed; isomorphism also up to the ray permutations in
    groups[i] (a list of tuples, each a permutation of star i's ray indices)."""
    def act(r): return r[0] is not None and head(r) in colours
    def mt(r1, r2): return act(r1) and act(r2) and m0(r1, r2)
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
        seen.add(k)
        a = actual(verts, edges)
        if a is None: continue
        fr = free(verts, edges); w = sum(weights[i] for i in verts)
        af = [(v, j) for (v, j) in fr if act(PHI[verts[v]][j])]
        if not af:
            out.append(dict(verts=verts, edges=edges, size=w, actual=a)); continue
        v, j = af[0]
        for (i2, j2) in adj[(verts[v], j)]:
            for (v2, jj) in fr:
                if verts[v2] == i2 and jj == j2 and (v2, jj) != (v, j):
                    stack.append((verts, edges + (((v, j), (v2, jj)),)))
            if w + weights[i2] <= maxw:
                stack.append((verts + (i2,), edges + (((v, j), (len(verts), j2)),)))
    return out

def trivial(PHI): return [[tuple(range(len(st)))] for st in PHI]

def cyclic(d): return len(d['edges']) >= len(d['verts'])

def run_joint(PHI, colours, N=6):
    return enum_complete(PHI, [1] * len(PHI), N, trivial(PHI), set(colours))

def run_staged(PHI, C, D, N=6, first=None):
    """By colours (first None): C, then D on the results. By stars: the stars in `first` with colours C,
    then colours D on their results and the other stars. Returns (plain multiset, multiset up to piece
    symmetries or None when not computed, largest piece group, first-stage diagrams)."""
    if first is None: src, rest = PHI, []
    else: src, rest = [PHI[i] for i in first], [PHI[i] for i in range(len(PHI)) if i not in first]
    P = enum_complete(src, [1] * len(src), N, trivial(src), set(C))
    Psi = [[r for _, r in p['actual']] for p in P] + rest
    W = [p['size'] for p in P] + [1] * len(rest)
    plain = multiset(enum_complete(Psi, W, N, trivial(Psi), set(D)))
    G = [piece_group(src, p) for p in P] + [[tuple(range(len(st)))] for st in rest]
    return plain, G, P, (Psi, W)

def up_to_sym(Psi, W, G, D, N=6):
    return multiset(enum_complete(Psi, W, N, G, set(D)))

def tot(m): return sum(m.values())

A  = [('-', ('q', 'Y')), ('+', ('p', 'Y'))]
M  = [('+', ('q', ('f', 'X'))), ('-', ('q', ('a',)))]
M2 = [('+', ('q', ('f', 'X'))), (None, ('r', 'X'))]
B  = [('-', ('p', ('a',)))]
S  = [('+', ('c', 'X')), ('-', ('c', 'X')), ('+', ('p', 'X'))]
SB = [('-', ('p', 'Y')), ('+', ('b', 'Y')), ('-', ('b', 'Y'))]
K1 = [('+', ('p', 'X')), (None, ('q', 'X'))]          # the PartnerClosed case of GirardReading.lean
K2 = [('-', ('p', ('a',)))]

def compare(PHI, C, D, first=None, N=6):
    J = multiset(run_joint(PHI, set(C) | set(D), N))
    plain, G, P, (Psi, W) = run_staged(PHI, C, D, N, first)
    sym = plain if plain == J else up_to_sym(Psi, W, G, D, N)
    return J, plain, sym, max(len(g) for g in G) if G else 1

if __name__ == '__main__':
    for name, PHI in (('late clash A, M, B', [A, M, B]), ("uniform variant A, M', B", [A, M2, B])):
        for C, D in (({'q'}, {'p'}), ({'p'}, {'q'})):
            J, Sp, Ss, g = compare(PHI, C, D)
            print(name, '|', sorted(C)[0], 'first | joint', J, '| staged', Sp)
    for C, D in (({'c'}, {'p', 'b'}), ({'p', 'b'}, {'c'})):
        J, Sp, Ss, g = compare([S, SB], C, D)
        print('symmetric S, B |', ''.join(sorted(C)), 'first | joint', tot(J), '| staged', tot(Sp),
              '| staged up to piece symmetries', tot(Ss), '| same sets', set(J) == set(Sp),
              '| largest piece group', g)
    for name, col in (('every colour', {'p', 'q'}), ('the facing ray +p(X) left uncoloured', {'q'})):
        J, Sp, Ss, g = compare([K1, K2], col, {'p', 'q'}, first=[0])
        print('A = [+p(X), q(X)], B = [-p(a)], A first,', name, '| joint', J, '| staged', Sp)

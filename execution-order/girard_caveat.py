# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "Girard's caveat on order
# by colours", and section 5, "Not covered"; Girard, Transcendental syntax I, section 2.4.
# Girard's caveat: normalising one pair of colours first can end where normalising all at once does not.
# His example is the lone star [[blue x, yellow x, green x]] (colours read from the rendered page: the first
# two rays in the darker grey of blue/yellow, the third in the lighter grey of green/magenta, the first and
# third framed). Here blue/yellow is the pair b (+b blue, -b yellow), green/magenta the pair g (+g green,
# -g magenta): L = [+b(X), -b(X), +g(X)].
# Exact form (Claude's): staging by colours keeps the correct complete diagrams, so the results; it need not
# keep whether the correct diagrams run out, since the ones that do not run out may all be incomplete.
# Girard's other direction, a run all at once that ends gives stages that both end, is checked on a control.
# Girard's reading on trees, and with loops and copies as in girard_loops.py (a diagram counts when correct
# and complete; links only between active rays); Eng's reading as in colours_ab.py (saturation).
# Predictions, written before the run:
#  L1. Girard, trees, L. All at once (b and g active): exactly one correct tree of each size 1 to 7 (a chain
#      of copies, blue linked to yellow) and none complete. g first: one correct tree, the star alone, not
#      complete, so the second stage has nothing. b first: one correct tree of each size 1 to 7, none
#      complete. All three results empty; the correct diagrams run out only with g first.
#  L2. Girard, loops and copies, L. All at once: exactly 2 correct diagrams of each size 1 to 6 (a chain and
#      a closed cycle of copies; at size 1 the star alone and the star with its own blue and yellow rays
#      linked), none complete (every green ray stays free). g first: one correct diagram, not complete.
#      Results empty both ways.
#  L3. Eng's reading, L, up to 6 stars. All at once: 6 results, each once, the k-th made of k rays +g(V0)
#      with one shared variable (a closed cycle of k copies), and the run is cut at the bound. Staged by
#      colours, g first and b first: the same 6 results with the same multiplicities; conditions (a) and (b)
#      both hold. In Eng's reading the lone star gives results of every size in either order.
#  L4. A non-empty normal form, Girard, trees: L with Z = [out(a)], uncoloured. All at once: correct trees by
#      size {1: 2, 2 to 7: 1}, one complete, Z alone, giving out(a). g first: first stage {1: 2}, complete Z
#      alone; second stage {1: 1}, giving out(a). Same results; the correct diagrams run out only in stages.
#  L5. Control for Girard's other direction: P0 = [+g(0)], T = [-g(X), +b(X)], U = [-b(Y), out(Y)], no cycle
#      in the map of possible links, so trees and loops give the same. All at once: correct diagrams
#      {1: 3, 2: 2, 3: 1}, one complete, giving out(0). g first: first stage {1: 3, 2: 1}, complete P0-T, giving
#      [+b(0)] (size 2), and U alone; second stage, by size once expanded, {1: 1, 2: 1, 3: 1}, giving out(0).
#      b first: first stage {1: 3, 2: 1}, complete T-U, giving [-g(X), out(X)] (size 2), and P0 alone; second
#      stage {1: 1, 2: 1, 3: 1}, giving out(0). No correct diagram of either stage is larger than 3, the
#      largest all at once.
# Writes results/girard_caveat.txt. Seconds.
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
ca = {'__file__': os.path.join(HERE, 'colours_ab.py'), '__name__': 'lib'}
exec(open(ca['__file__']).read(), ca)
check_colours, unify, subst, ren, m0, canon, execute = (ca[k] for k in
    ('check_colours', 'unify', 'subst', 'ren', 'matchable', 'canon', 'execute'))
out = []; ok = {k: True for k in range(1, 6)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL L%d: %s' % (k, m))

def diagrams(PHI, weights, maxw, colours, loops):
    """Correct connected diagrams up to weight maxw, links only between active rays (signed, colour in
    colours); trees only unless loops (then a link may also join two free rays already in the diagram, two
    rays of one occurrence included). Every correct diagram is reached, since each of its connected
    sub-diagrams is correct. Returns the correct diagrams counted by weight, and the complete ones (no free
    active ray) as (weight, free rays actualised)."""
    def act(r): return r[0] is not None and r[1][0] in colours
    def mt(r1, r2): return act(r1) and act(r2) and m0(r1, r2)
    rays = [(i, j) for i, st in enumerate(PHI) for j, _ in enumerate(st)]
    adj = {r: [q for q in rays if mt(PHI[r[0]][r[1]], PHI[q[0]][q[1]])] for r in rays}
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
    seen = set(); correct = {}; complete = []
    stack = [((i,), ()) for i in range(len(PHI)) if weights[i] <= maxw]
    while stack:
        verts, edges = stack.pop()
        k = key(verts, edges)
        if k in seen: continue
        seen.add(k)
        a = actual(verts, edges)
        if a is None: continue
        w = sum(weights[i] for i in verts); correct[w] = correct.get(w, 0) + 1
        fr = free(verts, edges)
        if not any(act(PHI[verts[v]][j]) for v, j in fr): complete.append((w, a))
        for (v, j) in fr:
            for (i2, j2) in adj[(verts[v], j)]:
                if loops:
                    for (v2, jj) in fr:
                        if verts[v2] == i2 and jj == j2 and (v2, jj) != (v, j):
                            stack.append((verts, edges + (((v, j), (v2, jj)),)))
                if w + weights[i2] <= maxw:
                    stack.append((verts + (i2,), edges + (((v, j), (len(verts), j2)),)))
    return dict(sorted(correct.items())), complete

def results(comp):
    m = {}
    for _, a in comp: c = canon(a); m[c] = m.get(c, 0) + 1
    return m
def staged(PHI, C, D, maxw, loops):
    c1, comp1 = diagrams(PHI, [1] * len(PHI), maxw, C, loops)
    Psi = [a for _, a in comp1]; W = [w for w, _ in comp1]
    c2, comp2 = diagrams(Psi, W, maxw, D, loops) if Psi else ({}, [])
    return c1, comp1, c2, comp2

def R(s, h, *a): return (s, (h,) + tuple(a))
X, Y = 'X', 'Y'; zero = ('0',); a_ = ('a',)
L = [R('+', 'b', X), R('-', 'b', X), R('+', 'g', X)]
Z = [R(None, 'out', a_)]
P0 = [R('+', 'g', zero)]; T = [R('-', 'g', X), R('+', 'b', X)]; U = [R('-', 'b', Y), R(None, 'out', Y)]
OUTa = canon([R(None, 'out', a_)]); OUT0 = canon([R(None, 'out', zero)])

# L1
cj, pj = diagrams([L], [1], 7, {'b', 'g'}, False)
c1, p1, c2, p2 = staged([L], {'g'}, {'b'}, 7, False)
d1, q1, d2, q2 = staged([L], {'b'}, {'g'}, 7, False)
line('L1: Girard, trees, L. all at once: correct %s, complete %d' % (cj, len(pj)))
line('    g first: first stage %s, complete %d; second stage %s, complete %d' % (c1, len(p1), c2, len(p2)))
line('    b first: first stage %s, complete %d; second stage %s, complete %d' % (d1, len(q1), d2, len(q2)))
if cj != {n: 1 for n in range(1, 8)} or pj: fail(1, 'all at once')
if c1 != {1: 1} or p1 or c2 or p2: fail(1, 'g first')
if d1 != {n: 1 for n in range(1, 8)} or q1 or q2: fail(1, 'b first')
# L2
cj, pj = diagrams([L], [1], 6, {'b', 'g'}, True)
c1, p1, c2, p2 = staged([L], {'g'}, {'b'}, 6, True)
line('L2: Girard, loops and copies, L. all at once: correct %s, complete %d' % (cj, len(pj)))
line('    g first: first stage %s, complete %d; second stage %s, complete %d' % (c1, len(p1), c2, len(p2)))
if cj != {n: 2 for n in range(1, 7)} or pj: fail(2, 'all at once')
if c1 != {1: 1} or p1 or c2 or p2: fail(2, 'g first')
# L3
res, cut = execute([L], 6)
line('L3: Eng, L, all at once (engine): %d results, multiplicities %s, cut %s' % (len(res), sorted(res.values()), cut))
gstr = canon([R('+', 'g', X)])[0]
for C, D in (({'g'}, {'b'}), ({'b'}, {'g'})):
    r = check_colours([L], C, D, N=6)
    J = r['joint']; shape = sorted((len(k), set(k) == {gstr}) for k in J)
    line('    %s first: (a) %s, (b) %s; joint %d results %s, multiplicities %s; staged equal %s'
         % (sorted(C)[0], r['a'], r['b'], len(J), shape, sorted(J.values()), r['staged'] == J))
    if not (r['a'] and r['b']) or r['staged'] != J or shape != [(k, True) for k in range(1, 7)] \
            or set(J.values()) != {1}: fail(3, '%s first' % sorted(C)[0])
if len(res) != 6 or set(res.values()) != {1} or not cut: fail(3, 'engine')
# L4
cj, pj = diagrams([L, Z], [1, 1], 7, {'b', 'g'}, False)
c1, p1, c2, p2 = staged([L, Z], {'g'}, {'b'}, 7, False)
line('L4: Girard, trees, L and Z. all at once: correct %s, results %s' % (cj, results(pj)))
line('    g first: first stage %s, results %s; second stage %s, results %s' % (c1, results(p1), c2, results(p2)))
if cj != dict([(1, 2)] + [(n, 1) for n in range(2, 8)]) or results(pj) != {OUTa: 1}: fail(4, 'all at once')
if c1 != {1: 2} or results(p1) != {OUTa: 1} or c2 != {1: 1} or results(p2) != {OUTa: 1}: fail(4, 'g first')
# L5
for loops in (False, True):
    nm = 'loops and copies' if loops else 'trees'
    cj, pj = diagrams([P0, T, U], [1, 1, 1], 7, {'b', 'g'}, loops)
    line('L5: Girard, %s, control. all at once: correct %s, results %s' % (nm, cj, results(pj)))
    if cj != {1: 3, 2: 2, 3: 1} or results(pj) != {OUT0: 1}: fail(5, nm + ' all at once')
    for C, D, mid in (({'g'}, {'b'}, {(2, canon([R('+', 'b', zero)])), (1, canon(U))}),
                      ({'b'}, {'g'}, {(2, canon([R('-', 'g', X), R(None, 'out', X)])), (1, canon(P0))})):
        c1, p1, c2, p2 = staged([P0, T, U], C, D, 7, loops)
        got = {(w, canon(a)) for w, a in p1}
        line('    %s first: first stage %s, complete %s; second stage %s, results %s'
             % (sorted(C)[0], c1, sorted(got), c2, results(p2)))
        if c1 != {1: 3, 2: 1} or got != mid or len(p1) != 2 or c2 != {1: 1, 2: 1, 3: 1} \
                or results(p2) != {OUT0: 1}: fail(5, '%s %s first' % (nm, sorted(C)[0]))
        if max(list(c1) + list(c2)) > max(cj): fail(5, 'a stage larger than all at once')
line()
for k in range(1, 6): line('L%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'girard_caveat.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

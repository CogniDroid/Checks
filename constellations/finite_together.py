# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "When pieces stay finite
# together", and section 2, "A loop between information and matter".
# Exact form (Claude's), in either reading (correct diagrams with loops and copies; a tree is one kind):
#  - A chain is a diagram whose occurrences form a path; it crosses each time a link joins an occurrence of a
#    star of one piece to an occurrence of a star of the other. The correct diagrams of a constellation are
#    finitely many exactly when its correct chains are bounded in length (every connected part of a correct
#    diagram is correct; if every chain of L links fails, a correct diagram has at most
#    1 + d + d(d-1) + ... + d(d-1)^(L-2) occurrences, d the largest number of rays of a star, since from any
#    occurrence a shortest path to any other is a chain).
#  - Two finite pieces stay finite together exactly when, for some K, every chain that crosses K times fails.
#    Enough: a correct chain is cut by its crossings into chains of one piece, each correct, so bounded in
#    length since the piece is finite; with fewer than K crossings the chain is bounded too. Needed: when the
#    whole is finite its correct chains are bounded, and so are their crossings. Having no loop across the
#    pieces in the map of possible links is one way to meet it; a loop across whose equations clash after a
#    few passes is another.
# Predictions, written before the run (chains followed up to 12 links, failing ones dropped):
#  T1. The two inert pieces P = [-p(X), +q(s(X))] and Q = [-q(Y), +p(Y)]: each alone has no correct chain with
#      a link; together there is a correct chain of every length up to 12, crossing at every link, so no K.
#  T2. A loop across that clashes: P = [-p(X), +q(X)] and Q = [-q(a), +p(b)]. Each alone has no correct chain
#      with a link; together the map has a loop across (P to Q by q, Q to P by p), but the longest correct
#      chain has 2 links, both crossing, and every chain crossing 3 times fails: finite together.
#  T3. The same with Q = [-q(a), +p(a)]: the loop closes without a clash (X = a each time), correct chains of
#      every length up to 12: no K.
# Writes results/finite_together.txt. Seconds.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(HERE, '..', 'engine', 'eng_exec.py')
ns = {}; exec(open(ENG).read(), ns)
unify, ren, matchable = ns['unify'], ns['ren'], ns['matchable']
out = []; ok = {k: True for k in (1, 2, 3)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL T%d: %s' % (k, m))

def chains(PHI, piece, Lmax=12):
    """Correct chains up to Lmax links: for each length, how many (as walks from each start, both directions
    counted) and the most crossings among them."""
    adj = {(i, j): [(i2, j2) for i2, st2 in enumerate(PHI) for j2, r2 in enumerate(st2) if matchable(PHI[i][j], r2)]
           for i, st in enumerate(PHI) for j, _ in enumerate(st)}
    count = {}; most = {}
    stack = [((i, x), 0, 0, {}) for i in range(len(PHI)) for x in range(len(PHI[i]))]
    while stack:
        (T, x), n, cross, s = stack.pop()
        for (T2, y) in adj[(T, x)]:
            s2 = unify(ren(PHI[T][x][1], n), ren(PHI[T2][y][1], n + 1), s)
            if s2 is None: continue
            c2 = cross + (piece[T] != piece[T2]); L = n + 1
            count[L] = count.get(L, 0) + 1; most[L] = max(most.get(L, 0), c2)
            if L < Lmax:
                for x2 in range(len(PHI[T2])):
                    if x2 != y: stack.append(((T2, x2), L, c2, s2))
    return dict(sorted(count.items())), dict(sorted(most.items()))

def R(s, h, *a): return (s, (h,) + tuple(a))
X, Y = 'X', 'Y'
def report(k, name, P, Q):
    cP, _ = chains([P], [0]); cQ, _ = chains([Q], [1]); c, m = chains([P, Q], [0, 1])
    line('T%d: %s: alone %s and %s; together, correct chains by length %s, most crossings %s' % (k, name, cP, cQ, c, m))
    return cP, cQ, c, m
cP, cQ, c, m = report(1, 'P, Q', [R('-', 'p', X), R('+', 'q', ('s', X))], [R('-', 'q', Y), R('+', 'p', Y)])
if cP or cQ or set(c) != set(range(1, 13)) or any(m[L] != L for L in m): fail(1, 'see counts')
cP, cQ, c, m = report(2, 'P, Q clashing', [R('-', 'p', X), R('+', 'q', X)], [R('-', 'q', ('a',)), R('+', 'p', ('b',))])
if cP or cQ or max(c) != 2 or m.get(2) != 2: fail(2, 'see counts')
cP, cQ, c, m = report(3, 'P, Q closing', [R('-', 'p', X), R('+', 'q', X)], [R('-', 'q', ('a',)), R('+', 'p', ('a',))])
if cP or cQ or set(c) != set(range(1, 13)): fail(3, 'see counts')
line()
for k in (1, 2, 3): line('T%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'finite_together.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

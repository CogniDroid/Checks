# Refers to: Finite and Infinite: Rules, Games and the Self, section 16 ("A duration of its own").
# Rebuilt on 29 Dec 2026: the original script was lost. Prediction is the document's statement, written here before
# the run; the nets tried are my pick.
#
# Set-up. MLL proof nets with axiom links on atoms only. A cut-elimination step either splits a cut on A (x) B
# against A^ par B^ into two cuts, on A against A^ and on B against B^ (removing the two links), or removes a cut
# against an axiom link (the axiom's other end takes the cut's other side). Every order of steps is followed to the
# end, and the length of each complete run is recorded.
# Nets: pi1 is the eta-expanded identity on A, |- A^, A, with its A^ side combined with random axiom nets by random
# tensor and par links (its A untouched); pi2 likewise for A^ (its A^ untouched). The cut joins pi1's A to pi2's A^.
# Formulas: every formula with 0, 1 or 2 connectives on the literals p, p^, q, q^, and 300 random formulas with
# 3 and 300 with 4 connectives (seed 2026).
#
# Predictions:
#  T1. A cut on a formula with c connectives takes exactly 2c + 1 steps, whatever the order: every complete run has
#      that length (c splits, then c + 1 axiom steps), for every formula and context tried.
#  T2. Every complete run ends with no cut left, in a cut-free net with the conclusions of pi1 and pi2 less the cut
#      pair.
import os, random, itertools
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {1: True, 2: True}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL T%d: %s' % (k, m))

def dual(A):
    if A[0] == 'at': return ('at', A[1], -A[2])
    return ('p' if A[0] == 't' else 't', dual(A[1]), dual(A[2]))
def conn(A): return 0 if A[0] == 'at' else 1 + conn(A[1]) + conn(A[2])
class Net:
    def __init__(self): self.n = 0; self.links = []; self.form = {}
    def edge(self, A): self.n += 1; self.form[self.n] = A; return self.n
def eta(net, A):
    """Add the eta-expanded identity on A; return (edge of A^, edge of A)."""
    if A[0] == 'at':
        e1, e2 = net.edge(dual(A)), net.edge(A); net.links.append(('ax', e1, e2)); return e1, e2
    a1, a2 = eta(net, A[1]); b1, b2 = eta(net, A[2])
    top = net.edge(A); bot = net.edge(dual(A))
    net.links.append((A[0], a2, b2, top)); net.links.append(('t' if A[0] == 'p' else 'p', a1, b1, bot))
    return bot, top
def conclusions(net):
    used = set()
    for L in net.links:
        if L[0] in ('t', 'p'): used.update(L[1:3])
        elif L[0] == 'cut': used.update(L[1:3])
    born = set()
    for L in net.links:
        if L[0] == 'ax': born.update(L[1:3])
        elif L[0] in ('t', 'p'): born.add(L[3])
    return sorted(born - used)
def grow(net, keep, rng, steps, exclude=frozenset()):
    """Random tensor/par links on the conclusions other than `keep`, with fresh axioms as needed."""
    for _ in range(steps):
        free = [e for e in conclusions(net) if e != keep and e not in exclude]
        if rng.random() < 0.5 or len(free) < 2:
            at = ('at', rng.choice('pq'), rng.choice((1, -1))); e1, e2 = net.edge(dual(at)), net.edge(at)
            net.links.append(('ax', e1, e2)); free += [e1, e2]
            # tensor one of the old conclusions with one end of the new axiom, keeping the net connected
            old = [e for e in free if e not in (e1, e2)]
            if old:
                x = rng.choice(old); y = rng.choice((e1, e2)); c = net.edge(('t', net.form[x], net.form[y]))
                net.links.append(('t', x, y, c))
        else:
            x, y = rng.sample(free, 2); c = net.edge(('p', net.form[x], net.form[y]))
            net.links.append(('p', x, y, c))
def build(A, rng, steps):
    net = Net()
    a_dual1, a1 = eta(net, A); grow(net, a1, rng, steps)        # pi1: keep A
    pi1 = frozenset(conclusions(net))
    a_dual2, a2 = eta(net, A); grow(net, a_dual2, rng, steps, pi1)   # pi2: keep A^, leave pi1 alone
    net.links.append(('cut', a1, a_dual2))
    return net
def runs(net):
    """Lengths of every complete run of cut elimination, and the conclusions and cuts at each end."""
    start = frozenset(net.links)
    @lru_cache(maxsize=None)
    def go(links):
        L = set(links); by_concl = {}
        for l in L:
            if l[0] == 'ax': by_concl[l[1]] = l; by_concl[l[2]] = l
            elif l[0] in ('t', 'p'): by_concl[l[3]] = l
        succ = []
        for c in [l for l in L if l[0] == 'cut']:
            x, y = c[1], c[2]
            for u, v in ((x, y), (y, x)):
                lu = by_concl[u]
                if lu[0] == 'ax':                                  # axiom step
                    other = lu[2] if lu[1] == u else lu[1]
                    lv = by_concl[v]
                    new = (L - {c, lu})
                    # v is now replaced by `other`: rename v to other in the link that made v
                    new.remove(lv); lv2 = tuple(other if (i > 0 and e == v) else e for i, e in enumerate(lv))
                    new.add(lv2); succ.append(frozenset(new))
            lx, ly = by_concl[x], by_concl[y]
            if lx[0] in ('t', 'p') and ly[0] in ('t', 'p') and lx[0] != ly[0]:   # multiplicative step
                new = (L - {c, lx, ly}) | {('cut', lx[1], ly[1]), ('cut', lx[2], ly[2])}
                succ.append(frozenset(new))
        if not succ:
            paths[links] = 1; return frozenset({(0, links)})
        res = set(); paths[links] = 0
        for s in set(succ):
            for n, end in go(s): res.add((n + 1, end))
            paths[links] += paths[s]
        return frozenset(res)
    paths = {}
    r = go(start); runs.orders = paths[start]
    return r
def check(A, rng, steps=4):
    net = build(A, rng, steps); c = conn(A)
    concl_before = sorted(e for e in conclusions(net))
    res = runs(net); orders = runs.orders
    lengths = {n for n, _ in res}
    if lengths != {2 * c + 1}: fail(1, 'A = %s: lengths %s' % (A, sorted(lengths)))
    for n, end in res:
        if any(l[0] == 'cut' for l in end): fail(2, 'cut left for %s' % (A,))
        tmp = Net(); tmp.links = list(end)
        if sorted(conclusions(tmp)) != concl_before: fail(2, 'conclusions changed for %s' % (A,))
    return len(res), orders
LITS = [('at', x, s) for x in 'pq' for s in (1, -1)]
def formulas(c):
    if c == 0: return LITS
    fs = []
    for k in range(c):
        for A in formulas(k):
            for B in formulas(c - 1 - k):
                fs += [('t', A, B), ('p', A, B)]
    return fs
rng = random.Random(2026)
tally = {}
for c in (0, 1, 2):
    fs = formulas(c); ends = 0; most = 0; total = 0
    for A in fs:
        e, o = check(A, rng); ends += e; most = max(most, o); total += o
    tally[c] = (len(fs), ends)
    line('T1. c = %d: %d formulas, %d orders of elimination in all (at most %d for one formula), each run %d step(s); distinct end nets: %d (one per formula)'
         % (c, len(fs), total, most, 2 * c + 1, ends))
def rand_formula(c):
    if c == 0: return rng.choice(LITS)
    k = rng.randrange(c); return (rng.choice('tp'), rand_formula(k), rand_formula(c - 1 - k))
for c in (3, 4):
    most = total = 0
    for _ in range(300):
        e, o = check(rand_formula(c), rng); most = max(most, o); total += o
    line('T1. c = %d: 300 random formulas, %d orders of elimination in all (at most %d for one formula), each run %d steps' % (c, total, most, 2 * c + 1))
line()
for k in (1, 2): line('T%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'duration.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

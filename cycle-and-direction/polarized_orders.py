# Refers to: Self-Duality and Half-Duality, section 18, "Which polarity the result has" (with "The four-sided calculus
# does not tell them apart").
# The four orders of section 18 with polarity and Laurent's structural rules, without Mix.
# Sources, read in full: O. Laurent, "Polarized proof-nets and lambda-mu-calculus", Theoretical Computer Science 290
# (2003), Definitions 1, 2, 4, 5 (structural rules on any negative formula; correction graph: positive edges upwards,
# negative edges downwards, boxes erased; a proof-net: acyclic correction graph, exactly one positive conclusion or
# dereliction, boxes correct); O. Laurent, "Polarized proof-nets: proof-nets for LC", TLCA 1999, Definition 3 and
# Proposition 1 (a provable sequent has at most one positive formula). TLCA 1999's LLP keeps structural rules on
# ?-formulas only; the 2003 rules are used here.
#
# The calculus (written before any run).
#  Formulas: atoms on levels as in acycle_nets.py (negation adds 2); t, dt, p, dp; two shifts, dn (down, Laurent's !)
#  and up (up, Laurent's ?). Positive: positive atoms, t and dt of positives, dn of a negative. Negative: negative atoms,
#  p and dp of negatives, up of a positive. Negation exchanges dn and up and is acycle_nets.neg on the rest.
#  Atoms (my pick, approved): X (the text's A) negative, Y (B) positive, Z negative; their duals the other way.
#  Contracts, with the fewest shifts (approved): c1 = A- (.) B+ = dt(dn X, Y); c2 = B+ (.)' A- = dp(up Y, X);
#  n1 = A- (.)' B+ = dp(X, up Y); n2 = B+ (.) A- = dt(Y, dn X). A view K -o C is the sequent |- neg(K), C.
#  C: the 7,688 formulas of four_orders.py, each with the fewest shifts (a shift exactly where a part's polarity differs
#  from its connective's; none at the root).
#  Without order (Laurent): nodes ax, t/dt (as tensor), p/dp (as par), dn (! with a box), up (dereliction),
#  contraction and weakening on any negative edge. Correct = Definition 5, boxes searched: a box holds its principal's
#  part and whatever keeps its other conclusions negative, enlarged where needed; boxes nested or apart.
#  With order (my construction, not in Laurent or in A Cycle and a Direction): the drawing order of acycle_nets.is_net
#  (twist: parts of dp swapped; mirror: parts of dt swapped); a shift drawn as its part; a weakened part drawn as
#  nothing; a contraction's copies drawn next to each other in any order ("adjacent", my pick) or each anywhere in the
#  cycle ("anywhere"). Tests: no two axiom links cross; Slavnov's directed test (acycle_nets.has_ess_directed_cycle)
#  on the graph without weakened parts, shifts passed through, plain pars and contractions switched. Laurent's
#  criterion takes the place of the switching test. No Mix.
#  Without order, an exact prover decides first: negatives kept as a set (they can be copied and dropped), the one
#  positive formula in focus, one dereliction when there is none (the search of LC).
#
# Hand argument (step 2; mine, not checked by others).
#  Each atom occurs once in the contract and once in C, with opposite polarities.
#  (1) Weakening alone does add something, against my expectation in the plan: dropping a negative part drops its atoms,
#  and their partners must go too, which is possible when each partner sits in a dropped negative part (a negative
#  atom, or a positive one under up). So matched pairs can be dropped, the work Mix did:
#  |- X^, X p (Z p up Z^) needs Mix in MLL, and holds here by dropping Z and up Z^ (H1).
#  (2) Contraction can copy a negative atom directly, and a positive one under up, so an atom can be used more than
#  once (H2); the atom count gives no bound on copies. The search is bounded by a stated number of extra copies.
#  (3) By Definition 5 each level (outside boxes, and inside each box) has exactly one positive conclusion or
#  dereliction: in a sequent of negative formulas exactly one up is opened at that level, so of two links that each
#  need a dereliction one must be dropped or boxed.
#  Added after a trial of these functions on C = A p B, before the first run:
#  (4) Copying a negative par and dropping a different part in each copy exchanges its two parts: |- neg(n1), X p up Y
#  passes under the twist rule only so (H3). So with these rules the parts of a negative formula can be put in either
#  order, while a positive formula cannot be copied and keeps its order.
#  H3. |- neg(n1), X p up Y under the twist rule: rejected with structural rules off, rejected with weakening alone,
#      accepted with one extra copy (seen in the trial).
#
# Predictions (written before the first run).
#  H1. The prover accepts |- X^, X p (Z p up Z^); is_net rejects it with the shifts erased.
#  H2. The prover accepts |- X^ t X^, X (X used twice), and the search finds it with one extra copy.
#  V1. On 3,000 random small polarized sequents (seed 2026, up to five atom occurrences, names may repeat) the prover
#      and the search (Definition 5, up to two extra copies) agree, except where the prover needs more copies; those are
#      found with three.
#  V2. No sequent that either accepts holds two positive formulas.
#  V3. Structural rules off: every sequent accepted with order is accepted by is_net once the shifts are erased.
#  P1. Structural rules off: no C satisfies both views of any contract, under either rule (as F3 of four_orders.py).
#  P2. Structural rules on: some C satisfy both consensual views, and some both other views, under each rule.
#  P3. Without order the consensual pair and the other pair hold for the same C (c1 and n2, c2 and n1 differ only by
#      order); with order, for different C.
#  P4. Copies placed anywhere accept every sequent that adjacent copies accept (by construction); I expect more.
#  P5. The exchange of four_orders.py F8 (mirror = twist with dt and dp exchanged inside C) does not hold here, since the
#      exchange changes which parts are positive.
#  P6. Raising the bound from one extra copy to two changes no count.
# First run: stopped at its limit of 10,000 seconds with no results; the search at two extra copies built too many
# expansions (seen in a timing of V1's first 60 sequents).
# Changed after the first run, before the second (no prediction changed):
#  - Before building, the search drops every expansion whose atoms cannot all be linked, or whose derelictions do not
#    number one per level (in all: the number of boxes, plus one if no sequent formula is positive). Definition 5
#    rejects these anyway, so no verdict changes.
#  - A contraction makes two copies at one place (before: up to one more than the bound). More copies come from
#    contracting again inside a copy; three copies of one formula at one place are no longer tried.
#  - Each search with two or three extra copies stops after 30 seconds; those stopped are counted.
#  - Added: the tables with two and three extra copies.
# Outcome (second run, predictions untouched): H1 to H3, V2, V3, P1 to P5 held; V1 and P6 failed.
#  V1: on 8 of 3,000 sequents the prover finds a proof and the search did not, with up to three extra copies. That is
#  the script, not the prediction: the box search grew a box only through its doors, so it missed a box holding a part
#  not joined to its principal, as in |- b t dn b^, a, b^ p up a^ (the box drops b^ and holds the link of a with up a^).
#  P6: with two extra copies 3,584 of the 4,480 views that failed with one hold; three extra copies add none.
# Changed after the second run, before the third: a box may also take in any other node of its level (V1).
# Outcome (third run, predictions untouched): all held except P6; the counts of the four orders are those of the
# second run.
#  V1: the prover and the search agree on all 3,000 sequents with one extra copy.
#  P6: with two extra copies 3,584 of the 4,480 views that failed with one hold; three add none (896 still fail, none
#  stopped), so the counts settle at two. With two extra copies placed anywhere, every view that holds without order
#  holds with order (5,000, 1,604, 1,604, 5,000) and both pairs hold for the same 1,604 C; with copies next to each
#  other, 1,572 each, 1,540 in common.
# Writes results/polarized_orders.txt.
import os, sys, itertools, random, importlib.util, signal
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('acn', os.path.join(HERE, 'acycle_nets.py'))
acn = importlib.util.module_from_spec(spec); spec.loader.exec_module(acn)
BIN = ('t', 'dt', 'p', 'dp')
BASE = {'X': '-', 'Y': '+', 'Z': '-'}

def apol(F):
    s = BASE[F[1]]
    return s if F[2] % 4 in (0, 1) else ('+' if s == '-' else '-')
def pol(F):
    if F[0] == 'a': return apol(F)
    return '+' if F[0] in ('t', 'dt', 'dn') else '-'
def neg(F):
    if F[0] == 'a': return ('a', F[1], (F[2] + 2) % 4)
    if F[0] == 'dn': return ('up', neg(F[1]))
    if F[0] == 'up': return ('dn', neg(F[1]))
    c, A, B = F
    return {'t': ('p', neg(B), neg(A)), 'p': ('t', neg(B), neg(A)),
            'dt': ('dp', neg(A), neg(B)), 'dp': ('dt', neg(A), neg(B))}[c]
def polarize(F):
    if F[0] == 'a': return F
    c, A, B = F
    want = '+' if c in ('t', 'dt') else '-'
    def fit(G): return G if pol(G) == want else (('dn', G) if want == '+' else ('up', G))
    return (c, fit(polarize(A)), fit(polarize(B)))
def erase(F):
    if F[0] == 'a': return F
    if F[0] in ('dn', 'up'): return erase(F[1])
    return (F[0], erase(F[1]), erase(F[2]))
def is_pol(F):
    if F[0] == 'a': return True
    if F[0] in ('dn', 'up'):
        return is_pol(F[1]) and pol(F[1]) == ('-' if F[0] == 'dn' else '+')
    want = '+' if F[0] in ('t', 'dt') else '-'
    return all(is_pol(G) and pol(G) == want for G in F[1:])
def swap_d(F):
    if F[0] == 'a': return F
    if F[0] in ('dn', 'up'): return (F[0], swap_d(F[1]))
    return ({'dt': 'dp', 'dp': 'dt'}.get(F[0], F[0]), swap_d(F[1]), swap_d(F[2]))

# ---- the prover without order (exact) ----
def saturate(negs):
    out, todo = set(), list(negs)
    while todo:
        F = todo.pop()
        if F[0] in ('p', 'dp'): todo += [F[1], F[2]]
        else: out.add(F)
    return frozenset(out)
def prove(seq):
    P = [F for F in seq if pol(F) == '+']
    if len(P) > 1: return False
    memo = {}
    def go(negs, foc, path):
        R = saturate(negs); key = (R, foc)
        if key in memo: return True
        if key in path: return False
        path = path | {key}
        if foc is not None:
            if foc[0] == 'a': r = neg(foc) in R
            elif foc[0] in ('t', 'dt'): r = go(R, foc[1], path) and go(R, foc[2], path)
            else: r = go(R | {foc[1]}, None, path)
        else: r = any(F[0] == 'up' and go(R, F[1], path) for F in R)
        if r: memo[key] = True
        return r
    return go(frozenset(F for F in seq if pol(F) == '-'), P[0] if P else None, frozenset())

# ---- proof structures and Laurent's Definition 5 ----
_EN, _EE = {}, {}
def exp_node(F, b, weak):
    key = (F, b, weak)
    if key in _EN: return _EN[key]
    if F[0] == 'a': res = [(('atom', F), 0)]
    elif F[0] in BIN:
        res = [((F[0], F, l, r), ul + ur) for l, ul in exp_edge(F[1], b, weak) for r, ur in exp_edge(F[2], b - ul, weak)]
    else: res = [((F[0], F, c), u) for c, u in exp_edge(F[1], b, weak)]
    _EN[key] = res; return res
def exp_edge(F, b, weak):
    key = (F, b, weak)
    if key in _EE: return _EE[key]
    res = []
    if pol(F) == '-':
        if weak: res.append((('w', F), 0))
        res += exp_node(F, b, weak)
        if b > 0 and weak:
            own = exp_node(F, b - 1, weak)
            for i, j in itertools.combinations_with_replacement(range(len(own)), 2):
                used = own[i][1] + own[j][1] + 1
                if used <= b: res.append((('c', F, [own[i][0], own[j][0]]), used))
    else: res = list(exp_node(F, b, weak))
    _EE[key] = res; return res
def sig(x):
    c, up, dn, st = {}, 0, 0, [x]
    while st:
        y = st.pop(); k = y[0]
        if k == 'atom': key = (y[1][1], pol(y[1])); c[key] = c.get(key, 0) + 1
        elif k == 'c': st += y[2]
        elif k != 'w':
            up += k == 'up'; dn += k == 'dn'; st += list(y[2:])
    return tuple(sorted(c.items())), up - dn
def exp_seq(seq, b, weak):
    """Expansions of the whole sequent that could pass Definition 5: atoms balanced, one dereliction per level."""
    P = sum(pol(F) == '+' for F in seq)
    groups = []
    for F in seq:
        g = {}
        for x, u in exp_edge(F, b, weak):
            cs, d = sig(x); g.setdefault((u, cs, d), []).append(x)
        groups.append(list(g.items()))
    for keys in itertools.product(*groups):
        used = sum(k[0] for k, _ in keys)
        if used > b or sum(k[2] for k, _ in keys) != 1 - P: continue
        tot = {}
        for k, _ in keys:
            for a, n in k[1]: tot[a] = tot.get(a, 0) + n
        if any(tot.get((nm, '-'), 0) != tot.get((nm, '+'), 0) for nm, _ in tot): continue
        for combo in itertools.product(*[xs for _, xs in keys]): yield list(combo), used
class Slow(Exception): pass
def capped(fn, secs):
    """fn() or None if it takes longer than secs seconds."""
    def h(s, f): raise Slow()
    old = signal.signal(signal.SIGALRM, h); signal.alarm(secs)
    try: return fn()
    except Slow: return None
    finally: signal.alarm(0); signal.signal(signal.SIGALRM, old)
def build(sx):
    N, E, atoms = [], [], []
    def ne(F, up): E.append([up, None, pol(F), F]); return len(E) - 1
    def nn(k): N.append([k, []]); return len(N) - 1
    def bd(x):
        k = x[0]
        if k == 'atom': i = ne(x[1], None); atoms.append(i); return i
        if k == 'w': return ne(x[1], nn('w'))
        n = nn(k); ps = [bd(y) for y in (x[2] if k == 'c' else x[2:])]
        for p in ps: E[p][1] = n
        N[n][1] = ps; return ne(x[1], n)
    roots = [bd(x) for x in sx]
    return N, E, atoms, roots
def box_candidates(N, E, out, d):
    pe = N[d][1][0]
    def close(S0):
        S = set(S0); st = list(S)
        while st:
            n = st.pop()
            for p in N[n][1]:
                u = E[p][0]
                if u not in S: S.add(u); st.append(u)
            for e in out[n]:
                if e == pe: continue
                v = E[e][1]
                if v is not None and v in S: continue
                if E[e][2] == '+':
                    if v is None or v == d: return None
                    S.add(v); st.append(v)
        return None if d in S else frozenset(S)
    start = close({E[pe][0]})
    if start is None: return []
    seen, todo, res = {start}, [start], []
    while todo:
        S = todo.pop()
        if sum(N[n][0] == 'up' for n in S) == 1 + sum(N[n][0] == 'dn' for n in S): res.append(S)
        for v in range(len(N)):
            if v in S or v == d: continue
            T = close(S | {v})
            if T is not None and T not in seen: seen.add(T); todo.append(T)
    return res
def acyclic(adj):
    col = {}
    def dfs(v):
        col[v] = 1
        for w in adj.get(v, ()):
            c = col.get(w, 0)
            if c == 1 or (c == 0 and not dfs(w)): return False
        col[v] = 2; return True
    return all(col.get(v, 0) == 2 or dfs(v) for v in list(adj))
def region_ok(N, E, R, boxes, owner):
    inner = [d for d, S in boxes.items() if d != owner and (S | {d}) <= R]
    maxi = [d for d in inner if not any(d2 != d and d in boxes[d2] for d2 in inner)]
    rep = {n: n for n in R}
    for d in maxi:
        for n in boxes[d]: rep[n] = d
    count = sum(1 for n in R if rep[n] == n and N[n][0] == 'up')
    adj = {}
    for u, v, p, F in E:
        ru = rep[u] if u in R else None
        rv = rep[v] if v is not None and v in R else None
        if ru is None and rv is None: continue
        if ru is not None and ru == rv: continue
        if ru is None: return False
        if p == '-':
            if rv is not None: adj.setdefault(ru, set()).add(rv)
        elif rv is None: count += 1
        else: adj.setdefault(rv, set()).add(ru)
    return count == 1 and acyclic(adj)
def laurent_ok(N, E):
    out = [[] for _ in N]
    for i, e in enumerate(E): out[e[0]].append(i)
    ds = [i for i, n in enumerate(N) if n[0] == 'dn']
    cands = [box_candidates(N, E, out, d) for d in ds]
    if any(not c for c in cands): return False
    allR = frozenset(range(len(N)))
    for choice in itertools.product(*cands):
        boxes = dict(zip(ds, choice))
        good = True
        for (d1, S1), (d2, S2) in itertools.combinations(boxes.items(), 2):
            B1, B2 = S1 | {d1}, S2 | {d2}
            if B1 & B2 and not (B1 <= S2 or B2 <= S1): good = False; break
        if good and region_ok(N, E, allR, boxes, None) and all(region_ok(N, E, S, boxes, d) for d, S in boxes.items()):
            return True
    return False
def structures(seq, b, weak):
    """Laurent-correct proof structures of seq with at most b extra copies (weak: weakening and contraction allowed)."""
    for sx, _ in exp_seq(tuple(seq), b, weak):
        N, E, atoms, roots = build(sx)
        by = {}
        for a in atoms: by.setdefault(E[a][3][1], ([], []))[0 if E[a][2] == '-' else 1].append(a)
        if any(len(x) != len(y) for x, y in by.values()): continue
        names = list(by)
        for perms in itertools.product(*[itertools.permutations(by[x][1]) for x in names]):
            N2 = [list(n) for n in N]; E2 = [list(e) for e in E]
            for x, perm in zip(names, perms):
                for a, c in zip(by[x][0], perm):
                    N2.append(['ax', []]); k = len(N2) - 1; E2[a][0] = k; E2[c][0] = k
            if laurent_ok(N2, E2): yield N2, E2, roots

# ---- the order ----
def directed_ok(N, E, roots, stats=None):
    idx, nodes = {}, []
    def of_edge(e):
        n = E[e][0]; k = N[n][0]
        if k == 'w': return None
        if k in ('dn', 'up'): return of_edge(N[n][1][0])
        key = ('atom', e) if k == 'ax' else ('node', n)
        if key in idx: return idx[key]
        i = idx[key] = len(nodes); nodes.append(None)
        if k == 'ax': F = E[e][3]; nodes[i] = ('a', F[1], F[2])
        elif k in BIN:
            l, r = [of_edge(p) for p in N[n][1]]
            nodes[i] = (k, -1 if l is None else l, -1 if r is None else r)
        else: nodes[i] = ('c', tuple(x for x in (of_edge(p) for p in N[n][1]) if x is not None))
        return i
    for r in roots: of_edge(r)
    links = []
    for i, n in enumerate(N):
        if n[0] == 'ax':
            es = [j for j, e in enumerate(E) if e[0] == i]
            if all(('atom', j) in idx for j in es): links.append((idx[('atom', es[0])], idx[('atom', es[1])]))
    sw = []
    for i, nd in enumerate(nodes):
        if nd[0] == 'p':
            ch = [x for x in nd[1:] if x != -1]
            if len(ch) == 2: sw.append((i, ch))
        elif nd[0] == 'c' and len(nd[1]) >= 2: sw.append((i, list(nd[1])))
    M = len(nodes)
    for choice in itertools.product(*[ch for _, ch in sw]):
        cm = {i: c for (i, _), c in zip(sw, choice)}
        adj = {v: set() for v in range(M)}
        def add(a, b): adj[a].add(b); adj[b].add(a)
        for a, b in links: add(a, b)
        for i, nd in enumerate(nodes):
            if i in cm: add(i, cm[i])
            elif nd[0] in BIN:
                for x in nd[1:]:
                    if x != -1: add(i, x)
            elif nd[0] == 'c':
                for x in nd[1]: add(i, x)
        if acn.has_ess_directed_cycle(nodes, adj, M): return False
    return True
def words(N, E, roots, rule, mode):
    def draw(e):
        n = E[e][0]; k = N[n][0]
        if k == 'ax': return [([e], [])]
        if k == 'w': return [([], [])]
        if k in ('dn', 'up'): return draw(N[n][1][0])
        if k in BIN:
            l, r = N[n][1]
            if (rule == 'twist' and k == 'dp') or (rule == 'mirror' and k == 'dt'): l, r = r, l
            return [(w1 + w2, b1 + b2) for w1, b1 in draw(l) for w2, b2 in draw(r)]
        subs = [draw(p) for p in N[n][1]]
        res = []
        if mode == 'adjacent':
            for perm in itertools.permutations(range(len(subs))):
                for combo in itertools.product(*[subs[i] for i in perm]):
                    res.append((sum((w for w, _ in combo), []), sum((b for _, b in combo), [])))
        else:
            for combo in itertools.product(*subs):
                res.append(([], [w for w, _ in combo] + sum((b for _, b in combo), [])))
        return res
    def insert(w, blocks):
        if not blocks: yield w; return
        blk = blocks[0]
        for g in range(max(len(w), 1)):
            yield from insert(w[:g] + blk + w[g:], blocks[1:])
    for combo in itertools.product(*[draw(r) for r in roots]):
        w = sum((x for x, _ in combo), []); bl = sum((y for _, y in combo), [])
        yield from insert(w, bl)
def planar(N, E, w):
    pos = {e: k for k, e in enumerate(w)}
    L = []
    for i, n in enumerate(N):
        if n[0] == 'ax':
            es = [j for j, e in enumerate(E) if e[0] == i]
            L.append(tuple(sorted((pos[es[0]], pos[es[1]]))))
    return not any(i < k < j < l or k < i < l < j for (i, j), (k, l) in itertools.combinations(L, 2))
MODES = [(r, m) for r in ('twist', 'mirror') for m in ('adjacent', 'anywhere')]
def verdicts(seq, b, weak, modes=MODES):
    """For each (rule, placement): some Laurent-correct structure passes the order tests. Also: any correct one."""
    res = {m: False for m in modes}; anyc = False
    for N, E, roots in structures(seq, b, weak):
        anyc = True
        if all(res.values()): break
        if not directed_ok(N, E, roots): continue
        for m in modes:
            if not res[m] and any(planar(N, E, w) for w in words(N, E, roots, *m)): res[m] = True
    return res, anyc

# ---- the pool of four_orders.py ----
X, Y, Z, Zd = ('a', 'X', 0), ('a', 'Y', 0), ('a', 'Z', 0), ('a', 'Z', 2)
def trees(leaves):
    if len(leaves) == 1: yield leaves[0]; return
    for k in range(1, len(leaves)):
        for l in trees(leaves[:k]):
            for r in trees(leaves[k:]):
                for c in BIN: yield (c, l, r)
def all_C():
    for perm in itertools.permutations([X, Y]): yield from trees(list(perm))
    for perm in itertools.permutations([X, Y, Z, Zd]): yield from trees(list(perm))
CONTRACTS = {'c1': ('dt', ('dn', X), Y), 'c2': ('dp', ('up', Y), X), 'n1': ('dp', X, ('up', Y)), 'n2': ('dt', Y, ('dn', X))}

if __name__ == '__main__':
    out = []; ok = {}
    def line(s=''): out.append(s); print(s, flush=True)
    def check(name, cond, msg=''):
        ok[name] = ok.get(name, True) and bool(cond)
        if not cond: line('  FAIL %s %s' % (name, msg))
    # H1, H2
    h1 = [('a', 'X', 2), ('p', X, ('p', Z, ('up', Zd)))]
    line('H1: prover %s; is_net with shifts erased (twist) %s' % (prove(h1), acn.is_net([erase(F) for F in h1])))
    check('H1', prove(h1) and not acn.is_net([erase(F) for F in h1]))
    h2 = [('t', ('a', 'X', 2), ('a', 'X', 2)), X]
    r1, c1_ = verdicts(h2, 1, True); r0, c0_ = verdicts(h2, 0, True)
    line('H2: prover %s; search with no extra copy %s, with one %s' % (prove(h2), c0_, c1_))
    check('H2', prove(h2) and c1_ and not c0_)
    h3 = [neg(CONTRACTS['n1']), polarize(('p', X, Y))]; tw = [('twist', 'adjacent')]
    a3, w3, o3 = (verdicts(h3, 0, False, tw)[0][tw[0]], verdicts(h3, 0, True, tw)[0][tw[0]],
                  verdicts(h3, 1, True, tw)[0][tw[0]])
    line('H3: |- neg(n1), X p up Y, twist: structural rules off %s, weakening alone %s, one extra copy %s' % (a3, w3, o3))
    check('H3', not a3 and not w3 and o3)
    # V1, V2
    rng = random.Random(2026); agree = {1: 0, 2: 0, 3: 0}; two_pos_acc = 0; unfinished = 0; unfixed = []
    names = ['a', 'b', 'c']
    for t in range(3000):
        BASE.update({x: rng.choice('+-') for x in names})
        k = rng.choice((1, 2)); occ = []
        for x in names[:k]: occ += [('a', x, 0), ('a', x, 2)]
        if rng.random() < 0.6: occ.append(('a', rng.choice(names[:k]), rng.choice((0, 2))))
        rng.shuffle(occ)
        nf = rng.randint(1, min(3, len(occ))); cuts = sorted(rng.sample(range(1, len(occ)), nf - 1))
        parts = [occ[i:j] for i, j in zip([0] + cuts, cuts + [len(occ)])]
        def rtree(lv):
            if len(lv) == 1: return lv[0]
            k2 = rng.randint(1, len(lv) - 1)
            return (rng.choice(('t', 'p')), rtree(lv[:k2]), rtree(lv[k2:]))
        seq = [polarize(rtree(p)) for p in parts]
        _EN.clear(); _EE.clear()
        pv = prove(seq); s1 = verdicts(seq, 1, True, modes=[])[1]
        if sum(pol(F) == '+' for F in seq) > 1 and (pv or s1): two_pos_acc += 1
        if s1 == pv: agree[1] += 1; continue
        if s1 and not pv: unfixed.append((seq, pv, 1)); continue
        for bb in (2, 3):
            sv = capped(lambda: verdicts(seq, bb, True, modes=[])[1], 30)
            if sv is None: unfinished += 1; break
            if sv == pv: agree[bb] += 1; break
        else: unfixed.append((seq, pv, 3))
    line('V1: 3000 random sequents: prover and search agree with one extra copy on %d, with two on %d more, with three '
         'on %d more; stopped after 30 s: %d; still differ: %d' % (agree[1], agree[2], agree[3], unfinished, len(unfixed)))
    for u in unfixed[:5]: line('    differ: %s' % (u,))
    check('V1', not unfixed)
    line('V2: accepted sequents with two positive formulas: %d' % two_pos_acc)
    check('V2', two_pos_acc == 0)
    # the four orders
    BASE.update({'X': '-', 'Y': '+', 'Z': '-'}); _EN.clear(); _EE.clear()
    Cs = list(all_C()); line('pool: %d formulas C' % len(Cs))
    PC = [polarize(C) for C in Cs]
    keys = list(CONTRACTS)
    comm = {k: set() for k in keys}; off = {(k, r): set() for k in keys for r in ('twist', 'mirror')}
    on = {(k, m): set() for k in keys for m in MODES}; v3bad = []; v3more = 0; need = []
    for i, C in enumerate(PC):
        for k in keys:
            seq = [neg(CONTRACTS[k]), C]
            ro, _ = verdicts(seq, 0, False, modes=[('twist', 'adjacent'), ('mirror', 'adjacent')])
            for r in ('twist', 'mirror'):
                iz = acn.is_net([erase(F) for F in seq], rule=r)
                if ro[(r, 'adjacent')]:
                    off[(k, r)].add(i)
                    if not iz: v3bad.append((k, i, r))
                elif iz: v3more += 1
            if prove(seq):
                comm[k].add(i)
                rv, _ = verdicts(seq, 1, True)
                for m in MODES:
                    if rv[m]: on[(k, m)].add(i)
                    else: need.append((k, i, m))
    line('V3: structural rules off, accepted with order but rejected by is_net (shifts erased): %d; the other way: %d'
         % (len(v3bad), v3more))
    check('V3', not v3bad)
    for r in ('twist', 'mirror'):
        bc = off[('c1', r)] & off[('c2', r)]; bo = off[('n1', r)] & off[('n2', r)]
        line('structural rules off, %s: c1 %d, c2 %d, n1 %d, n2 %d; both consensual %d, both other %d'
             % (r, *[len(off[(k, r)]) for k in keys], len(bc), len(bo)))
        check('P1', not bc and not bo, r)
    line('without order (prover): c1 %d, c2 %d, n1 %d, n2 %d; c1 = n2 %s, c2 = n1 %s; both consensual %d, both other %d'
         % (*[len(comm[k]) for k in keys], comm['c1'] == comm['n2'], comm['c2'] == comm['n1'],
            len(comm['c1'] & comm['c2']), len(comm['n1'] & comm['n2'])))
    for m in MODES:
        bc = on[('c1', m)] & on[('c2', m)]; bo = on[('n1', m)] & on[('n2', m)]
        line('structural rules on, one extra copy, %s, copies %s: c1 %d, c2 %d, n1 %d, n2 %d; both consensual %d, '
             'both other %d, in common %d' % (*m, *[len(on[(k, m)]) for k in keys], len(bc), len(bo), len(bc & bo)))
        for nm, S in (('consensual', bc), ('other', bo)):
            ex = sorted(S, key=lambda j: (len(str(Cs[j])), j))[:2]
            line('    both %s, e.g. %s' % (nm, '; '.join(str(PC[j]) for j in ex)))
        check('P2', bc and bo, str(m)); check('P3', bc != bo, str(m))
    for r in ('twist', 'mirror'):
        a, w = (r, 'adjacent'), (r, 'anywhere')
        sub = all(on[(k, a)] <= on[(k, w)] for k in keys)
        more = sum(len(on[(k, w)] - on[(k, a)]) for k in keys)
        line('copies anywhere vs adjacent, %s: adjacent within anywhere %s; accepted only anywhere %d' % (r, sub, more))
        check('P4', sub and more > 0, r)
    cidx = {C: j for j, C in enumerate(Cs)}
    def img(S): return {cidx.get(swap_d(Cs[j])) for j in S}
    for pl in ('adjacent', 'anywhere'):
        cT = on[('c1', ('twist', pl))] & on[('c2', ('twist', pl))]; oT = on[('n1', ('twist', pl))] & on[('n2', ('twist', pl))]
        cM = on[('c1', ('mirror', pl))] & on[('c2', ('mirror', pl))]; oM = on[('n1', ('mirror', pl))] & on[('n2', ('mirror', pl))]
        e1, e2 = img(cM) == oT, img(oM) == cT
        line('F8 exchange, copies %s: consensual under mirror, swapped, = other under twist %s; other under mirror, '
             'swapped, = consensual under twist %s' % (pl, e1, e2))
        check('P5', not (e1 and e2), pl)
    # Added after the first run, before the second: the tables with two and three extra copies.
    prev, cur = need, on
    for bb in (2, 3):
        cur = {key: set(S) for key, S in cur.items()}; still = []; stopped = changed = 0
        for k, i, m in prev:
            r = capped(lambda: verdicts([neg(CONTRACTS[k]), PC[i]], bb, True, modes=[m])[0][m], 30)
            if r: cur[(k, m)].add(i); changed += 1
            else:
                still.append((k, i, m)); stopped += r is None
        line('%d extra copies: of %d views that failed with %d, %d now hold; stopped after 30 s: %d'
             % (bb, len(prev), bb - 1, changed, stopped))
        if bb == 2: check('P6', changed == 0)
        for m in MODES:
            bc = cur[('c1', m)] & cur[('c2', m)]; bo = cur[('n1', m)] & cur[('n2', m)]
            line('    %s, copies %s: c1 %d, c2 %d, n1 %d, n2 %d; both consensual %d, both other %d, in common %d'
                 % (*m, *[len(cur[(k, m)]) for k in keys], len(bc), len(bo), len(bc & bo)))
        for pl in ('adjacent', 'anywhere'):
            cT = cur[('c1', ('twist', pl))] & cur[('c2', ('twist', pl))]
            oT = cur[('n1', ('twist', pl))] & cur[('n2', ('twist', pl))]
            cM = cur[('c1', ('mirror', pl))] & cur[('c2', ('mirror', pl))]
            oM = cur[('n1', ('mirror', pl))] & cur[('n2', ('mirror', pl))]
            line('    F8 exchange, copies %s: %s, %s' % (pl, img(cM) == oT, img(oM) == cT))
        prev = still
    line()
    for n in ('H1', 'H2', 'H3', 'V1', 'V2', 'V3', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6'):
        line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
    with open(os.path.join(HERE, 'results', 'polarized_orders.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

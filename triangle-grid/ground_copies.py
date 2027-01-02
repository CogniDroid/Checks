# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 2 ("The field read as stars", Still open: "Here a
# position stands in for a term, so unification is only equality; what real terms on the corners would add").
# Written on 2 Jan 2027. Predictions written here before the first run; the model and the readings are mine. A test of
# its own: it shares no code or result with the other scripts.
#
# What it asks: what do variables add to stars, compared with stars whose rays are all ground (equality only)?
# Model (my pick, a small part of stellar resolution): one reactive star (the query) and catalyst stars, each copied
# fresh (its variables renamed) whenever it is used. A step takes the first ray of the query (in order) that has a
# partner: a ray of a catalyst copy of opposite sign whose term unifies with it; it fuses with every such partner at once,
# one new star per partner (the two rays disappear, the unifier applies to the rest). A star with no + or - ray left is a
# complete result; one whose signed rays have no partner is stuck. At most 12 steps; stars still going then are counted
# as cut off. A constraint X != Y drops a star as soon as its two sides are the same term.
# Ground copies: every catalyst and the query replaced by all their copies with each variable set, throughout its star,
# to each term of a finite set U (the terms of the example's symbols up to a stated size); unification then only asks
# whether two terms are equal.
# Lifting (known for resolution as the lifting lemma; here my statement for this model, not checked in the literature):
# the complete results of the ground copies are exactly the ground copies (in U) of the complete results with variables,
# when every term met on the way lies in U.
# Predictions (written before the first run).
#  V1. In every example the two agree in that sense: the ground copies of the results with variables (in U) are exactly
#      the complete results of the ground copies.
#  V2. With the occurs check (X may not be unified with a term containing X) the two agree in the example eq(Y, f(Y));
#      without it the version with variables gives a result no ground copy gives.
#  V3. Cost: the ground constellation has more stars, and where a result keeps a variable (eq(Y, Z) giving out(Y, Y)),
#      one result with a variable stands for |U| ground results.
#  V4. A constraint X != Y, dropped when its sides become equal, gives the same results both ways.
# Outcome (first run): all held. V1: the same complete results both ways in all five examples (add 2 + 1: 1; X + Y = 3:
# 4; X + 1 = R: 5 in U, the version with variables cut once at 12 steps; grandchild: 1; eq(Y, Z): 6). V2: without the
# occurs check the version with variables gives out(f(f(...))), a term that is its own part, and no ground copy does.
# V3: 3 stars against 228 or 258 ground copies for addition, 2 against 42 for eq; one result out(Y, Y) for 6 ground ones.
# V4: 6 pairs both ways. Not predicted: the ground copies must guess every value in advance, and most guesses fail:
# 5, 32, 31, 15 and 30 stuck stars where the version with variables had none.
# Writes results/ground_copies.txt.
import os, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))

# terms: ('?', name) a variable; (f, (args...)) a function symbol, constants with no arguments
def V(n): return ('?', n)
def F(f, *a): return (f, tuple(a))
def isvar(t): return t[0] == '?'
def walk(t, s):
    while isvar(t) and t in s: t = s[t]
    return t
def occurs(v, t, s):
    t = walk(t, s)
    if t == v: return True
    return (not isvar(t)) and any(occurs(v, a, s) for a in t[1])
def unify(a, b, s, oc=True):
    st = [(a, b)]; s = dict(s)
    while st:
        x, y = st.pop(); x, y = walk(x, s), walk(y, s)
        if x == y: continue
        if isvar(x):
            if oc and occurs(x, y, s): return None
            s[x] = y; continue
        if isvar(y):
            if oc and occurs(y, x, s): return None
            s[y] = x; continue
        if x[0] != y[0] or len(x[1]) != len(y[1]): return None
        st.extend(zip(x[1], y[1]))
    return s
def subst(t, s, depth=0):
    t = walk(t, s)
    if isvar(t): return t
    if depth > 60: return ('<cycle>', ())
    return (t[0], tuple(subst(a, s, depth + 1) for a in t[1]))
def tvars(t):
    if isvar(t): return {t}
    return set().union(*[tvars(a) for a in t[1]]) if t[1] else set()
def rename(star, k):
    def r(t): return ('?', t[1] + '#%d' % k) if isvar(t) else (t[0], tuple(r(a) for a in t[1]))
    rays, cons = star
    return ([(p, r(t)) for p, t in rays], [(r(a), r(b)) for a, b in cons])
def show(t):
    if isvar(t): return t[1]
    return t[0] if not t[1] else '%s(%s)' % (t[0], ', '.join(show(a) for a in t[1]))
def run(query, cats, oc=True, steps=12):
    """Complete results (as sorted tuples of neutral rays), stuck and cut-off counts."""
    done, stuck, cut = [], 0, 0
    fresh = itertools.count()
    front = [(query, 0)]
    while front:
        (rays, cons), k = front.pop()
        if any(a == b for a, b in cons): continue
        pol = [i for i, (p, t) in enumerate(rays) if p]
        if not pol: done.append(tuple(sorted(show(t) for p, t in rays))); continue
        if k >= steps: cut += 1; continue
        moved = False
        for i in pol:
            p, t = rays[i]; kids = []
            for c in cats:
                cr, cc = rename(c, next(fresh))
                for j, (q, u) in enumerate(cr):
                    if q and q != p:
                        s = unify(t, u, {}, oc)
                        if s is not None:
                            nr = [(pp, subst(tt, s)) for ii, (pp, tt) in enumerate(rays) if ii != i] + \
                                 [(qq, subst(uu, s)) for jj, (qq, uu) in enumerate(cr) if jj != j]
                            ncons = [(subst(a, s), subst(b, s)) for a, b in cons + cc]
                            kids.append(((nr, ncons), k + 1))
            if kids: front.extend(kids); moved = True; break
        if not moved: stuck += 1
    return done, stuck, cut
def star_vars(star):
    rays, cons = star
    return sorted(set().union(*[tvars(t) for p, t in rays], *[tvars(a) | tvars(b) for a, b in cons]))
def ground_copies(star, U):
    vs = star_vars(star); rays, cons = star
    res = []
    for vals in itertools.product(U, repeat=len(vs)):
        s = dict(zip(vs, vals))
        res.append(([(p, subst(t, s)) for p, t in rays], [(subst(a, s), subst(b, s)) for a, b in cons]))
    return res
def terms_upto(consts, funs, size):
    """All terms with at most `size` symbols."""
    by = {1: [F(c) for c in consts]}
    for n in range(2, size + 1):
        by[n] = []
        for f, ar in funs:
            for parts in itertools.product(range(1, n), repeat=ar):
                if sum(parts) == n - 1:
                    for args in itertools.product(*[by[q] for q in parts]): by[n].append(F(f, *args))
    return [t for n in sorted(by) for t in by[n]]
def parse_result(r):
    return r
def ground_instances_of(results_with_vars, U_show):
    """Ground copies of results that keep variables: by setting each variable name to each shown ground term."""
    out_set = set()
    for r in results_with_vars:
        names = sorted({tok for ray in r for tok in _var_tokens(ray)})
        if not names: out_set.add(r); continue
        for vals in itertools.product(U_show, repeat=len(names)):
            m = dict(zip(names, vals))
            out_set.add(tuple(sorted(_replace(ray, m) for ray in r)))
    return out_set
import re
def _var_tokens(ray): return re.findall(r'(?<![A-Za-z0-9_#])([A-Z][A-Za-z0-9_]*#?[0-9]*)', ray)
def _replace(ray, m): return re.sub(r'(?<![A-Za-z0-9_#])([A-Z][A-Za-z0-9_]*#?[0-9]*)', lambda g: m[g.group(1)], ray)

def example(name, query, cats, U, oc=True, note=''):
    dv, sv, cv = run(query, cats, oc)
    gq = ground_copies(query, U); gc = [g for c in cats for g in ground_copies(c, U)]
    dg, sg, cg = [], 0, 0
    for q in gq:
        d, s_, c_ = run(q, gc, oc); dg += d; sg += s_; cg += c_
    Ushow = [show(u) for u in U]
    lifted = ground_instances_of(set(dv), Ushow)
    inU = {r for r in lifted if all(_inU(ray, Ushow) for ray in r)}
    agree = inU == set(dg)
    line('%s%s: stars %d with variables, %d ground copies (|U| = %d); results with variables %d %s (stuck %d, cut %d); '
         'ground results %d (stuck %d, cut %d); ground copies of the first, in U: %d; the same: %s'
         % (name, note, 1 + len(cats), len(gq) + len(gc), len(U), len(set(dv)), sorted(set(dv))[:4], sv, cv,
            len(set(dg)), sg, cg, len(inU), agree))
    return agree, dv, dg, cv, cg
def _inU(ray, Ushow):
    m = re.match(r'^[a-z_]+\((.*)\)$', ray)
    if not m: return True
    depth = 0; parts = []; cur = ''
    for ch in m.group(1):
        if ch == ',' and depth == 0: parts.append(cur.strip()); cur = ''; continue
        depth += ch == '('; depth -= ch == ')'; cur += ch
    parts.append(cur.strip())
    return all(p in Ushow for p in parts)

def num(n):
    t = F('0')
    for _ in range(n): t = F('s', t)
    return t
ADD = [([('+', F('add', F('0'), V('Y'), V('Y')))], []),
       ([('-', F('add', V('X'), V('Y'), V('Z'))), ('+', F('add', F('s', V('X')), V('Y'), F('s', V('Z'))))], [])]
UN = [num(n) for n in range(6)]
line('V1 lifting')
a1 = example('add 2 + 1 = R', ([('-', F('add', num(2), num(1), V('R'))), ('', F('out', V('R')))], []), ADD, UN)
a2 = example('add X + Y = 3', ([('-', F('add', V('X'), V('Y'), num(3))), ('', F('out', V('X'), V('Y')))], []), ADD, UN)
a3 = example('add X + 1 = R', ([('-', F('add', V('X'), num(1), V('R'))), ('', F('out', V('X'), V('R')))], []), ADD, UN,
             note=' (unbounded with variables, cut at 12 steps)')
PAR = [([('+', F('parent', F(a), F(b)))], []) for a, b in (('tom', 'bob'), ('bob', 'ann'), ('ann', 'joe'))]
UP = [F(c) for c in ('tom', 'bob', 'ann', 'joe')]
a4 = example('grandchild of tom', ([('-', F('parent', F('tom'), V('Y'))), ('-', F('parent', V('Y'), V('Z'))),
                                    ('', F('gc', V('Z')))], []), PAR, UP)
EQ = [([('+', F('eq', V('X'), V('X')))], [])]
UA = terms_upto(['a', 'b'], [('f', 1)], 3)
a5 = example('eq(Y, Z)', ([('-', F('eq', V('Y'), V('Z'))), ('', F('out', V('Y'), V('Z')))], []), EQ, UA)
for nm, (ag, dv, dg, cv, cg) in (('add 2+1', a1), ('add X+Y=3', a2), ('grandchild', a4), ('eq(Y,Z)', a5)):
    check('V1', ag, nm)
check('V1', a3[0], 'add X+1 (within the cut)')
line(); line('V2 the occurs check')
b1 = example('eq(Y, f(Y)), occurs check on', ([('-', F('eq', V('Y'), F('f', V('Y')))), ('', F('out', V('Y')))], []), EQ, UA)
b2 = example('eq(Y, f(Y)), occurs check off', ([('-', F('eq', V('Y'), F('f', V('Y')))), ('', F('out', V('Y')))], []), EQ, UA,
             oc=False)
check('V2', b1[0] and len(set(b1[1])) == 0)
check('V2', len(set(b2[1])) > 0 and len(set(b2[2])) == 0, 'off')
line(); line('V3 cost')
check('V3', len(set(a5[1])) == 1 and len(set(a5[2])) == len(UA), 'eq(Y,Z): %d with variables, %d ground' % (len(set(a5[1])), len(set(a5[2]))))
line('  eq(Y, Z): 1 result with a variable, %d ground results (|U| = %d)' % (len(set(a5[2])), len(UA)))
line(); line('V4 a constraint')
ITEMS = [([('+', F('item', F(c)))], []) for c in ('a', 'b', 'c')]
UI = [F(c) for c in ('a', 'b', 'c')]
c1 = example('pairs of different items', ([('-', F('item', V('X'))), ('-', F('item', V('Y'))), ('', F('pair', V('X'), V('Y')))],
                                          [(V('X'), V('Y'))]), ITEMS, UI)
check('V4', c1[0] and len(set(c1[1])) == 6)
line()
for n in ('V1', 'V2', 'V3', 'V4'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
with open(os.path.join(HERE, 'results', 'ground_copies.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')

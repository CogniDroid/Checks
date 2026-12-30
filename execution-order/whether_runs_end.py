# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "Whether a run ends", and
# section 3, "Loops"; section 2, "What has to be finite".
# Exact form (Claude's), Eng's reading (diagrams with loops and copies; neutral rays inert as in section 3):
#  - A chain is a diagram whose occurrences form a path. Every connected part of a correct diagram is correct,
#    so if every chain of L links fails, every correct diagram has at most 1 + d + d(d-1) + ... + d(d-1)^(L-2)
#    occurrences (d the largest number of rays of a star): from any occurrence a shortest path to any other is
#    a chain. So the correct diagrams are finitely many exactly when the correct chains are bounded in length.
#  - A free turn: a chain from an occurrence of a star S, leaving by a ray r, back to another occurrence of S,
#    entering by a ray other than r, whose equations unify with no variable of the first occurrence bound (its
#    variables sent one to one to variables). Then the turn can be repeated without end (each new turn's
#    equations only meet the previous one through the shared occurrence, whose variables the turn leaves free),
#    so there are correct chains of every length and infinitely many correct diagrams.
#  - Finite cases are run exactly: correct diagrams are built one link at a time, failing ones dropped, until a
#    size has none; a correct diagram is saturated when none of its free rays has a possible partner.
# Predictions, written before the run:
#  W1. Hand cases. The lone star [+b(X), -b(X), +g(X)], C1 = {[+p(0)], [-p(X), +p(s(X))]} and the loop of two
#      inert pieces {[-p(X), +q(s(X))], [-q(Y), +p(Y)]} each have a free turn (of 1, 1 and 2 links). The failing
#      loop {[-p(X), +q(X)], [-q(a), +p(b)]} has none and is finite: correct diagrams {1: 2, 2: 2, 3: 1}, no
#      result (every free ray keeps a partner). C3 = {[+p(0)], [-p(X), out(X)]}: {1: 2, 2: 1}, result out(0).
#  W2. On the 643 loop cases of section 3 (A, M, B of the seed-2026 draw, all at once), no case is found both
#      finite and with a free turn (a check of the code; it follows from the two points above).
#  W3. Of the 297 cases that did not settle by six stars, at least 250 have a free turn of at most 6 links; some
#      of the others may be finite, settling only beyond six stars. Most of the 70 too slow have a free turn.
#  W4. Of the 276 settled cases, some have a free turn (infinitely many correct diagrams, though the results
#      settle); for those found finite, the exact comparison of the three orders gives the same verdicts as at
#      six stars (same result sets across the orders, and same closed results).
#  W5. In every case found finite, the three orders, run exactly, follow the rule of section 3: the result sets
#      differ only where some ray has two or more possible partners (its own copies counting) or some diagram
#      fails, and the closed results only where some ray has two or more possible partners.
# Outcome (written after the run, predictions untouched): W1, W2, W3, W5 held; W4 failed. Four settled cases
# (28, 128, 1007, 1145) were judged at four to six stars with different results across the orders; they are
# finite, their results all at once need seven stars, and run exactly the three orders agree. Eng's engine at
# seven and eight stars (fusion_rerun.run3) gives the same results, not cut: the script was right, the six-star
# judgement was not. Run with the argument four for that check (results/whether_runs_end_four.txt).
# Writes results/whether_runs_end.jsonl and results/whether_runs_end.txt. The exact runs are cut at 12
# occurrences and at 30 s per case (5 s where a free turn was found). About a quarter of an hour.
import os, sys, json, time, signal, multiprocessing as mp, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('fusion_rerun', os.path.join(HERE, 'fusion_rerun.py'))
fr = importlib.util.module_from_spec(spec); spec.loader.exec_module(fr)
NS = fr.NS[False]
unify, subst, ren, isvar, canon_star, matchable = (NS[k] for k in
    ('unify', 'subst', 'ren', 'isvar', 'canon_star', 'matchable'))

def vars_of(t, acc):
    if isvar(t): acc.add(t)
    else:
        for a in t[1:]: vars_of(a, acc)
    return acc

def partners(PHI):
    rays = [(i, j) for i, st in enumerate(PHI) for j, _ in enumerate(st)]
    return {r: [q for q in rays if matchable(PHI[r[0]][r[1]], PHI[q[0]][q[1]])] for r in rays}

def free_turn(PHI, adj, Lmax=6):
    """Shortest free turn of at most Lmax links, as a list of (star, entry ray, exit ray), or None."""
    for L in range(1, Lmax + 1):
        for S in range(len(PHI)):
            for a in range(len(PHI[S])):
                stack = [[(S, None, a)]]
                while stack:
                    w = stack.pop()
                    T, _, x = w[-1]
                    for (T2, y) in adj[(T, x)]:
                        if len(w) == L:
                            if T2 == S and y != a and turn_is_free(PHI, w + [(T2, y, None)]):
                                return w + [(T2, y, None)]
                        else:
                            for x2 in range(len(PHI[T2])):
                                if x2 != y: stack.append(w + [(T2, y, x2)])
    return None

def turn_is_free(PHI, w):
    s = {}
    for k in range(len(w) - 1):
        T, _, x = w[k]; T2, y, _ = w[k + 1]
        s = unify(ren(PHI[T][x][1], k), ren(PHI[T2][y][1], k + 1), s)
        if s is None: return False
    v0 = set()
    for _, t in PHI[w[0][0]]: vars_of(ren(t, 0), v0)
    img = [subst(v, s) for v in sorted(v0)]
    return all(isvar(t) for t in img) and len(set(img)) == len(img)

class Slow(Exception): pass
def _al(sig, frm): raise Slow()

def exact(PHI, cap=12):
    """Correct connected diagrams, built one link at a time. Returns (sizes, results, fails) with results the
    saturated correct diagrams' free rays (canonical, with multiplicity), or None if a size above cap is
    reached."""
    adj = partners(PHI)
    def code(verts, links):
        best = None
        for r in range(len(verts)):
            lab = {r: 0}; order = [r]; k = 0
            while k < len(order):
                v = order[k]; k += 1
                for j in range(len(PHI[verts[v]])):
                    t = links.get((v, j))
                    if t is not None and t[0] not in lab: lab[t[0]] = len(order); order.append(t[0])
            c = tuple((verts[v],) + tuple((lab[links[(v, j)][0]], links[(v, j)][1]) if (v, j) in links else (-1, -1)
                                          for j in range(len(PHI[verts[v]]))) for v in order)
            if best is None or c < best: best = c
        return best
    def free(verts, links):
        return [(v, j) for v in range(len(verts)) for j in range(len(PHI[verts[v]])) if (v, j) not in links]
    sizes = {}; results = {}; fails = False
    level = {}
    for i in range(len(PHI)):
        level.setdefault(code([i], {}), ([i], {}, {}))
    n = 1
    while level:
        if n > cap: return None
        # close the level under links between free rays already there
        work = list(level.values()); k = 0
        while k < len(work):
            verts, links, s = work[k]; k += 1
            fr = free(verts, links)
            for x in range(len(fr)):
                for y in range(x + 1, len(fr)):
                    (v, j), (v2, j2) = fr[x], fr[y]
                    if (verts[v2], j2) not in adj[(verts[v], j)]: continue
                    s2 = unify(ren(PHI[verts[v]][j][1], v), ren(PHI[verts[v2]][j2][1], v2), s)
                    if s2 is None: fails = True; continue
                    l2 = dict(links); l2[(v, j)] = (v2, j2); l2[(v2, j2)] = (v, j)
                    c = code(verts, l2)
                    if c not in level: level[c] = (verts, l2, s2); work.append(level[c])
        sizes[n] = len(level)
        nxt = {}
        for verts, links, s in level.values():
            fr = free(verts, links)
            if not any(adj[(verts[v], j)] for v, j in fr):
                c = canon_star([(PHI[verts[v]][j][0], subst(ren(PHI[verts[v]][j][1], v), s)) for v, j in fr])
                results[c] = results.get(c, 0) + 1
            for (v, j) in fr:
                for (i2, j2) in adj[(verts[v], j)]:
                    m = len(verts)
                    s2 = unify(ren(PHI[verts[v]][j][1], v), ren(PHI[i2][j2][1], m), s)
                    if s2 is None: fails = True; continue
                    l2 = dict(links); l2[(v, j)] = (m, j2); l2[(m, j2)] = (v, j)
                    v2 = verts + [i2]; c = code(v2, l2)
                    if c not in nxt: nxt[c] = (v2, l2, s2)
        level = nxt; n += 1
    return sizes, results, fails

def as_stars(res):
    return fr.NS[False]['as_constellation'](res)

def three_orders(parts, cap=12):
    A, M, B = parts
    out = []; fails = False
    for first, second in ((None, None), (A + M, B), (M + B, A)):
        if first is None:
            r = exact(A + M + B, cap)
            if r is None: return None
            out.append(r[1]); fails |= r[2]; continue
        r1 = exact(first, cap)
        if r1 is None: return None
        stars = as_stars(r1[1])
        r2 = exact(stars + second if second is B else second + stars, cap)
        if r2 is None: return None
        out.append(r2[1]); fails |= r1[2] or r2[2]
    return out, fails

def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_draw.json')))
cases = [[[[(r[0], tup(r[1])) for r in st] for st in part] for part in case] for case in draw['cases']]
RS = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_results.json')))

def work(i):
    t0 = time.time(); parts = cases[i]; PHI = parts[0] + parts[1] + parts[2]
    out = {'case': i, 'before': RS['settle'][str(i)]['status'], 'competition': fr.competition(NS, parts)}
    for k in ('plain_keys_same', 'verdict_same'):
        if k in RS['settle'][str(i)]: out['before_' + k] = RS['settle'][str(i)][k]
    turn = free_turn(PHI, partners(PHI))
    out['free_turn'] = None if turn is None else len(turn) - 1
    # with a free turn the enumeration cannot end; it is still tried for 5 s, as a check of W2
    signal.signal(signal.SIGALRM, _al); signal.alarm(5 if turn is not None else 30)
    try:
        r = exact(PHI)
        if r is None: out['exact'] = 'beyond cap'
        else:
            out['exact'] = 'finite'; out['largest'] = max(r[0]); out['n_results'] = sum(r[1].values())
            t = three_orders(parts)
            if t is None: out['orders'] = 'beyond cap'
            else:
                res, fails = t
                sets = [set(x) for x in res]
                closed = [fr.closed(x) for x in res]
                out['orders'] = {'sets_same': sets[0] == sets[1] == sets[2],
                                 'verdict_same': closed[0] == closed[1] == closed[2], 'fails': fails}
    except Slow:
        out['exact'] = 'too slow'
    finally:
        signal.alarm(0)
    out['secs'] = round(time.time() - t0, 2)
    return out

def hand():
    lines = []; ok = True
    R = lambda s, h, *a: (s, (h,) + tuple(a))
    X, Y = 'X', 'Y'
    L = [R('+', 'b', X), R('-', 'b', X), R('+', 'g', X)]
    C1 = [[R('+', 'p', ('0',))], [R('-', 'p', X), R('+', 'p', ('s', X))]]
    F2 = [[R('-', 'p', X), R('+', 'q', ('s', X))], [R('-', 'q', Y), R('+', 'p', Y)]]
    K = [[R('-', 'p', X), R('+', 'q', X)], [R('-', 'q', ('a',)), R('+', 'p', ('b',))]]
    C3 = [[R('+', 'p', ('0',))], [R('-', 'p', X), R(None, 'out', X)]]
    for name, PHI, n in (('lone star', [L], 1), ('C1', C1, 1), ('two inert pieces', F2, 2)):
        t = free_turn(PHI, partners(PHI)); lines.append('W1: %s: free turn %s' % (name, t))
        if t is None or len(t) - 1 != n: ok = False
    for name, PHI, sz, res in (('failing loop', K, {1: 2, 2: 2, 3: 1}, {}),
                               ('C3', C3, {1: 2, 2: 1}, {canon_star([R(None, 'out', ('0',))]): 1})):
        t = free_turn(PHI, partners(PHI)); r = exact(PHI)
        lines.append('W1: %s: free turn %s; exact %s' % (name, t, r))
        if t is not None or r is None or r[0] != sz or r[1] != res: ok = False
    return lines, ok

def check_four():
    """Run with the argument four: the four cases of W4 against Eng's engine at seven and eight stars."""
    lines = []
    for i in (28, 128, 1007, 1145):
        ex, _ = three_orders(cases[i])
        for mv in (7, 8):
            e = fr.run3(NS, cases[i], mv)
            lines.append('case %d, engine at %d stars: same result sets as the exact run, per order %s; cut %s'
                         % (i, mv, [set(e[o][0]) == set(ex[o]) for o in range(3)], [e[o][1] for o in range(3)]))
    for l in lines: print(l)
    with open(os.path.join(HERE, 'results', 'whether_runs_end_four.txt'), 'w') as fh: fh.write('\n'.join(lines) + '\n')

if __name__ == '__main__' and sys.argv[1:] == ['four']:
    check_four()
elif __name__ == '__main__':
    out = []
    def line(s=''): out.append(s); print(s, flush=True)
    hl, hok = hand()
    for l in hl: line(l)
    idx = sorted(int(k) for k in RS['settle'])
    with mp.get_context('fork').Pool(4) as pool:
        res = list(pool.imap_unordered(work, idx))
    res.sort(key=lambda r: r['case'])
    with open(os.path.join(HERE, 'results', 'whether_runs_end.jsonl'), 'w') as f:
        for r in res: f.write(json.dumps(r) + '\n')
    ok = {1: hok, 2: True, 3: True, 4: True, 5: True}
    def fail(k, m): ok[k] = False; line('  FAIL W%d: %s' % (k, m))
    from collections import Counter
    for b in ('settled', 'not settled', 'too slow'):
        G = [r for r in res if r['before'] == b]
        c = Counter(('free turn' if r['free_turn'] is not None else 'no free turn', r['exact']) for r in G)
        line('%s (%d): %s' % (b, len(G), dict(sorted(c.items()))))
        line('   free turns by length: %s' % dict(sorted(Counter(r['free_turn'] for r in G
                                                              if r['free_turn'] is not None).items())))
    both = [r['case'] for r in res if r['free_turn'] is not None and r['exact'] == 'finite']
    line('W2: finite and with a free turn: %s' % both)
    if both: fail(2, 'both')
    ns_ = [r for r in res if r['before'] == 'not settled']
    if sum(r['free_turn'] is not None for r in ns_) < 250: fail(3, 'fewer than 250 free turns among the 297')
    ts = [r for r in res if r['before'] == 'too slow']
    if 2 * sum(r['free_turn'] is not None for r in ts) <= len(ts): fail(3, 'not most of the too slow')
    st = [r for r in res if r['before'] == 'settled']
    if not any(r['free_turn'] is not None for r in st): fail(4, 'no settled case with a free turn')
    mism = [r['case'] for r in st if isinstance(r.get('orders'), dict) and
            (r['orders']['sets_same'] != r['before_plain_keys_same'] or
             r['orders']['verdict_same'] != r['before_verdict_same'])]
    line('W4: settled and finite, exact verdicts differing from six stars: %s' % mism)
    if mism: fail(4, 'mismatch')
    fin = [r for r in res if isinstance(r.get('orders'), dict)]
    bad = [r['case'] for r in fin if (not r['orders']['sets_same'] and r['competition'] == 'none'
                                      and not r['orders']['fails'])
           or (not r['orders']['verdict_same'] and r['competition'] == 'none')]
    line('W5: finite cases run exactly in three orders: %d; breaking the rule: %s' % (len(fin), bad))
    line('    result sets differ in %d, closed results in %d'
         % (sum(not r['orders']['sets_same'] for r in fin), sum(not r['orders']['verdict_same'] for r in fin)))
    if bad: fail(5, 'rule')
    newly = [r for r in res if r['before'] != 'settled' and isinstance(r.get('orders'), dict)]
    line('finite among the not settled or too slow, now compared exactly: %d (largest correct diagram %s)'
         % (len(newly), Counter(r['largest'] for r in newly)))
    line()
    for k in range(1, 6): line('W%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
    with open(os.path.join(HERE, 'results', 'whether_runs_end.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "Whether a run ends", and
# section 3, "Run exactly".
# The 617 loop cases with a free turn have infinitely many correct diagrams. In Eng's reading a run's results
# are its correct saturated diagrams: are there finitely many of those?
# Exact form (Claude's):
#  - A closing turn: a chain from an occurrence of a star S back to another occurrence of S whose equations send
#    the variables of the last occurrence one to one onto those of the first (each occurrence's variables only
#    renamed). Then k turns closed into a cycle, the last occurrence identified with the first, are correct for
#    every k (all equations become renamings). If moreover no ray of these stars outside the turn has a
#    possible partner, every such cycle is saturated: infinitely many results, one cycle of each length kL.
#  - Otherwise the saturated diagrams are counted by size, exactly, up to a cap: correct diagrams built one
#    link at a time, failing ones dropped; saturated when no free ray has a possible partner.
# Predictions, written before the run (Eng's reading, neutral rays inert; sizes up to 8 stars, 30 s per case):
#  R1. The lone star [+b(X), -b(X), +g(X)] has a closing turn of one link; its correct saturated diagrams are one
#      closed cycle of each size 1 to 8. [-p(X), +p(s(X))] has a free turn but no closing turn (a cycle would need
#      X = s(...s(X))), and no correct saturated diagram at any size up to 8.
#  R2. Of the 617 loop cases of section 3 with a free turn, some have a closing turn with partnerless other rays,
#      and in each of those a correct saturated diagram occurs at every multiple of the turn's length up to 8.
#  R3. Some of the 617 have no correct saturated diagram larger than six stars up to 8 (their results may still
#      be finite), and some gain new ones at seven or eight without a closing turn.
# Writes results/saturated_results.jsonl and results/saturated_results.txt. About half an hour.
import os, json, signal, multiprocessing as mp, importlib.util
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('wre', os.path.join(HERE, 'whether_runs_end.py'))
wre = importlib.util.module_from_spec(spec); spec.loader.exec_module(wre)
unify, subst, ren, isvar, partners, vars_of = wre.unify, wre.subst, wre.ren, wre.isvar, wre.partners, wre.vars_of

def closing_turn(PHI, adj, Lmax=4):
    """Shortest closing turn (list of (star, entry, exit)), with every other ray of its stars partnerless."""
    for L in range(1, Lmax + 1):
        for S in range(len(PHI)):
            for a in range(len(PHI[S])):
                stack = [[(S, None, a)]]
                while stack:
                    w = stack.pop()
                    T, _, x = w[-1]
                    for (T2, y) in adj[(T, x)]:
                        if len(w) == L:
                            if T2 == S and y != a:
                                t = w + [(T2, y, None)]
                                if renames(PHI, t) and others_free(PHI, adj, t): return t
                        else:
                            for x2 in range(len(PHI[T2])):
                                if x2 != y: stack.append(w + [(T2, y, x2)])
    return None

def renames(PHI, w):
    s = {}
    for k in range(len(w) - 1):
        T, _, x = w[k]; T2, y, _ = w[k + 1]
        s = unify(ren(PHI[T][x][1], k), ren(PHI[T2][y][1], k + 1), s)
        if s is None: return False
    m = len(w) - 1
    v0, vm = set(), set()
    for _, t in PHI[w[0][0]]: vars_of(ren(t, 0), v0)
    for _, t in PHI[w[m][0]]: vars_of(ren(t, m), vm)
    img = [subst(v, s) for v in sorted(vm)]
    base = {subst(v, s) for v in v0}
    if not all(isvar(t) for t in img) or len(set(img)) != len(img) or set(img) != base: return False
    # the first occurrence's own variables must stay distinct too
    return len(base) == len(v0)

def others_free(PHI, adj, w):
    used = set()
    for k, (T, e, x) in enumerate(w[:-1]):
        if e is not None: used.add((k, e))
        used.add((k, x))
    used.add((0, w[-1][1]))
    for k, (T, _, _) in enumerate(w[:-1]):
        for j in range(len(PHI[T])):
            if (k, j) not in used and adj[(T, j)]: return False
    return True

def saturated_by_size(PHI, cap=8):
    """Correct saturated diagrams by size up to cap (the level-by-level build of whether_runs_end.exact)."""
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
    sat = {}; level = {}
    for i in range(len(PHI)): level.setdefault(code([i], {}), ([i], {}, {}))
    n = 1
    while level and n <= cap:
        work = list(level.values()); k = 0
        while k < len(work):
            verts, links, s = work[k]; k += 1
            fr = free(verts, links)
            for x in range(len(fr)):
                for y in range(x + 1, len(fr)):
                    (v, j), (v2, j2) = fr[x], fr[y]
                    if (verts[v2], j2) not in adj[(verts[v], j)]: continue
                    s2 = unify(ren(PHI[verts[v]][j][1], v), ren(PHI[verts[v2]][j2][1], v2), s)
                    if s2 is None: continue
                    l2 = dict(links); l2[(v, j)] = (v2, j2); l2[(v2, j2)] = (v, j)
                    c = code(verts, l2)
                    if c not in level: level[c] = (verts, l2, s2); work.append(level[c])
        sat[n] = sum(1 for verts, links, s in level.values()
                     if not any(adj[(verts[v], j)] for v, j in free(verts, links)))
        if n == cap: break
        nxt = {}
        for verts, links, s in level.values():
            for (v, j) in free(verts, links):
                for (i2, j2) in adj[(verts[v], j)]:
                    m = len(verts)
                    s2 = unify(ren(PHI[verts[v]][j][1], v), ren(PHI[i2][j2][1], m), s)
                    if s2 is None: continue
                    l2 = dict(links); l2[(v, j)] = (m, j2); l2[(m, j2)] = (v, j)
                    v2 = verts + [i2]; c = code(v2, l2)
                    if c not in nxt: nxt[c] = (v2, l2, s2)
        level = nxt; n += 1
    return sat

class Slow(Exception): pass
def _al(s, f): raise Slow()
def work(i):
    parts = wre.cases[i]; PHI = parts[0] + parts[1] + parts[2]
    out = {'case': i}
    t = closing_turn(PHI, partners(PHI)); out['closing'] = None if t is None else len(t) - 1
    signal.signal(signal.SIGALRM, _al); signal.alarm(30)
    try: out['sat'] = saturated_by_size(PHI)
    except Slow: out['sat'] = 'too slow'
    finally: signal.alarm(0)
    return out

if __name__ == '__main__':
    out = []; ok = {1: True, 2: True, 3: True}
    def line(s=''): out.append(s); print(s, flush=True)
    def fail(k, m): ok[k] = False; line('  FAIL R%d: %s' % (k, m))
    R = lambda s, h, *a: (s, (h,) + tuple(a))
    L = [R('+', 'b', 'X'), R('-', 'b', 'X'), R('+', 'g', 'X')]
    B = [R('-', 'p', 'X'), R('+', 'p', ('s', 'X'))]
    for name, PHI, want_t, want_s in (('lone star', [L], 1, {n: 1 for n in range(1, 9)}),
                                      ('counter step', [B], None, {n: 0 for n in range(1, 9)})):
        t = closing_turn(PHI, partners(PHI)); s = saturated_by_size(PHI)
        line('R1: %s: closing turn %s; saturated by size %s' % (name, t, s))
        if (None if t is None else len(t) - 1) != want_t or s != want_s: fail(1, name)
    rows = [json.loads(l) for l in open(os.path.join(HERE, 'results', 'whether_runs_end.jsonl'))]
    idx = [r['case'] for r in rows if r['free_turn'] is not None]
    line('loop cases with a free turn: %d' % len(idx))
    with mp.get_context('fork').Pool(4) as pool:
        res = list(pool.imap_unordered(work, idx))
    res.sort(key=lambda r: r['case'])
    with open(os.path.join(HERE, 'results', 'saturated_results.jsonl'), 'w') as f:
        for r in res: f.write(json.dumps(r) + '\n')
    fin = [r for r in res if r['sat'] != 'too slow']
    closing = [r for r in res if r['closing'] is not None]
    line('finished %d, too slow %d; with a closing turn %d (lengths %s)'
         % (len(fin), len(res) - len(fin), len(closing), dict(Counter(r['closing'] for r in closing))))
    bad = [r['case'] for r in closing if r['sat'] != 'too slow' and
           any(r['sat'].get(str(m), r['sat'].get(m, 0)) == 0 for m in range(r['closing'], 9, r['closing']))]
    line('R2: closing-turn cases missing a saturated diagram at a multiple of the turn length: %s' % bad)
    if not closing or bad: fail(2, 'see above')
    def g(r, n): return r['sat'].get(n, 0)
    quiet = [r for r in fin if r['closing'] is None and g(r, 7) == 0 and g(r, 8) == 0]
    late = [r for r in fin if r['closing'] is None and (g(r, 7) > 0 or g(r, 8) > 0)]
    none_at_all = [r for r in fin if not any(g(r, n) for n in range(1, 9))]
    line('R3: without a closing turn: none at seven or eight stars %d (none at any size up to 8: %d); new ones at '
         'seven or eight %d' % (len(quiet), len(none_at_all), len(late)))
    if not quiet or not late: fail(3, 'see counts')
    line()
    for k in (1, 2, 3): line('R%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
    with open(os.path.join(HERE, 'results', 'saturated_results.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "A condition that is both
# needed and enough" (the case left open: a ray of the first part with possible partners on both sides), and
# section 4, "A condition both needed and enough", "Staging by stars".
# Exact form (Claude's), Eng's reading, any staging (here by stars), loops, copies and competition allowed.
# Call a link of a diagram split when it joins a ray of the first part that has a possible partner in the first
# part to a ray the first stage cannot link. A piece of a correct saturated diagram is saturated in the first
# stage exactly when no link of the diagram leaving that piece is split. So, by the argument of StrandedRays
# with that clause added: the correct saturated diagrams all at once with no split link match one to one, up to
# the symmetries of the pieces, the correct saturated second-stage diagrams with no stranded ray; the staged run
# lacks the split ones and adds the stranded ones. The two runs make the same diagrams exactly when there is
# neither; their results agree, counted up to the symmetries of the pieces, exactly when the results of the
# split diagrams and those of the stranded diagrams are the same multiset.
# Predictions, written before the run (diagrams up to six stars once expanded, 60 s per run):
#  X1. The six hand-built cases of competition_handbuilt.py, each with its staging: the joint results without a
#      split link equal the staged results without a stranded ray, as sets and with multiplicities up to the
#      symmetries of the pieces. In the first case (S's +p meets A in the first part and B in the rest) exactly
#      one joint diagram has a split link, S with B, giving [out(X), res(X)], and none is stranded: 3 against 2.
#      The cases whose counts agreed before have neither a split nor a stranded diagram.
#  X2. The seed-2026 draw, staged by stars two ways (A and M first, then B; M and B first, then A), in every run
#      where some ray of the first part has possible partners in both parts: the joint results without a split
#      link equal the staged results without a stranded ray, as sets in every run that finishes, and with
#      multiplicities in every run where no piece has a symmetry, up to the symmetries of the pieces in the
#      others.
#  X3. In those runs, the results agree as multisets exactly when the split results and the stranded results are
#      the same multiset; at least one run has a split diagram.
# Writes results/split_links.jsonl and results/split_links.txt. Minutes.
import os, json, signal, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
sq = {'__file__': os.path.join(HERE, 'symmetric_quotient.py'), '__name__': 'lib'}
exec(open(sq['__file__']).read(), sq)
ns = sq['ns']; piece_group, enum_sym = sq['piece_group'], sq['enum_sym']
enum, multiset = ns['enum'], ns['multiset']
hb = {'__file__': os.path.join(HERE, 'competition_handbuilt.py'), '__name__': 'lib'}
exec(open(hb['__file__']).read(), hb)

def sub(m1, m2):
    out = dict(m1)
    for k, v in m2.items():
        out[k] = out.get(k, 0) - v
        if out[k] == 0: del out[k]
    return out

def run_stars(PHI, first, N=6):
    n = len(PHI); fset = set(first); rest = [i for i in range(n) if i not in fset]
    joint, adjJ = enum(PHI, [1] * n, N)
    joint = [d for d in joint if d['actual'] is not None]
    def split(d):
        for (a, ja), (b, jb) in d['edges']:
            for (u, ju), (w, _) in (((a, ja), (b, jb)), ((b, jb), (a, ja))):
                if d['verts'][u] in fset and d['verts'][w] not in fset and \
                        any(q[0] in fset for q in adjJ[(d['verts'][u], ju)]):
                    return True
        return False
    F = [PHI[i] for i in first]
    P, _ = enum(F, [1] * len(F), N)
    Pc = [p for p in P if p['actual'] is not None]
    gl = lambda s: (first[s[0]], s[1])
    Psi = [[r for _, r in p['actual']] for p in Pc] + [PHI[i] for i in rest]
    W = [p['size'] for p in Pc] + [1] * len(rest)
    origin = [[gl(s) for s, _ in p['actual']] for p in Pc] + [[(i, j) for j in range(len(PHI[i]))] for i in rest]
    def stranded(d): return any(adjJ[origin[k][j]] for (k, j), _ in d['actual'])
    St, _ = enum(Psi, W, N); St = [d for d in St if d['actual'] is not None]
    Jm, Sm = multiset(joint), multiset(St)
    Jk = multiset([d for d in joint if not split(d)]); Jx = multiset([d for d in joint if split(d)])
    Sk = multiset([d for d in St if not stranded(d)]); Sx = multiset([d for d in St if stranded(d)])
    G = [piece_group(F, p) for p in Pc] + [[tuple(range(len(PHI[i])))] for i in rest]
    sym = any(len(g) > 1 for g in G)
    out = dict(n_split=sum(Jx.values()), n_stranded=sum(Sx.values()), same=Jm == Sm,
               keep_sets=set(Jk) == set(Sk), keep_counts=Jk == Sk, symmetric=sym,
               cancel=Jx == Sx)
    if sym and Jk != Sk:
        heads = {r[1][0] for st in Psi for r in st}
        Ss = [d for d in enum_sym(Psi, W, N, G, heads) if d['actual'] is not None]
        Sks, Sxs = multiset([d for d in Ss if not stranded(d)]), multiset([d for d in Ss if stranded(d)])
        out['keep_counts_sym'] = Jk == Sks
        out['same_sym'] = Jm == multiset(Ss); out['cancel_sym'] = Jx == Sxs
    return out

def both_sides(PHI, first):
    m = ns['matchable']; fset = set(first)
    for i in first:
        for j, r in enumerate(PHI[i]):
            ps = [k for k, st in enumerate(PHI) for r2 in st if m(r, r2)]
            if any(k in fset for k in ps) and any(k not in fset for k in ps): return True
    return False

def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_draw.json')))
cases = [[[(r[0], tup(r[1])) for r in part[0]] for part in case] for case in draw['cases']]
STAGINGS = {'AM_then_B': [0, 1], 'MB_then_A': [1, 2]}
class Slow(Exception): pass
def _al(s, f): raise Slow()
def work(job):
    i, name = job
    signal.signal(signal.SIGALRM, _al); signal.alarm(60)
    try: r = run_stars(cases[i], STAGINGS[name])
    except Slow: r = 'too slow'
    finally: signal.alarm(0)
    return dict(case=i, staging=name, r=r)

if __name__ == '__main__':
    out = []; ok = {1: True, 2: True, 3: True}
    def line(s=''): out.append(s); print(s, flush=True)
    def fail(k, m): ok[k] = False; line('  FAIL X%d: %s' % (k, m))
    for k, (name, PHI, first) in enumerate(hb['CASES']):
        r = run_stars(PHI, first)
        line('X1: %s: %s' % (name, r))
        kept = r['keep_counts'] or r.get('keep_counts_sym', False)
        if not (r['keep_sets'] and kept): fail(1, name)
        if k == 0 and (r['n_split'] != 1 or r['n_stranded'] != 0): fail(1, 'first case counts')
        agree = r['same'] or r.get('same_sym', False)
        if agree and (r['n_split'] or r['n_stranded']): line('  note: counts agree with a split or stranded diagram')
    jobs = [(i, nm) for i in range(len(cases)) for nm, f in STAGINGS.items() if both_sides(cases[i], f)]
    line('runs with a first-part ray with partners on both sides: %d' % len(jobs))
    with mp.get_context('fork').Pool(4) as pool:
        res = list(pool.imap_unordered(work, jobs))
    res.sort(key=lambda r: (r['case'], r['staging']))
    with open(os.path.join(HERE, 'results', 'split_links.jsonl'), 'w') as f:
        for r in res: f.write(json.dumps(r) + '\n')
    fin = [r['r'] for r in res if r['r'] != 'too slow']
    line('finished %d, too slow %d' % (len(fin), len(res) - len(fin)))
    plain = [r for r in fin if not r['symmetric']]; symm = [r for r in fin if r['symmetric']]
    sets_ok = sum(r['keep_sets'] for r in fin)
    cnt_ok = sum(r['keep_counts'] for r in plain)
    sym_ok = sum(r['keep_counts'] or r.get('keep_counts_sym', False) for r in symm)
    line('X2: kept results equal as sets in %d of %d; with multiplicities in %d of %d without a piece symmetry; '
         'up to piece symmetries in %d of %d with one' % (sets_ok, len(fin), cnt_ok, len(plain), sym_ok, len(symm)))
    if sets_ok != len(fin) or cnt_ok != len(plain) or sym_ok != len(symm): fail(2, 'see counts')
    def same(r): return r['same'] if not r['symmetric'] or r['same'] else r.get('same_sym', False)
    def cancel(r): return r['cancel'] if not r['symmetric'] or r['keep_counts'] else r.get('cancel_sym', False)
    agree = [r for r in fin if same(r)]
    line('X3: runs with a split diagram %d, with a stranded diagram %d, with both %d; results agree in %d '
         '(neither split nor stranded in %d of them); agree exactly when split and stranded results match: %s'
         % (sum(r['n_split'] > 0 for r in fin), sum(r['n_stranded'] > 0 for r in fin),
            sum(r['n_split'] > 0 and r['n_stranded'] > 0 for r in fin), len(agree),
            sum(r['n_split'] == 0 and r['n_stranded'] == 0 for r in agree),
            all(same(r) == cancel(r) for r in fin)))
    if not all(same(r) == cancel(r) for r in fin) or not any(r['n_split'] for r in fin): fail(3, 'see counts')
    line()
    for k in (1, 2, 3): line('X%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
    with open(os.path.join(HERE, 'results', 'split_links.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "A condition that is both
# needed and enough", and section 4, "Staging by colours"; StellarExecution/StrandedRays.lean (cut_stranded_colours).
# Exact form (Claude's): staged by colours in Eng's reading, with loops and copies, with or without competition.
# Call a free ray of a second-stage diagram stranded when the ray it comes from has a partner all at once (in
# the map of possible links of the whole constellation). Putting the pieces back matches the correct saturated
# diagrams all at once one to one, up to isomorphism and the symmetries of the pieces, with the correct
# saturated second-stage diagrams that have no stranded ray, keeping size once expanded and results up to
# renaming (proved by hand, no condition used; since in Lean, StrandedRays.lean). So the staged run gives the joint results plus one for each
# correct saturated second-stage diagram with a stranded ray, and the two runs agree, counted up to the
# symmetries of the pieces, exactly when there is none. A lost or a vanished partner is how a ray gets
# stranded; (a) and (b) together leave no ray of any saturated second-stage diagram stranded.
# Predictions, written before the run (the seed-2026 draw as in colours_ab_run.py: q first then p, p first then
# q; expanded size up to 6; 60 s per run):
#  S1. In each of the runs where (a) or (b) fails (6 without competition, 91 with, as finished before), the
#      results of the correct saturated second-stage diagrams with no stranded ray equal the joint results as
#      sets; with multiplicities in every such run where no first-stage piece has a symmetry, and up to the
#      symmetries of the pieces in the others.
#  S2. Such a run gives the same multiset staged and all at once exactly when none of its correct saturated
#      second-stage diagrams has a stranded ray: the 28 that agreed before (all with competition) have none,
#      the 69 that differed have at least one.
#  S3. Control: in the 8 runs where (a) and (b) hold and the plain counts differ (each with a piece symmetry),
#      and in 50 other runs where (a) and (b) hold (drawn with random.Random(2026)), no correct saturated
#      second-stage diagram has a stranded ray.
#  S4. The late clash, A = [-q(Y), +p(Y)], M = [+q(f X), -q(a)], B = [-p(a)], q first: both second-stage
#      results, [+p(f X), -q(a)] and [-p(a)], have a stranded ray; no second-stage diagram is left, as the run
#      all at once gives nothing.
# Writes results/stranded_rays.jsonl and results/stranded_rays.txt. A few minutes.
import os, json, random, signal, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
sq = {'__file__': os.path.join(HERE, 'symmetric_quotient.py'), '__name__': 'lib'}
exec(open(sq['__file__']).read(), sq)
ns = sq['ns']; piece_group, enum_sym = sq['piece_group'], sq['enum_sym']
enum_c, multiset, head, m_all = ns['enum_c'], ns['multiset'], ns['head'], ns['m_all']

def stranded_run(PHI, C, D, N=6):
    n = len(PHI); CD = set(C) | set(D)
    joint, adjJ = enum_c(PHI, [1] * n, N, CD)
    P, _ = enum_c(PHI, [1] * n, N, set(C))
    Pc = [p for p in P if p['actual'] is not None]
    occ = {}
    for k, p in enumerate(Pc):
        for slot, ray in p['actual']: occ.setdefault(slot, []).append((k, ray))
    dl = [(s, s2) for s, ps in adjJ.items() for s2 in ps if head(PHI[s[0]][s[1]]) in D]
    a_ok = all(m_all(x, y) for s, s2 in dl for _, x in occ.get(s, []) for _, y in occ.get(s2, []))
    b_ok = all(any(m_all(x, y) for _, x in occ.get(s, []) for _, y in occ.get(s2, [])) for s, s2 in dl)
    Psi = [[r for _, r in p['actual']] for p in Pc]; W = [p['size'] for p in Pc]
    origin = [[s for s, _ in p['actual']] for p in Pc]
    def is_stranded(d): return any(adjJ[origin[k][j]] for (k, j), _ in d['actual'])
    St, _ = enum_c(Psi, W, N, set(D))
    St = [d for d in St if d['actual'] is not None]
    keep = [d for d in St if not is_stranded(d)]
    Jm, Sm, Km = multiset(joint), multiset(St), multiset(keep)
    G = [piece_group(PHI, p) for p in Pc]; sym = any(len(g) > 1 for g in G)
    out = dict(a=a_ok, b=b_ok, same_counts=Jm == Sm, stranded=len(St) - len(keep),
               keep_sets=set(Km) == set(Jm), keep_counts=Km == Jm, symmetric=sym)
    if sym and Km != Jm:
        Ss = [d for d in enum_sym(Psi, W, N, G, set(D)) if d['actual'] is not None]
        out['keep_counts_sym'] = multiset([d for d in Ss if not is_stranded(d)]) == Jm
    return out

def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_draw.json')))
cases = [[[(r[0], tup(r[1])) for r in part[0]] for part in case] for case in draw['cases']]
ORDERS = {'q_then_p': ({'q'}, {'p'}), 'p_then_q': ({'p'}, {'q'})}
class Slow(Exception): pass
def _al(s, f): raise Slow()
def work(job):
    i, name, group, before = job
    signal.signal(signal.SIGALRM, _al); signal.alarm(60)
    try:
        r = stranded_run(cases[i], *ORDERS[name])
    except Slow:
        r = 'too slow'
    finally:
        signal.alarm(0)
    return dict(case=i, order=name, group=group, before=before, now=r)

if __name__ == '__main__':
    out = []; ok = {k: True for k in range(1, 5)}
    def line(s=''): out.append(s); print(s, flush=True)
    def fail(k, m): ok[k] = False; line('  FAIL S%d: %s' % (k, m))
    jobs = []; holding = []
    for fn in ('colours_ab_results.jsonl', 'colours_ab_competition.jsonl'):
        for l in open(os.path.join(HERE, 'results', fn)):
            r = json.loads(l)
            for name in ORDERS:
                v = r[name]
                if v == 'too slow': continue
                if not (v['a'] and v['b']): jobs.append((r['case'], name, 'fails', v))
                elif not v['same_counts']: jobs.append((r['case'], name, 'symmetric', v))
                else: holding.append((r['case'], name, 'holding', v))
    jobs += random.Random(2026).sample(holding, 50)
    with mp.get_context('fork').Pool(4) as pool:
        res = list(pool.imap_unordered(work, jobs))
    with open(os.path.join(HERE, 'results', 'stranded_rays.jsonl'), 'w') as f:
        for r in sorted(res, key=lambda r: (r['group'], r['case'], r['order'])): f.write(json.dumps(r) + '\n')
    slow = [r for r in res if r['now'] == 'too slow']
    fin = [r for r in res if r['now'] != 'too slow']
    line('runs: %d (failing %d, symmetric %d, holding %d); too slow now: %d'
         % (len(res), sum(r['group'] == 'fails' for r in res), sum(r['group'] == 'symmetric' for r in res),
            sum(r['group'] == 'holding' for r in res), len(slow)))
    for r in fin:
        b, n = r['before'], r['now']
        if (n['a'], n['b'], n['same_counts']) != (b['a'], b['b'], b['same_counts']):
            line('  note: case %d %s differs from the earlier run: %s' % (r['case'], r['order'], n))
    F = [r for r in fin if r['group'] == 'fails']
    sets_ok = sum(r['now']['keep_sets'] for r in F)
    plain = [r for r in F if not r['now']['symmetric']]; symm = [r for r in F if r['now']['symmetric']]
    counts_ok = sum(r['now']['keep_counts'] for r in plain)
    sym_ok = sum(r['now']['keep_counts'] or r['now'].get('keep_counts_sym', False) for r in symm)
    line('S1: failing runs %d: kept results = joint as sets in %d; with multiplicities in %d of %d without a '
         'piece symmetry; up to piece symmetries in %d of %d with one' % (len(F), sets_ok, counts_ok, len(plain),
                                                                         sym_ok, len(symm)))
    if sets_ok != len(F) or counts_ok != len(plain) or sym_ok != len(symm): fail(1, 'see counts')
    agree = [r for r in F if r['now']['same_counts']]; differ = [r for r in F if not r['now']['same_counts']]
    line('S2: agree %d, of which with a stranded ray %d; differ %d, of which with none %d'
         % (len(agree), sum(r['now']['stranded'] > 0 for r in agree), len(differ),
            sum(r['now']['stranded'] == 0 for r in differ)))
    if len(agree) != 28 or len(differ) != 69 or any(r['now']['stranded'] for r in agree) \
            or any(r['now']['stranded'] == 0 for r in differ): fail(2, 'see counts')
    H = [r for r in fin if r['group'] in ('symmetric', 'holding')]
    line('S3: control runs %d (symmetric %d, holding %d): with a stranded ray %d'
         % (len(H), sum(r['group'] == 'symmetric' for r in H), sum(r['group'] == 'holding' for r in H),
            sum(r['now']['stranded'] > 0 for r in H)))
    if any(r['now']['stranded'] for r in H) or len(H) != 58: fail(3, 'see counts')
    A = [('-', ('q', 'Y')), ('+', ('p', 'Y'))]; M = [('+', ('q', ('f', 'X'))), ('-', ('q', ('a',)))]
    B = [('-', ('p', ('a',)))]
    r = stranded_run([A, M, B], {'q'}, {'p'})
    line('S4: late clash, q first: %s' % r)
    if r['stranded'] != 2 or not r['keep_counts'] or r['same_counts']: fail(4, 'late clash')
    line()
    for k in range(1, 5): line('S%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
    with open(os.path.join(HERE, 'results', 'stranded_rays.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

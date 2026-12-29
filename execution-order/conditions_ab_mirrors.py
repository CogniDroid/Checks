# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4, "Diagrams one to one,
# and multiplicities" (with mirrors).

# Conditions (a), (b) and multiplicities (expanded size up to 6) with mirrors: connecting neutral rays,
# which meet neutral rays with a common instance, the same ray in a copy of its own star included.
# Cases of the seed-2026 draw with no competition in that mode, both splits.
import os, json, signal, multiprocessing as mp
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ns = {'__file__': os.path.abspath('conditions_ab.py')}
exec(open('conditions_ab.py').read(), ns)
unify, ren = ns['unify'], ns['ren']
def matchable(r1, r2):
    if r1[0] is None and r2[0] is None:
        return unify(ren(r1[1], 'L'), ren(r2[1], 'R'), {}) is not None
    if r1[0] is None or r2[0] is None or r1[0] == r2[0]:
        return False
    return unify(ren(r1[1], 'L'), ren(r2[1], 'R'), {}) is not None
ns['matchable'] = matchable
def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open('results/fusion_rerun_draw.json'))
cases = [[[(r[0], tup(r[1])) for r in part[0]] for part in case] for case in draw['cases']]
K = json.load(open('results/fusion_rerun_kinds.json'))['kind_neutral']
idx = [i for i in range(1500) if K[i] == 'none']
class Slow(Exception): pass
def _al(s, f): raise Slow()
def work(i):
    signal.signal(signal.SIGALRM, _al)
    out = {'case': i, 'mirrors': sum(1 for st in cases[i] for r in st if matchable(r, r))}
    for name, first in (('AM_then_B', [0, 1]), ('A_then_MB', [1, 2])):
        signal.alarm(60)
        try:
            r = ns['check'](cases[i], first, N=6)
            out[name] = {'a': r['a'], 'b': r['b'], 'same_counts': r['joint'] == r['staged'],
                         'same_sets': set(r['joint']) == set(r['staged'])}
        except Slow:
            out[name] = 'too slow'
        finally:
            signal.alarm(0)
    return out
if __name__ == '__main__':
    path = 'results/conditions_ab_mirrors.jsonl'
    open(path, 'w').close()
    print(len(idx), 'cases', flush=True)
    with mp.Pool(4) as pool, open(path, 'a') as f:
        for k, res in enumerate(pool.imap_unordered(work, idx), 1):
            f.write(json.dumps(res) + '\n'); f.flush()
            if k % 100 == 0: print(k, 'done', flush=True)
    print('finished', flush=True)

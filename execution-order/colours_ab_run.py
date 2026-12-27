# Refers to: Self-Duality and Half-Duality, section 21, "The core, proved" ("Not covered: staging by colours").
# Staging by colours on every case of the seed-2026 draw (results/fusion_rerun_draw.json): q first then p,
# and p first then q, against all at once; neutral rays inert; expanded size up to 6; 60 s per run.
# Writes results/colours_ab_results.jsonl.
import os, sys, json, signal, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'colours_ab.py')}
exec(open(ns['__file__']).read(), ns)
def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_draw.json')))
cases = [[[(r[0], tup(r[1])) for r in part[0]] for part in case] for case in draw['cases']]
K = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_kinds.json')))['kind_inert']
class Slow(Exception): pass
def _al(s, f): raise Slow()
def work(i):
    signal.signal(signal.SIGALRM, _al)
    out = {'case': i, 'kind': K[i]}
    for name, C, D in (('q_then_p', {'q'}, {'p'}), ('p_then_q', {'p'}, {'q'})):
        signal.alarm(60)
        try:
            r = ns['check_colours'](cases[i], C, D, N=6)
            out[name] = {'a': r['a'], 'b': r['b'], 'failed_C': r['failed_C'],
                         'same_counts': r['joint'] == r['staged'], 'same_sets': set(r['joint']) == set(r['staged']),
                         'joint_empty': not r['joint']}
        except Slow:
            out[name] = 'too slow'
        finally:
            signal.alarm(0)
    return out
if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'none'
    idx = [i for i in range(1500) if (K[i] == 'none') == (which == 'none')]
    path = os.path.join(HERE, 'results', 'colours_ab_results.jsonl' if which == 'none' else 'colours_ab_competition.jsonl')
    open(path, 'w').close()
    print(len(idx), 'cases', flush=True)
    with mp.get_context('fork').Pool(4) as pool, open(path, 'a') as f:
        for k, res in enumerate(pool.imap_unordered(work, idx), 1):
            f.write(json.dumps(res) + '\n'); f.flush()
            if k % 100 == 0: print(k, 'done', flush=True)
    print('finished', flush=True)

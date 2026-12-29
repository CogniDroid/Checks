# Refers to: Before and Together: Execution Order in Stellar Resolution, section 5, "Tested on the random
# draw" (trees only).
# Girard's reading (girard_reading.py) on every case of the seed-2026 draw, q first and p first, against all at
# once; 60 s per run. Writes results/girard_reading_results.jsonl with, per case and order: Girard-admissible,
# same set, same multiset. Eng's reading on the same cases is in colours_ab_results.jsonl and
# colours_ab_competition.jsonl.
import os, json, signal, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'girard_reading.py'), '__name__': 'lib'}
exec(open(ns['__file__']).read(), ns)
def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_draw.json')))
cases = [[[(r[0], tup(r[1])) for r in part[0]] for part in case] for case in draw['cases']]
class Slow(Exception): pass
def _al(s, f): raise Slow()
def work(i):
    signal.signal(signal.SIGALRM, _al)
    PHI = cases[i]; out = {'case': i, 'admissible': ns['admissible'](PHI)}
    for name, C, D in (('q_then_p', {'q'}, {'p'}), ('p_then_q', {'p'}, {'q'})):
        signal.alarm(60)
        try:
            J, S = ns['girard_runs'](PHI, C, D)
            out[name] = {'same_sets': set(J) == set(S), 'same_counts': J == S, 'joint_empty': not J}
        except Slow:
            out[name] = 'too slow'
        finally:
            signal.alarm(0)
    return out
if __name__ == '__main__':
    path = os.path.join(HERE, 'results', 'girard_reading_results.jsonl'); open(path, 'w').close()
    with mp.get_context('fork').Pool(4) as pool, open(path, 'a') as f:
        for res in pool.imap_unordered(work, range(len(cases))):
            f.write(json.dumps(res) + '\n'); f.flush()
    print('finished')

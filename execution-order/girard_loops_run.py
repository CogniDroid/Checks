# Refers to: Before and Together: Execution Order in Stellar Resolution, section 5, "Tested on the random
# draw" (loops and copies allowed); StellarExecution/GirardReading.lean (cut_complete).
# Girard's completeness with loops allowed (girard_loops.py) on every case of the seed-2026 draw, q first and
# p first, against all at once; 60 s per case for both orders together. Writes
# results/girard_loops_results.jsonl with, per case: Girard-admissible, the number of complete joint diagrams
# and of those with a cycle, and per order: same set, same multiset, same multiset up to piece symmetries
# (computed only where the plain multisets differ), the largest piece symmetry group.
import os, json, signal, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
lib = {'__file__': os.path.join(HERE, 'girard_loops.py'), '__name__': 'lib'}
exec(open(lib['__file__']).read(), lib)
gr = {'__file__': os.path.join(HERE, 'girard_reading.py'), '__name__': 'lib'}
exec(open(gr['__file__']).read(), gr)
def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_draw.json')))
cases = [[[(r[0], tup(r[1])) for r in part[0]] for part in case] for case in draw['cases']]
class Slow(Exception): pass
def _al(s, f): raise Slow()
def work(i):
    signal.signal(signal.SIGALRM, _al)
    PHI = cases[i]; out = {'case': i, 'admissible': gr['admissible'](PHI)}
    signal.alarm(60)
    try:
        Jd = lib['run_joint'](PHI, {'p', 'q'})
        J = lib['multiset'](Jd)
        out['joint_diagrams'] = len(Jd); out['joint_cyclic'] = sum(lib['cyclic'](d) for d in Jd)
        out['joint_empty'] = not J
        for name, C, D in (('q_then_p', {'q'}, {'p'}), ('p_then_q', {'p'}, {'q'})):
            plain, G, P, (Psi, W) = lib['run_staged'](PHI, C, D)
            r = {'same_sets': set(J) == set(plain), 'same_counts': J == plain,
                 'max_group': max((len(g) for g in G), default=1)}
            if not r['same_counts']:
                r['same_up_to_sym'] = J == lib['up_to_sym'](Psi, W, G, D)
            out[name] = r
    except Slow:
        out['too_slow'] = True
    finally:
        signal.alarm(0)
    return out
if __name__ == '__main__':
    path = os.path.join(HERE, 'results', 'girard_loops_results.jsonl'); open(path, 'w').close()
    with mp.get_context('fork').Pool(4) as pool, open(path, 'a') as f:
        for res in pool.imap_unordered(work, range(len(cases))):
            f.write(json.dumps(res) + '\n'); f.flush()
    print('finished')

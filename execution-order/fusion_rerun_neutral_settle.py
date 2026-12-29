# Refers to: Before and Together: Execution Order in Stellar Resolution, section 3 (the fusion-order tables,
# neutral rays connecting).

# Settle the connecting-neutral cases that grew at four stars (same draw, seed 2026; same settle as the inert run: 4, 5, 6 stars, 60 s limit).
import os, sys, json, multiprocessing as mp, importlib.util
os.chdir(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('fusion_rerun', 'fusion_rerun.py')
fr = importlib.util.module_from_spec(spec); spec.loader.exec_module(fr)
def tup(t): return t if isinstance(t, str) else tuple(tup(a) for a in t)
draw = json.load(open('results/fusion_rerun_draw.json'))
cases = [[[[(r[0], tup(r[1])) for r in st] for st in part] for part in case] for case in draw['cases']]
R = json.load(open('results/fusion_rerun_results.json'))
idx = [i for i in range(1500) if R['neutral4'][i]['status'] == 'grows']
out_path = 'results/fusion_rerun_neutral_settle.jsonl'
done = set()
if os.path.exists(out_path):
    done = {json.loads(l)['case'] for l in open(out_path) if l.strip()}
todo = [i for i in idx if i not in done]
def work(i):
    res = fr.settle((cases[i], True, draw['limit_s']))
    res['case'] = i
    return res
if __name__ == '__main__':
    print(len(idx), 'cases,', len(todo), 'to do', flush=True)
    with mp.Pool(4) as pool, open(out_path, 'a') as f:
        for k, res in enumerate(pool.imap_unordered(work, todo), 1):
            f.write(json.dumps(res) + '\n'); f.flush()
            if k % 50 == 0: print(k, 'done', flush=True)
    print('finished', flush=True)

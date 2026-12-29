# Refers to: Before and Together: Execution Order in Stellar Resolution, section 3 (the fusion-order
# tables).
# Draw 1500 three-part cases (seed 2026, neutral share 0.2) and judge them with Eng's execution:
# all at once, (A+M) then B, A then (M+B); neutral rays inert, then connecting; loop cases settled
# at 4, 5 and 6 stars (60 s limit per case). Writes results/fusion_rerun_draw.json and
# results/fusion_rerun_results.json. About an hour with 4 processes (needs fork: Linux or macOS).
import os
import sys, importlib, json, random, time, collections, multiprocessing as mp
def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import fusion_rerun as fr; importlib.reload(fr)
    SEED, PN, LIMIT = 2026, 0.2, 60
    rng = random.Random(SEED)
    cases = [fr.gen_case(rng, PN) for _ in range(1500)]
    json.dump({'seed': SEED, 'p_neutral': PN, 'limit_s': LIMIT, 'cases': cases}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'fusion_rerun_draw.json'), 'w'))
    t0 = time.time()
    R = {'inert4': [None]*1500, 'settle': {}, 'neutral4': [None]*1500}
    def save():
        json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'fusion_rerun_results.json'), 'w'))
    with mp.get_context('fork').Pool(4) as pool:
        R['inert4'] = pool.map(fr.judge4, [(c, False, LIMIT) for c in cases], chunksize=4); save()
        print('inert at four stars done', round(time.time()-t0), 's', collections.Counter(o['status'] for o in R['inert4']))
        R['neutral4'] = pool.map(fr.judge4, [(c, True, LIMIT) for c in cases], chunksize=4); save()
        print('neutral at four stars done', round(time.time()-t0), 's', collections.Counter(o['status'] for o in R['neutral4']))
        grow = [i for i, o in enumerate(R['inert4']) if o['status'] == 'grows']
        for n, (i, o) in enumerate(zip(grow, pool.imap(fr.settle, [(cases[i], False, LIMIT) for i in grow], chunksize=1))):
            R['settle'][str(i)] = o
            if n % 50 == 49:
                save(); print('settled', n+1, 'of', len(grow), round(time.time()-t0), 's', flush=True)
    save()
    print('all done', round(time.time()-t0), 's', collections.Counter(o['status'] for o in R['settle'].values()))
if __name__ == '__main__':
    main()

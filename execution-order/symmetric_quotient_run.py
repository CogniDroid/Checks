# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4, "Diagrams one to one,
# and multiplicities" (multiplicities up to the symmetries of the pieces, on the seed-2026 draw).
# Runs symmetric_quotient.random_case on all 1,500 cases (4 processes, 60 s per staging), writes
# results/symmetric_quotient_results.jsonl; about 72 minutes. Tables: symmetric_quotient_tables.py.

import os, sys, json, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {"__file__": os.path.join(HERE, "symmetric_quotient.py"), "__name__": "lib"}
exec(open(ns["__file__"]).read(), ns)
draw = json.load(open(os.path.join(HERE, "results", "fusion_rerun_draw.json")))
cases = [[[(r[0], ns["tup"](r[1])) for r in part[0]] for part in case] for case in draw["cases"]]
def work(i): return ns["random_case"](i, cases[i])
if __name__ == "__main__":
    path = os.path.join(HERE, "results", "symmetric_quotient_results.jsonl")
    open(path, "w").close()
    with mp.get_context("fork").Pool(4) as pool, open(path, "a") as f:
        for k, res in enumerate(pool.imap_unordered(work, range(1500)), 1):
            f.write(json.dumps(res) + "\n"); f.flush()
            if k % 250 == 0: print(k, flush=True)
    print("finished", flush=True)

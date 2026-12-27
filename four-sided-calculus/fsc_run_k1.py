# Refers to: Four-Sided Calculus: First Draft, section 8 (crossings and cut).
# Derivable sequents up to four atoms, base and with one crossing (k = 1), then every cut between
# them checked for elimination (Four-Sided Calculus, section 8). The first stage takes about
# 13 minutes; the cut stage has never been run to the end (stopped after an hour, 27 Dec 2026).

import os, sys, time, json
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fsc
from collections import defaultdict
t0 = time.time()
FS = fsc.formulas_upto(4); SQ = fsc.sequents(FS, 4)
base = fsc.make_prover((), cache=50000)
c1 = fsc.make_prover((1,), B=7, H=12, cache=50000)
D0 = set(); D1 = []
for i, S in enumerate(SQ):
    if base(S): D0.add(S)
    if c1(S): D1.append(S)
    if i % 5000 == 0: base.clear(); c1.clear()
c1.clear()
json.dump((sorted(D0), D1), open(os.path.join(OUT, "derivable_k1.json"), "w"))
newtr = [S for S in D1 if S not in D0]
frag = [S for S in newtr if all(s % 2 == 0 for f in S for (_, s) in fsc.leaves(f))]
print("base:", len(D0), "k=1:", len(D1), "new beyond translation:", len(newtr), "in MLL fragment:", len(frag), round(time.time()-t0), "s", flush=True)

byf = defaultdict(list)
for S in D1:
    for f in set(S): byf[f].append(S)
cbig = fsc.make_prover((1,), B=9, H=16, cache=100000)
seen = {}; fails = []; tested = 0
for S1 in D1:
    for A in set(S1):
        A2 = fsc.shift(A, 2)
        r1 = list(S1); r1.remove(A)
        for S2 in byf.get(A2, ()):
            r2 = list(S2); r2.remove(A2)
            if not r1 + r2: continue
            C = fsc.key(r1 + r2)
            if fsc.ssize(C) > 4: continue
            tested += 1
            if C not in seen:
                if len(seen) % 2000 == 0: cbig.clear()
                seen[C] = cbig(C)
            if not seen[C]: fails.append((S1, A, S2, C))
print("cuts tested:", tested, "distinct conclusions:", len(seen), "not eliminable:", len(fails), round(time.time()-t0), "s", flush=True)
fails.sort(key=lambda x: (fsc.ssize(x[3]), len(str(x))))
json.dump(fails, open(os.path.join(OUT, "cutfails_k1.json"), "w"))
for f in fails[:4]: print(f)

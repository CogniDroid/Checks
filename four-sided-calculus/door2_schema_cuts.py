# Refers to: Four-Sided Calculus: First Draft, section 8 (schema families and cut).
# Schema families and cut (Four-Sided Calculus, section 8): for each unbalanced link kind with
# min_half >= 2 (results/gap1_unbalanced_links.csv), is the opened instance derivable?
import os, ast, csv
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'results')
exec(open(os.path.join(HERE, 'fourside.py')).read())
p = lambda s: lit(0, s); q = lambda s: lit(1, s)
SH = fusion_closure((0, 0, 1, 3), 10)
A = node(0, p(0), q(0))           # p ⊗ q
S = [rot(A,0), rot(A,0), rot(A,1), rot(A,3)]
R = [node(1,p(0),q(0)), rot(A,0), rot(A,1), rot(A,3)]
R1 = [rot(A,0), rot(A,0), rot(A,1), p(3), q(3)]
D2 = [node(0,p(2),q(2)), p(3), p(1), q(3), q(1), rot(A,2)]
R2 = [node(0,p(2),q(2)), p(3), p(1), q(3), q(1), rot(A,0), rot(A,1), rot(A,3)]
ul = pd.read_csv(os.path.join(OUT, 'gap1_unbalanced_links.csv'))
rows = []
for _, r in ul[ul['min_half'] >= 2].iterrows():
    T = tuple(ast.literal_eval(r['type']))
    shapes = fusion_closure(T, len(T))
    best = None
    for c in range(4):
        ta = [t for t in T if (c + t) % 4 < 2]; to = [t for t in T if (c + t) % 4 >= 2]
        if ta and to and (best is None or len(ta) > len(best[1])): best = (c, ta, to)
    c, ta, to = best
    A = node(c, p(0), q(0))
    O = [rot(A, t) for t in ta] + [p(t) for t in to] + [q(t) for t in to]
    res = {f"{m}{'+Mix' if x else ''}": System(shapes, mode=m, mix=x).derivable(O)
           for m in ('plain', 'tc') for x in (False, True)}
    base_sys = System(shapes)
    prem = base_sys.derivable([rot(A, t) for t in T]) and all(base_sys.derivable([p(t), q(t), rot(A, t + 2)]) for t in to)
    rows.append((T, SYM[c], len(ta), len(to), prem, res))
for T, cs, na, no, prem, res in rows:
    print(T, f"{cs}: and {na}, or {no}; premises derivable {prem}; opened derivable in any system: {any(res.values())}")
print("all premises derivable:", all(r[4] for r in rows), "| any opened instance derivable:", any(any(r[5].values()) for r in rows))
# recheck the {0,0,1,3} cases with the new prune
sys4 = {(m, x): System(SH, mode=m, mix=x) for m in ('plain','tc') for x in (False, True)}
for name, G in [("R", R), ("R1", R1), ("R2", R2), ("S", S), ("D2", D2)]:
    print(name, {f"{m}{'+Mix' if x else ''}": s.derivable(G) for (m, x), s in sys4.items()})

four = fusion_closure((0, 1, 2, 3), 8)
A = node(0, p(0), q(0))
O4 = [rot(A, 0), rot(A, 1), p(2), q(2), p(3), q(3)]
print("four-side family, opened instance", showseq(O4), "->", System(four).derivable(O4), "| with tc:", System(four, mode='tc').derivable(O4))
# and the full instance of the four-side family on p⊗q is derivable from atomic ones (no compound axiom needed)
only_atomic = System(four, extra=None)
print("four-side instance on p⊗q derivable:", System(four).derivable([rot(A, t) for t in (0, 1, 2, 3)]))

import csv
with open(os.path.join(OUT, 'door2_schema_cut_tests.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['type', 'connective', 'and_part', 'or_part', 'premises_derivable', 'opened_instance', 'plain', 'plain_mix', 'tc', 'tc_mix'])
    for T, cs, na, no, prem, res in rows:
        A_ = None
        w.writerow([str(T), cs, na, no, prem, '', res['plain'], res['plain+Mix'], res['tc'], res['tc+Mix']])
    for name, G in [("R: swap ⊗/⊙ via identity", R), ("R1: open the 'or' member", R1), ("R2: cut against D2", R2)]:
        r_ = {f"{m}{'+Mix' if x else ''}": s.derivable(G) for (m, x), s in sys4.items()}
        w.writerow(['(0, 0, 1, 3)', '⊗', '', '', True, name + ' ' + showseq(G), r_['plain'], r_['plain+Mix'], r_['tc'], r_['tc+Mix']])
print(open(os.path.join(OUT, 'door2_schema_cut_tests.csv')).read()[:600])

# Refers to: A Cycle and a Direction: Cyclic Linear Logic with Arrows, section 7, "τ as a rule" and "Not a move round the ring".

# tau as a rule: checks run 21 Dec 2026. Loads tiles.py from this folder.
# This search does not test the condition of the directed par. With the map (A) it gives the counts of
# the section: tau C@0, C@2 for all 356 formulas and on no other side, none without the tie, the second
# step on side 3 only, no move round the ring. With the mirror (M) it gives 50 formulas both ways: that is
# the earlier count the section corrects; with the condition tested only the 8 built from one connective
# keep one direction. Results: results/tau_rule.txt.
import itertools, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tiles.py')).read())
def tpow(G,k):
    for _ in range(k): G=tau(G)
    return G
def run_tau_checks():
    F = [f for n in (1,2,3) for f in linear_formulas(n)]
    sigmas = [dict(zip('TDPQ',b)) for b in itertools.product((0,1),repeat=4)]
    tabs = {('A' if derive_table(s)==TABLE else 'M'): derive_table(s) for s in sigmas if squares_to_negation(s)}
    out = {}
    for name,tab in sorted(tabs.items()):
        for tn,ties in (('tie',OUTWARD),('none',NOTIES)):
            pr = make(tab, True, ties)
            for k in (1,2,3):
                out[(name,tn,'tau^%d'%k)] = {(s,t): sum(pr([(tpow(C,k),s),(C,t)]) for C in F) for s in range(4) for t in range(4)}
            out[(name,tn,'second step')] = {s: sum(pr([(tau(tau(C)),s),(tau(C),(s+2)%4)]) for C in F) for s in range(4)}
            out[(name,tn,'tauC@s ~ C@s+1')] = {s: sum(pr([(tau(C),s),(C,(s+3)%4)]) and pr([(C,(s+1)%4),(tau(C),(s+2)%4)]) for C in F) for s in range(4)}
    return out

if __name__ == '__main__':
    for k, v in sorted(run_tau_checks().items()):
        print(k, v)

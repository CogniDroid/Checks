# Refers to: not yet tied to a place; probably A Cycle and a Direction: Cyclic Linear Logic with Arrows, section 7 (τ as a rule).

# tau as a rule: checks run 21 Dec 2026 (load tiles.py first)
import itertools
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

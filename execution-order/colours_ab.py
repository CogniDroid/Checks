# Refers to: Self-Duality and Half-Duality, section 21, "The core, proved" ("Not covered: staging by
# colours"); Eng, Exegesis, Theorem 64.10.
# Staging by colours: Ex_C first (links only between rays whose colour is in C), then Ex_D on the
# result stars, against Ex_{C u D} all at once; results compared with multiplicities, each diagram
# counted by its size once expanded (cut at N), as for staging by stars (conditions_ab.py).
# Colour forms of the two conditions:
#  (a) no lost partner: every D-link of the joint dependency graph survives the first stage: for any two
#      correct C-diagrams holding the two ends of the link as free rays, the actualised rays still match;
#  (b) no vanished partner: for every D-link of the joint graph, some correct C-diagram holds one end
#      and some correct C-diagram holds the other, with actualised rays that still match.
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'conditions_ab.py')).read())
def head(r): return r[1][0]
def enum_c(PHI, weights, maxw, colours):
    """enum of conditions_ab.py with links only between rays whose colour (head symbol) is in colours."""
    global matchable
    m0 = matchable
    matchable = lambda r1, r2: head(r1) in colours and head(r2) in colours and m0(r1, r2)
    try: return enum(PHI, weights, maxw)
    finally: matchable = m0
def m_all(r1, r2): return matchable(r1, r2)
def check_colours(PHI, C, D, N=6):
    n = len(PHI); CD = set(C) | set(D)
    joint, adjJ = enum_c(PHI, [1] * n, N, CD)
    P, _ = enum_c(PHI, [1] * n, N, set(C))
    Pc = [p for p in P if p['actual'] is not None]
    # occurrences of each original slot as a free ray of a correct C-diagram, with its actualised ray
    occ = {}
    for k, p in enumerate(Pc):
        for slot, ray in p['actual']: occ.setdefault(slot, []).append((k, ray))
    dlinks = [(s, s2) for s, ps in adjJ.items() for s2 in ps if head(PHI[s[0]][s[1]]) in D]
    a_ok = all(m_all(r, r2) for s, s2 in dlinks for _, r in occ.get(s, []) for _, r2 in occ.get(s2, []))
    b_ok = all(any(m_all(r, r2) for _, r in occ.get(s, []) for _, r2 in occ.get(s2, [])) for s, s2 in dlinks)
    Psi = [[r for _, r in p['actual']] for p in Pc]; W = [p['size'] for p in Pc]
    staged, _ = enum_c(Psi, W, N, set(D))
    J, St = multiset(joint), multiset(staged)
    return dict(a=a_ok, b=b_ok, joint=J, staged=St, failed_C=sum(p['actual'] is None for p in P))

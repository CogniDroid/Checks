# Refers to: Self-Duality and Half-Duality, section 12, "Small models of the four roles" ("Two participants");
# section 12, "Contract and choice across the ring" (the mapping of contract and choice onto this model).
# Two participants share four states of clay. A participant groups them into at most three groups with one
# perfect example per group; its turn sends each state to its group's example (an idempotent map; groups unnamed).
# One joint round: the other participant moves the clay, then this one takes it back to an example, J = P(Q(x)).
# Settles: no start runs into a cycle longer than one. Rebuilt from the text; the text's counts (48 of 15,376
# pairs, 124 participants) name the groups, this rebuild does not (40 participants).
import itertools
S = range(4)
parts = [f for f in itertools.product(S, repeat=4) if all(f[f[x]] == f[x] for x in S) and len(set(f)) <= 3]
def comp(P, Q): return tuple(P[Q[x]] for x in S)
def settles(J):
    for x in S:
        seen, y = [], x
        while y not in seen:
            seen.append(y); y = J[y]
        if len(seen) - seen.index(y) > 1: return False
    return True
def grouping(P): return frozenset(frozenset(x for x in S if P[x] == e) for e in set(P))
def returns_through(P, Q): return all(P[Q[e]] == e for e in set(P))
if __name__ == '__main__':
    non = [(P, Q) for P in parts for Q in parts if not settles(comp(P, Q))]
    setl = [(P, Q) for P in parts for Q in parts if settles(comp(P, Q))]
    print('participants:', len(parts), '| ordered pairs:', len(parts) ** 2, '| never settle:', len(non))
    print('never settles is symmetric in the two participants:', all(not settles(comp(Q, P)) for P, Q in non))
    print('in every non-settling pair the groupings differ:', all(grouping(P) != grouping(Q) for P, Q in non))
    print('in every non-settling pair neither perfect form returns exactly through the other:',
          all(not returns_through(P, Q) and not returns_through(Q, P) for P, Q in non))
    print('settling pairs:', len(setl), '| both return exactly:',
          sum(returns_through(P, Q) and returns_through(Q, P) for P, Q in setl), '| at least one:',
          sum(returns_through(P, Q) or returns_through(Q, P) for P, Q in setl))
    print('example {a,b}->a, {c,d}->c against {a,d}->d, {b,c}->b, round on a..d:', comp((0, 0, 2, 2), (3, 1, 1, 3)))

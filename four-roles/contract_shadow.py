# Refers to: Self-Duality and Half-Duality, section 12, "Contract and choice across the ring" (contract as a shadow
# cast, choice as the local moves inside it), on the two-participant clay model of "Small models of the four roles".
# A contract is a grouping of the four clay states (a shadow: which group, not which state). A choice is a move that
# keeps every state in its own group. The original participants are the choices that send each group to one
# example. For every ordered pair of contracts: does every choice pair settle, none, or does it depend on the choice?
# Free local moves on both sides reach exactly one block of the join of the two shadows: that holds by the definition
# of the join (standard), so it is not checked here; the script only counts the pairs whose join is one block.
# Run as an exploration, with no prediction stated beforehand.
import itertools, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
lib = {'__name__': 'lib'}
exec(open(os.path.join(HERE, 'two_participants.py')).read(), lib)
S, parts, comp, settles = lib['S'], lib['parts'], lib['comp'], lib['settles']
def blocks_of(P): return frozenset(frozenset(x for x in S if P[x] == e) for e in set(P))
groupings = sorted({blocks_of(P) for P in parts}, key=lambda g: (len(g), sorted(sorted(b) for b in g)))
def gid(g, x): return next(i for i, b in enumerate(sorted(g, key=sorted)) if x in b)
def local_moves(g): return [f for f in itertools.product(S, repeat=4) if all(gid(g, f[x]) == gid(g, x) for x in S)]
def examples(g): return [P for P in parts if blocks_of(P) == g]
def reach(g1, g2, x):
    seen, todo = {x}, [x]
    while todo:
        y = todo.pop()
        for z in S:
            if (gid(g1, z) == gid(g1, y) or gid(g2, z) == gid(g2, y)) and z not in seen:
                seen.add(z); todo.append(z)
    return frozenset(seen)
def show(g): return '|'.join(sorted(''.join('abcd'[x] for x in sorted(b)) for b in g))
def kind(outcomes): return 'always' if outcomes == {True} else 'never' if outcomes == {False} else 'depends on the choice'
if __name__ == '__main__':
    ex, al, dep = Counter(), Counter(), []
    for g1 in groupings:
        for g2 in groupings:
            k = kind({settles(comp(P, Q)) for P in examples(g1) for Q in examples(g2)}); ex[k] += 1
            if k == 'depends on the choice': dep.append((g1, g2))
            al[kind({settles(comp(P, Q)) for P in local_moves(g1) for Q in local_moves(g2)})] += 1
    print('contracts (groupings with at most 3 groups):', len(groupings), '| ordered pairs:', len(groupings) ** 2)
    print('choices = one example per group:', dict(ex))
    print('choices = all local moves (doing nothing and swapping inside a group included, so trivial):', dict(al))
    for g1, g2 in dep:
        print('  depends:', show(g1), 'against', show(g2), '| settling example choices:',
              sum(settles(comp(P, Q)) for P in examples(g1) for Q in examples(g2)), 'of', len(examples(g1)) * len(examples(g2)))
    twotwo = [g for g in groupings if sorted(len(b) for b in g) == [2, 2]]
    print('the pairs where the choice decides are exactly the ordered pairs of two different 2+2 groupings:',
          set(dep) == {(a, b) for a in twotwo for b in twotwo if a != b})
    one = sum(len({reach(g1, g2, x) for x in S}) == 1 for g1 in groupings for g2 in groupings)
    print('pairs of contracts whose join is one block (free moves can reach every state):', one)

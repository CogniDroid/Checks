# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4, "Diagrams one to one,
# and multiplicities" (whether the diagrams of the two runs match one to one, so that multiplicities agree).
# Symmetric pieces. S = [+c(X), -c(X), +p(X)]: its copies close into c-cycles of any length (a
# first-stage piece with a rotation symmetry); each copy has a free +p(X). B = [-p(Y), +b(Y), -b(Y)]:
# each B meets one S by p, and the B copies close b-cycles among themselves. No competition: every
# ray position has exactly one possible partner (its own star's copies counting).
# Prediction by hand, counting diagrams up to isomorphism, n copies of S and n of B (size 2n):
#   all at once: pairs (c-permutation, b-permutation) up to joint relabelling, connected:
#                1, 3, 7 for n = 1, 2, 3 (transitive actions of a free group on two letters),
#                so 11 up to six stars;
#   staged:      each c-cycle is one result star whose rays come in a fixed order, so the
#                rotation of a cycle no longer identifies diagrams: 1, 3, 11, so 15.
#   control B0 = [-p(Y)]: no b-links, one diagram per cycle length in both runs: 3 and 3.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'colours_ab.py')}
exec(open(ns['__file__']).read(), ns)
S  = [('+', ('c', 'X')), ('-', ('c', 'X')), ('+', ('p', 'X'))]
B  = [('-', ('p', 'Y')), ('+', ('b', 'Y')), ('-', ('b', 'Y'))]
B0 = [('-', ('p', 'Y'))]
def total(m): return sum(m.values())
if __name__ == '__main__':
    for name, PHI in (('symmetric (S, B)', [S, B]), ('control (S, B0)', [S, B0])):
        r = ns['check'](PHI, [0], N=6)
        print(name, '| staging by stars, S first: (a)', r['a'], '(b)', r['b'],
              '| all at once', total(r['joint']), r['joint'], '| staged', total(r['staged']), r['staged'])
        cols = {'c'}, {'p', 'b'}
        rc = ns['check_colours'](PHI, *cols, N=6)
        print(name, '| staging by colours, c first: (a)', rc['a'], '(b)', rc['b'],
              '| all at once', total(rc['joint']), '| staged', total(rc['staged']))

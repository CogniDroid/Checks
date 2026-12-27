# Refers to: Self-Duality and Half-Duality, section 21, "The core, proved" (is competition needed besides
# conditions (a) and (b)?).
# Hand-built constellations with competition, staged by stars. For each: (a) no lost partner and (b) no
# vanished partner as in conditions_ab.py (b: every first-part partner of a rest ray appears free, still
# matching, in some correct first-stage result), a weaker (b) asking only for some partner of the ray,
# and the counts all at once and staged, staged diagrams up to the symmetries of their pieces
# (symmetric_quotient.py), diagrams up to six stars. Predictions in each case's comment.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'symmetric_quotient.py'), '__name__': 'lib'}
exec(open(ns['__file__']).read(), ns)
cab = {'__file__': os.path.join(HERE, 'conditions_ab.py')}
exec(open(cab['__file__']).read(), cab)

def b_per_ray(PHI, first, N=6):
    rest = [i for i in range(len(PHI)) if i not in first]
    _, adj = cab['enum'](PHI, [1] * len(PHI), N)
    F = [PHI[i] for i in first]; P, _ = cab['enum'](F, [1] * len(F), N)
    Pc = [p for p in P if p['actual'] is not None]
    gl = lambda s: (first[s[0]], s[1])
    for i in rest:
        for j, _ in enumerate(PHI[i]):
            ps = [q for q in adj[(i, j)] if q[0] in first]
            if ps and not any(gl(s) in ps and cab['matchable'](r, PHI[i][j]) for p in Pc for s, r in p['actual']):
                return False
    return True

def c(f, *a): return (f,) + a
X, Y, Z = 'X', 'Y', 'Z'
a, b = c('a'), c('b')
P = lambda s, t: (s, c('p', t)); Q = lambda s, t: (s, c('q', t)); N0 = lambda h, t: (None, c(h, t))
CASES = [
 ('across, first-part ray with partners on both sides',
  # S's +p meets A (first part) and B (rest); T gives B a first-stage partner.
  # Predicted: (a) holds, (b) fails, per-ray (b) holds; all at once 3, staged 2 (S with B is missing).
  [[P('+', X), N0('out', X)], [P('-', a)], [P('+', b)], [P('-', Y), N0('res', Y)]], [0, 1, 2]),
 ('across, rest ray with partners on both sides',
  # B's -p meets S (first part) and C (rest). Predicted: (a), (b) hold; 2 and 2.
  [[P('+', a)], [P('-', X), N0('o', X)], [P('+', b)]], [0]),
 ('own copy and the rest',
  # S's +p meets its own copy's -p and B. Predicted: (b) fails; the counts differ.
  [[P('+', X), P('-', c('f', X))], [P('-', Y), N0('o', Y)]], [0]),
 ('inside the first part',
  # S's +p meets A and A2, both in the first part. Predicted: (a), (b) hold; 2 and 2.
  [[P('+', X), Q('+', X)], [P('-', a)], [P('-', b)], [Q('-', Y), N0('o', Y)]], [0, 1, 2]),
 ('inside the rest',
  # S's +q meets B and B2, both in the rest. Predicted: (a), (b) hold; equal.
  [[P('+', a), Q('+', a)], [P('-', X)], [Q('-', Y), N0('r', Y)], [Q('-', Z)]], [0, 1]),
 ('symmetric piece and competition in the rest',
  # Cycles of S (symmetric pieces), S's +p meets B and B2. Predicted: (a), (b) hold; equal up to symmetries.
  [[('+', c('c', X)), ('-', c('c', X)), P('+', X)], [P('-', Y)], [P('-', a), N0('o', a)]], [0]),
]
if __name__ == '__main__':
    for name, PHI, first in CASES:
        r = cab['check'](PHI, first, 6)
        J = ns['joint'](PHI); H = {r[1][0] for s in PHI for r in s}; St, _ = ns['staged_sym'](PHI, H, H, 6, first)
        print(f"{name}: (a) {r['a']}, (b) {r['b']}, per-ray (b) {b_per_ray(PHI, first)}; "
              f"all at once {ns['tot'](J)}, staged up to symmetries {ns['tot'](St)}, same {J == St}")

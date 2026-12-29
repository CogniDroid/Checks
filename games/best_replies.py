# Refers to: Finite and Infinite: Rules, Games and the Self, sections 3 ("A game makes the split exact") and 5
# ("A candidate for the bridge", "Only when the game is symmetric"); Self-Duality and Half-Duality, section 14
# ("Games: the half-step of the role swap entangles the players", "Games: one round of prediction").
# Rebuilt on 29 Dec 2026: the original script was lost. Predictions are the documents' statements, written here
# before the run; where a statement needed an exact form, the form is mine and says so.
#
# Set-up. A game with strict preferences: each player ranks the joint choices strictly. One round of prediction:
# each player plays its best reply to the other's last choice, R(r, c) = (b1(c), b2(r)), with b1 the row player's
# best reply to a column and b2 the column player's best reply to a row. A pure equilibrium is a fixed point of R.
# "Flipping every choice" in a 2x2 game swaps both players' two choices. Beyond 2x2 (my exact form): a flip of every
# choice is a pair of involutions, one on each player's choices, that leave no choice in place.
#
# Predictions:
#  G1. Of the 576 2x2 games with strict preferences (24 rankings for each player), 72 have no pure equilibrium.
#  G2. In each of those 72, two rounds flip every choice and four return to the start; in none of the other 504
#      do two rounds flip every choice. The ring depends only on the best replies, so only on the rankings.
#  G3. Best-reply patterns (b1, b2) for every m x n with m, n in {2, 3, 4}: two rounds are a flip of every choice
#      exactly when m = n, b1 and b2 are one to one, and b1 after b2 pairs the row choices with no choice left in
#      place ("the best replies pair up the choices"). So none in 3x3 or in any game that is not square, and
#      rock-paper-scissors has none. Every such pattern has no pure equilibrium.
#      By hand: 2 of the 16 patterns in 2x2, 72 of the 65,536 in 4x4 (b2 any of 24 bijections, b1 after b2 any of the
#      3 pairings of four choices).
#  G4. In matching pennies one round, as a map on the four joint choices, is a single cycle of four, with
#      eigenvalues 1, i, -1, -i, and det(1 - R) = 0 (Finite and Infinite, section 5: "the determinant det(1 - R)
#      ... is 0").
#  G5. Each player turning alone (a square root of the swap of its roles, applied by each) squares to the swap, but
#      from opposite roles the two end up in the same role with probability 1/2.
#  G6. J = (I + i X (x) X)/sqrt(2): J^2 is the swap of both roles up to a phase; J keeps the roles opposite and turns
#      a pair of definite roles into a maximally entangled state (each player alone an even mixture).
import os, itertools, json
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in range(1, 7)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL G%d: %s' % (k, m))

# G1, G2: 2x2 games with strict preferences
cells = [(r, c) for r in range(2) for c in range(2)]
ranks = list(itertools.permutations(range(4)))          # utility of cell i = rank[i]
def best_replies(u1, u2, m, n):
    b1 = tuple(max(range(m), key=lambda r: u1[(r, c)]) for c in range(n))
    b2 = tuple(max(range(n), key=lambda c: u2[(r, c)]) for r in range(m))
    return b1, b2
def R(b1, b2, rc): return (b1[rc[1]], b2[rc[0]])
no_pure = 0; flips = 0; flips_with_pure = 0
for p1 in ranks:
    for p2 in ranks:
        u1 = {cells[i]: p1[i] for i in range(4)}; u2 = {cells[i]: p2[i] for i in range(4)}
        b1, b2 = best_replies(u1, u2, 2, 2)
        pure = [x for x in cells if R(b1, b2, x) == x]
        two = all(R(b1, b2, R(b1, b2, x)) == (1 - x[0], 1 - x[1]) for x in cells)
        four = all(R(b1, b2, R(b1, b2, R(b1, b2, R(b1, b2, x)))) == x for x in cells)
        if not pure:
            no_pure += 1
            if two and four: flips += 1
            else: fail(2, 'no pure equilibrium but no ring: %s %s' % (p1, p2))
        elif two: flips_with_pure += 1
line('G1. 2x2 games with strict preferences: %d; without a pure equilibrium: %d' % (len(ranks) ** 2, no_pure))
if (len(ranks) ** 2, no_pure) != (576, 72): fail(1, 'counts')
line('G2. of those, two rounds flip every choice and four return: %d; games with a pure equilibrium where two rounds flip: %d'
     % (flips, flips_with_pure))
if flips != 72 or flips_with_pure: fail(2, 'counts')

# G3: best-reply patterns up to 4x4
def is_fpf_involution(f):
    return all(f[f[i]] == i and f[i] != i for i in range(len(f)))
line('G3. best-reply patterns: m x n, patterns, two rounds a flip of every choice, of those with a pure equilibrium')
g3 = {}
for m in (2, 3, 4):
    for n in (2, 3, 4):
        total = good = good_pure = 0; predicted = 0
        for b1 in itertools.product(range(m), repeat=n):
            for b2 in itertools.product(range(n), repeat=m):
                total += 1
                f1 = tuple(b1[b2[r]] for r in range(m)); f2 = tuple(b2[b1[c]] for c in range(n))
                g = is_fpf_involution(f1) and is_fpf_involution(f2)
                pred = (m == n and len(set(b1)) == n and len(set(b2)) == m and is_fpf_involution(f1))
                if g != pred: fail(3, '%dx%d %s %s' % (m, n, b1, b2))
                if g:
                    good += 1
                    if any(b1[c] == r and b2[r] == c for r in range(m) for c in range(n)): good_pure += 1
        g3['%dx%d' % (m, n)] = (total, good)
        line('    %dx%d: %d patterns, %d rings, %d with a pure equilibrium' % (m, n, total, good, good_pure))
        if good_pure: fail(3, 'ring with a pure equilibrium')
        if (m != n or m == 3) and good: fail(3, 'ring in %dx%d' % (m, n))
# rock-paper-scissors: choices 0 rock, 1 paper, 2 scissors; the reply that beats c is c + 1
b_rps = tuple((c + 1) % 3 for c in range(3))
f = tuple(b_rps[b_rps[r]] for r in range(3))
line('    rock-paper-scissors: b after b = %s, a flip of every choice: %s' % (f, is_fpf_involution(f)))
if is_fpf_involution(f): fail(3, 'RPS')

# G4: matching pennies as a permutation of the four joint choices
# row (the matcher) replies with the same coin, column with the other coin
b1 = (0, 1); b2 = (1, 0)
P = np.zeros((4, 4))
for i, x in enumerate(cells): P[cells.index(R(b1, b2, x)), i] = 1
orbit = [cells[0]]
while True:
    y = R(b1, b2, orbit[-1])
    if y == orbit[0]: break
    orbit.append(y)
ev = np.linalg.eigvals(P)
evs = sorted((float(round(e.real, 9)) + 0.0, float(round(e.imag, 9)) + 0.0) for e in ev)
det = np.linalg.det(np.eye(4) - P)
line('G4. matching pennies: one cycle of %d joint choices %s; eigenvalues %s; det(1 - R) = %.3g' % (len(orbit), orbit, evs, det))
if len(orbit) != 4 or evs != sorted([(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]) or abs(det) > 1e-12: fail(4, 'cycle')

# G5, G6: two players' roles as qubits; X swaps one player's two roles
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]], dtype=complex)
sqX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])
ket01 = np.zeros(4, dtype=complex); ket01[1] = 1           # player 1 in role 0, player 2 in role 1
XX = np.kron(X, X)
S = np.kron(sqX, sqX)
same = abs((S @ ket01)[0]) ** 2 + abs((S @ ket01)[3]) ** 2
line('G5. each alone: (sqrt X)^2 = X: %s; probability of the same role from opposite roles: %.6f'
     % (np.allclose(sqX @ sqX, X), same))
if not np.allclose(sqX @ sqX, X) or abs(same - 0.5) > 1e-12: fail(5, 'probability')
J = (np.eye(4) + 1j * XX) / np.sqrt(2)
J2 = J @ J
phase = J2[np.nonzero(np.abs(XX) > 0.5)][0]
psi = J @ ket01
opposite = abs(psi[1]) ** 2 + abs(psi[2]) ** 2
rho = np.outer(psi, psi.conj()).reshape(2, 2, 2, 2)
rho1 = np.trace(rho, axis1=1, axis2=3)                     # player 1 alone
line('G6. J^2 = (%s) X(x)X: %s; J|01> = %s; weight on opposite roles %.6f; player 1 alone %s'
     % (np.round(phase, 6), np.allclose(J2, phase * XX), np.round(psi, 6), opposite, np.round(rho1.real, 6).tolist()))
if not (np.allclose(J2, phase * XX) and abs(abs(phase) - 1) < 1e-12 and abs(opposite - 1) < 1e-12 and np.allclose(rho1, I2 / 2)):
    fail(6, 'J')

line()
for k in range(1, 7): line('G%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'best_replies.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

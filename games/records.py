# Refers to: Finite and Infinite: Rules, Games and the Self, sections 3 ("A game makes the split exact"),
# 5 ("A candidate for the bridge", "Only when the game is symmetric") and 6 ("Learning by repeated self-play ...
# Both were checked on small examples"); Self-Duality and Half-Duality, section 14 ("The record finds it",
# "Where the record lands").
# Rebuilt on 29 Dec 2026: the original script was lost. Predictions are the documents' statements, written here
# before the run; the exact forms (the stakes, the tolerances, the windows) are mine.
#
# Set-up. "The record": fictitious play (Brown; Robinson, 1951). In each round both players play, at once, a best
# reply to the other's whole record of play so far (ties to the lowest choice); the first round is (0, 0). Shares are
# the fractions of rounds in which a player made a choice. Zero-sum 2x2 games "with stakes": the row player gets
# [[a, -b], [-c, d]] (choice 0 = heads), the column player the negative; a, b, c, d > 0, so there is no pure
# equilibrium and the best replies are those of matching pennies (the row player matches, the column player not).
# The calculation from the stakes (the mixed equilibrium): the row player's share of heads p* = (c + d)/S, the
# column player's q* = (b + d)/S, S = a + b + c + d.
#
# Predictions:
#  F1. Matching pennies (all stakes 1): both shares of heads settle at 1/2: within 0.01 of 1/2 at every checkpoint
#      from round 10^5 to 10^6.
#  F2. For every a, b, c, d in {1, 2, 3} (81 games), the record approaches the calculation from the stakes: within
#      0.01 of (p*, q*) at round 2 x 10^5; and in all 81 the best replies, so the ring, are those of matching pennies.
#  F3. The calculation gives the self-dual point (1/2, 1/2), the one point the flip of every choice leaves in place,
#      exactly when the flip is a symmetry of the payoffs (a = d and b = c): by hand, in 9 of the 81.
#  F4. One example with uneven stakes lands at 1/3: a = 2, b = 2, c = 1, d = 1 gives p* = 1/3 (and q* = 1/2), and the
#      record approaches it.
#  F5. Matching pennies with one stake changed by 1/100 (d = 101/100): the ring stays, and the landing point moves
#      to p* = 201/401; the record at round 10^6 is within 0.005 of it.
#  F6. Rock-paper-scissors: the record settles at 1/3 for each choice (within 0.01 from round 10^5 to 10^6).
#  F7. Shapley's game (row: [[1,0,0],[0,1,0],[0,0,1]]; column: [[0,1,0],[0,0,1],[1,0,0]]): the record does not
#      settle: from round 10^5 to 10^6 the row player's share of choice 0 ranges over more than 0.1.
import os
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in range(1, 8)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL F%d: %s' % (k, m))

def fictitious(A, B, T, checkpoints):
    m, n = len(A), len(A[0])
    V1 = [0.0] * m; V2 = [0.0] * n; c1 = [0] * m; c2 = [0] * n
    r, c = 0, 0; snaps = {}
    for t in range(1, T + 1):
        c1[r] += 1; c2[c] += 1
        for i in range(m): V1[i] += A[i][c]
        for j in range(n): V2[j] += B[r][j]
        if t in checkpoints: snaps[t] = ([x / t for x in c1], [x / t for x in c2])
        r = max(range(m), key=lambda i: (V1[i], -i)); c = max(range(n), key=lambda j: (V2[j], -j))
    return snaps
def zs(a, b, c, d): A = [[a, -b], [-c, d]]; return A, [[-x for x in row] for row in A]
def calc(a, b, c, d):
    S = a + b + c + d; return Fr(c + d) / S, Fr(b + d) / S
def best_replies(A, B):
    m, n = len(A), len(A[0])
    return (tuple(max(range(m), key=lambda i: A[i][j]) for j in range(n)), tuple(max(range(n), key=lambda j: B[i][j]) for i in range(m)))
MP_BR = best_replies(*zs(1, 1, 1, 1))
late = set(range(100000, 1000001, 10000))

A, B = zs(1, 1, 1, 1); s = fictitious(A, B, 10 ** 6, late)
dev = max(max(abs(v[0][0] - 0.5), abs(v[1][0] - 0.5)) for v in s.values())
line('F1. matching pennies: largest distance of a share of heads from 1/2, rounds 10^5 to 10^6: %.5f; at 10^6: %s'
     % (dev, [round(x, 5) for x in (s[10 ** 6][0][0], s[10 ** 6][1][0])]))
if dev >= 0.01: fail(1, 'dev')

worst = 0; selfdual = []; ringbad = 0
for a in (1, 2, 3):
    for b in (1, 2, 3):
        for c in (1, 2, 3):
            for d in (1, 2, 3):
                A, B = zs(a, b, c, d)
                if best_replies(A, B) != MP_BR: ringbad += 1
                p, q = calc(a, b, c, d)
                if (p, q) == (Fr(1, 2), Fr(1, 2)): selfdual.append((a, b, c, d))
                v = fictitious(A, B, 200000, {200000})[200000]
                worst = max(worst, abs(v[0][0] - p), abs(v[1][0] - q))
line('F2. 81 games: largest distance of the record from the calculation at round 2 x 10^5: %.5f; games with another ring: %d'
     % (worst, ringbad))
if worst >= 0.01 or ringbad: fail(2, 'record')
line('F3. games landing at (1/2, 1/2): %d, all with a = d and b = c: %s' % (len(selfdual), all(x[0] == x[3] and x[1] == x[2] for x in selfdual)))
if len(selfdual) != 9 or not all(x[0] == x[3] and x[1] == x[2] for x in selfdual): fail(3, 'self-dual')

p, q = calc(2, 2, 1, 1); A, B = zs(2, 2, 1, 1); v = fictitious(A, B, 10 ** 6, {10 ** 6})[10 ** 6]
line('F4. stakes (2, 2, 1, 1): p* = %s, q* = %s; record at 10^6: %.5f, %.5f' % (p, q, v[0][0], v[1][0]))
if (p, q) != (Fr(1, 3), Fr(1, 2)) or abs(v[0][0] - 1 / 3) >= 0.01: fail(4, 'one third')

d = Fr(101, 100); p, q = calc(1, 1, 1, d); A, B = zs(1, 1, 1, float(d))
v = fictitious(A, B, 10 ** 6, {10 ** 6})[10 ** 6]
line('F5. d = 101/100: same ring: %s; p* = %s; record at 10^6: %.6f (distance to 201/401: %.6f, to 1/2: %.6f)'
     % (best_replies(A, B) == MP_BR, p, v[0][0], abs(v[0][0] - 201 / 401), abs(v[0][0] - 0.5)))
if best_replies(A, B) != MP_BR or p != Fr(201, 401) or abs(v[0][0] - 201 / 401) >= 0.005: fail(5, 'stake')

A = [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]; B = [[-x for x in row] for row in A]
s = fictitious(A, B, 10 ** 6, late)
dev = max(abs(x - 1 / 3) for v in s.values() for side in v for x in side)
line('F6. rock-paper-scissors: largest distance of a share from 1/3, rounds 10^5 to 10^6: %.5f' % dev)
if dev >= 0.01: fail(6, 'rps')

A = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]; B = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
s = fictitious(A, B, 10 ** 6, late)
sh = [s[t][0][0] for t in sorted(s)]
line('F7. Shapley: row share of choice 0, rounds 10^5 to 10^6: from %.4f to %.4f (range %.4f)' % (min(sh), max(sh), max(sh) - min(sh)))
if max(sh) - min(sh) <= 0.1: fail(7, 'shapley')

line()
for k in range(1, 8): line('F%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'records.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

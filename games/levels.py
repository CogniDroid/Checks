# Refers to: Finite and Infinite: Rules, Games and the Self, section 6 ("How deep to predict": "Zeno's halving",
# "A ring instead", "The useful depth is the smaller of two").
# Rebuilt on 29 Dec 2026: the original script was lost. Predictions are the document's statements, written here
# before the run.
#
# Set-up. Level 0 is a fixed start; level k replies to level k - 1. In "guess half the average" a level guesses
# half of the level below (everyone at the level below guesses the same). In a two-player game, level k of each
# player is the best reply to level k - 1 of the other, so the pair moves as (r, c) -> (b1(c), b2(r)).
#
# Predictions:
#  L1. Guess half the average from 50: the levels are 50, 25, 25/2, 25/4, ..., 50/2^k; each level halves the gap to
#      the equilibrium 0, so k levels give a resolution of 2^-k; no level up to 1,000 reaches 0.
#  L2. Whole-number guesses, rounded down, from 50: 25, 12, 6, 3, 1, 0: six levels, and 0 then stays.
#  L3. Matching pennies: the levels never settle; they circle with period 4, from each of the four starting pairs.
#  L4. Rock-paper-scissors: period 6. Exact form, worked out by hand before the run: period 6 from the six starting
#      pairs where the two players start differently, period 3 from the three where they start alike.
import os
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in range(1, 5)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL L%d: %s' % (k, m))

g = [Fr(50)]
for k in range(1000): g.append(g[-1] / 2)
good = all(g[k] == Fr(50, 2 ** k) and g[k + 1] / g[k] == Fr(1, 2) for k in range(1000)) and all(x != 0 for x in g)
line('L1. first levels %s; every level halves the gap, none of the first 1,001 is 0: %s' % ([str(x) for x in g[:5]], good))
if not good: fail(1, 'halving')

w = [50]
while w[-1] != 0: w.append(w[-1] // 2)
stays = (w[-1] // 2) == 0
line('L2. whole numbers: %s, %d levels after the start; 0 stays: %s' % (w[1:], len(w) - 1, stays))
if w[1:] != [25, 12, 6, 3, 1, 0] or not stays: fail(2, 'whole numbers')

def period(b1, b2, start):
    x = start; seen = [x]
    while True:
        x = (b1[x[1]], b2[x[0]])
        if x == start: return len(seen)
        seen.append(x)
mp = {(r, c): period((0, 1), (1, 0), (r, c)) for r in range(2) for c in range(2)}
line('L3. matching pennies, period from each start: %s' % mp)
if set(mp.values()) != {4}: fail(3, 'period')
br = tuple((c + 1) % 3 for c in range(3))
rps = {(r, c): period(br, br, (r, c)) for r in range(3) for c in range(3)}
line('L4. rock-paper-scissors, period from each start: %s' % rps)
if any(p != (3 if r == c else 6) for (r, c), p in rps.items()): fail(4, 'period')

line()
for k in range(1, 5): line('L%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'levels.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

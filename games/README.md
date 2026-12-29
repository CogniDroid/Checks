# games

*Finite and Infinite: Rules, Games and the Self*, sections 3, 5 and 6; *Self-Duality and Half-Duality*, section 14.
Rebuilt on 29 Dec 2026, after the original scripts were lost; each script states its predictions in its header.

| Script | What it checks | Result against the document | Run time |
|---|---|---|---|
| `best_replies.py` | One round of best replies as a half-step of flipping every choice: the 576 2×2 games with strict preferences, best-reply patterns up to 4×4, rock-paper-scissors, matching pennies as a cycle (eigenvalues, det(1 − R)), each player turning alone, the entangling J. Six predictions. Writes `results/best_replies.txt`. | Same: 72 of 576 without a pure equilibrium, a ring in exactly those; beyond 2×2 only square games whose best replies pair up the choices (72 patterns in 4×4, none in 3×3 or any non-square size); probability 1/2; J² = i X⊗X. Needs numpy. | seconds |
| `records.py` | The record of play (fictitious play): matching pennies settles at 1/2; for 81 zero-sum games with stakes 1 to 3 the record approaches the calculation from the stakes; the self-dual point exactly when the flip is a symmetry of the payoffs; an example at 1/3; one stake changed by 1/100 gives 201/401; rock-paper-scissors settles, Shapley's game does not. Seven predictions. Writes `results/records.txt`. | Same. The ⅓ example is stakes (2, 2, 1, 1), my pick; the 1/100 change is d = 101/100. At round 10^6 the record is 0.000348 from 201/401 and 0.000899 from 1/2. | 40 s |
| `levels.py` | Level-k: "guess half the average" halves the gap at each level; whole numbers from 50 settle in six levels; matching pennies circles with period 4; rock-paper-scissors with period 6. Four predictions. Writes `results/levels.txt`. | Same, with one sharper form: rock-paper-scissors has period 6 when the two players start differently, period 3 when they start alike (predicted by hand before the run). | seconds |

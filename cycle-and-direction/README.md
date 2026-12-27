# cycle-and-direction

*A Cycle and a Direction: Cyclic Linear Logic with Arrows*.

| Script | Checks |
|---|---|
| `acycle_nets.py` | Nets on twice the atoms: the cyclic reading and Slavnov's directed reading (section 3). Library. |
| `tiles.py` | The four-sided form: the tile table, the prover with ties, τ (section 7, "A four-sided form", "The four-sided form, written out"). Library. |
| `tau_rule.py` | τ as a rule on the 356 formulas with each atom once, side by side, with and without the tie, in both readings of the half-step (section 7, "τ as a rule", "Not a move round the ring"). Does not test the condition of the directed par: the mirror counts (50) are the earlier ones the section corrects. Results in `results/tau_rule.txt`. |
| `extra_checks.py` | Random checks on nets with a cycle and a direction: 6,000 sequents of two to four atoms on four levels, seed 122, connectives t, dt, p, dp (section 7; exact paragraph not settled, possibly "The way round the ring" or section 5's count of crossings). Library. |

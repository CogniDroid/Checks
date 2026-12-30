# cycle-and-direction

*A Cycle and a Direction: Cyclic Linear Logic with Arrows*.

| Script | Checks |
|---|---|
| `acycle_nets.py` | Nets on twice the atoms: the cyclic reading and Slavnov's directed reading (section 3). Library. |
| `tiles.py` | The four-sided form: the tile table, the prover with ties, τ (section 7, "A four-sided form", "The four-sided form, written out"). Library. |
| `tau_rule.py` | τ as a rule on the 356 formulas with each atom once, side by side, with and without the tie, in both readings of the half-step (section 7, "τ as a rule", "Not a move round the ring"). Does not test the condition of the directed par: the mirror counts (50) are the earlier ones the section corrects. Results in `results/tau_rule.txt`. |
| `extra_checks.py` | Random checks on nets with a cycle and a direction: 6,000 sequents of two to four atoms on four levels, seed 122, connectives t, dt, p, dp (section 7; exact paragraph not settled, possibly "The way round the ring" or section 5's count of crossings). Library. |
| `four_orders.py` | *Self-Duality and Half-Duality*, section 18, "The four-sided calculus does not tell them apart": the four orders with the middles as the directed connectives (⊙ = directed tensor, ⊙′ = directed par), C over 7,688 formulas (X, Y once, alone or with Z and its dual). Plain MLL: each statement holds with its seat-swapped twin (964, 1,092). With order: the twins never hold together (63 + 63, 130 + 130), but no C satisfies both views of a contract without Mix. With Mix: plain, both pairs for the same 2,052 C; with order, 131 C for the consensual pair and 131 others for the other pair, none in common. Mirror rule: the same counts, roles mirrored (Y par X consensual). Cuts on random nets (seed 2026): 1,090 and 1,072 without Mix, 1,393 and 1,402 with Mix, every result a net. F1-F6 held; results in `results/four_orders.txt`. |

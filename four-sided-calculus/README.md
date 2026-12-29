# four-sided-calculus

*Four-Sided Calculus: First Draft*.

| Script | Checks |
|---|---|
| `nets.py`, `nets_general.py` | Weighted nets on the four sides with Gaussian weights (section 6). Libraries. |
| `fourside.py` | Cut-free backward prover with schema families (section 8). Library. |
| `door2_schema_cuts.py` | For each unbalanced link kind, whether the opened instance is derivable (section 8); writes `results/door2_schema_cut_tests.csv`. Seconds. |
| `fsc.py`, `fsc_run_k1.py` | Derivable sequents up to four atoms, base and with one crossing (section 8): 2,490 base, 6,402 with one crossing, about 13 minutes; writes `results/derivable_k1.json`. A second stage then checks every cut between them for elimination; it has never been run to the end (stopped after an hour on 27 December 2026), so it has no result yet. |
| `testing.py` | Section 5, rebuilt on 29 Dec 2026 (the original program and samples were lost): a prover for the calculus from the rules of section 3, an independent two-sided MLL prover on the translation of section 4.2, and `fourside.py`; samples built upward from axioms, flipped, then disguised with h and ~ (three atoms, at most 10 atom occurrences; seed 2026). Eight predictions; writes `results/testing.txt`. Against the document: same verdicts as the document, new counts: 9 of 9 known cases; sides 0 and 2, 600 sequents (353 provable, 247 not), none disagree (document: 599, 346 and 253); all four sides, 600 (353, 247), none disagree among the three provers (document: 597, 345 and 252); ring identities 2,400 cases, no failures (document: 1,200); the statements of 4.3 and 4.4 all hold; 550 cuts, no failures (document: 545); the quarter-turn axiom underivable. The first run's generator could not stop; see the header. Seconds. |
| `phases_operators.py` | Sections 6.4 and 6.6, rebuilt on 29 Dec 2026: weighted provability against MLL on 600 random sequents of sides 0 and 2 (seed 2026), the bad sequent's weight lambda^2 (c1^2 + c3^2) times a factor, the cut test, the 8 of 16 quarter links on compound formulas; the operators U and D, all 29,523 chains of 1 to 9 links against the traced half-slot wires, the names of the half-slots and h, the bad cut as the empty graph (with `../interaction-graphs/igraphs.py`); the operator values on sides 0 and 2 against a one-sided MLL prover, and the 7,376 chains from a side to itself. Eleven predictions; writes `results/phases_operators.txt`. Against the document: same verdicts: the first candidate disagrees with MLL on some sequents, but on 321 of 600 here (document: 6 of 344; the rate depends on how sequents are drawn); with c3 = ±i c1, four weightings, none of 600 disagree (document: 551); 8 of 16; 29,523 chains, no mismatch; operator values, none of 600 disagree (document: 551); 7,376 same-side chains, all 0, and not all 0 with a swap matrix in place of U. Seconds. |

`results/`: `door2_schema_cut_tests.csv`, `derivable_k1.json`, and `gap1_rule_search.csv`,
`gap1_unbalanced_links.csv`: the rule search for Gap 1 of *Self-Duality and Half-Duality*,
section 21. The script that made these two was not kept.

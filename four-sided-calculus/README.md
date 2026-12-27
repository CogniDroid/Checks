# four-sided-calculus

*Four-Sided Calculus: First Draft*.

| Script | Checks |
|---|---|
| `nets.py`, `nets_general.py` | Weighted nets on the four sides with Gaussian weights (section 6). Libraries. |
| `fourside.py` | Cut-free backward prover with schema families (section 8). Library. |
| `door2_schema_cuts.py` | For each unbalanced link kind, whether the opened instance is derivable (section 8); writes `results/door2_schema_cut_tests.csv`. Seconds. |
| `fsc.py`, `fsc_run_k1.py` | Derivable sequents up to four atoms, base and with one crossing (section 8): 2,490 base, 6,402 with one crossing, about 13 minutes; writes `results/derivable_k1.json`. A second stage then checks every cut between them for elimination; it has never been run to the end (stopped after an hour on 27 December 2026), so it has no result yet. |

`results/`: `door2_schema_cut_tests.csv`, `derivable_k1.json`, and `gap1_rule_search.csv`,
`gap1_unbalanced_links.csv`: the rule search for Gap 1 of *Self-Duality and Half-Duality*,
section 21. The script that made these two was not kept.

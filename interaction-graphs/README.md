# interaction-graphs

*Finite and Infinite: Rules, Games and the Self*, sections 2, 4, 6 and 14; the model of *Self-Duality and Half-Duality*, section 6. Rebuilt on 29 Dec 2026.

| Script | What it checks | Result against the document | Run time |
|---|---|---|---|
| `igraphs.py` | Library: Seiller's interaction graphs with complex weights (execution as sums of alternating paths, the closed record as det(1 − FG) on the shared vertices, the flip). | | |
| `records.py` | Records of a meeting: the trefoil property and associativity with no point shared by all three (30 random cases), a point shared by all three (30), who records which loop, two parts meeting directly (exact formulas), a middle that passes both ways, keeps with a memory point, or passes one way, the string back, crossing as flipping (25 random pairs), copycat as the perfect mirror and the only such middle on a grid, a single loop's three thresholds, phase mirrors, and the Bell and GHZ states. Eleven predictions; numpy, seed 2026. Writes `results/records.txt`. | Same. With one point shared by all three the totals differ in 30 of 30 cases in this draw (document: 17 of 30, another draw). The first run's test of settling was faulty; see the header. | seconds |

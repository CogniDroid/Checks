# proof-nets

*Finite and Infinite: Rules, Games and the Self*, section 16 ("A duration of its own"). Rebuilt on 29 Dec 2026.

| Script | What it checks | Result against the document | Run time |
|---|---|---|---|
| `duration.py` | Cut elimination in MLL proof nets with axioms on atoms only, every order of steps followed to the end: every formula with up to 2 connectives on p, q and their negations, and 300 random formulas each with 3 and 4 connectives, in random contexts (seed 2026). Two predictions. Writes `results/duration.txt`. | Same: every complete run of a cut on c connectives takes 2c + 1 steps (up to 896 orders for one cut at c = 4), and every order ends in the same cut-free net. | 1 s |

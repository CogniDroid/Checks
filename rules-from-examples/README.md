# rules-from-examples

*Finite and Infinite: Rules, Games and the Self*, section 9 ("Tested on addition"). Rebuilt on 29 Dec 2026.

| Script | What it checks | Result against the document | Run time |
|---|---|---|---|
| `addition.py` | Anti-unification (Plotkin's least general generalisation) of k = 2 to 6 random true examples of the recursive rule of addition, tested with the base rule add(0, Y, Y) on all a, b ≤ 3, derivations up to 6; clean examples, one example from another rule (a step of multiplication), shuffled arguments; 300 trials per row, seed 2026; and the exact chance of a pass over every draw. Six predictions. Writes `results/addition.txt`. | The pattern is the same: every passing rule is addition, clean examples are never too general, passes rise with k, a stray example gives no pass and more too-general results with k, shuffled arguments never pass. The counts are a new draw: passes 16, 54, 91, 106, 129 (document 19, 58, 78, 98, 127); with a stray example too general 155, 207, 245, 269, 276 (document 150, 211, 238, 256, 273). The first run had stray examples with b = 1, which fit the rule's shape; see the header. | 80 s |

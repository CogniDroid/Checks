# Four roles

Checks for *Self-Duality and Half-Duality*, section 12 ("Four roles").

| Script | What it checks | Run time |
|---|---|---|
| `two_participants.py` | The two-participant clay model of "Small models of the four roles", rebuilt from the text with unnamed groups: 40 participants, 1,600 ordered pairs, 12 never settle; in all 12 the groupings differ and neither perfect form returns exactly through the other; never settling is symmetric in the two participants; of the 1,588 that settle, 268 have both perfect forms returning exactly, 940 at least one. The text's example alternates between a and c. Results in `results/two_participants.txt`. | seconds |
| `contract_shadow.py` | Contract as a shadow (a grouping), choice as the local moves inside it, on the same model: of the 196 ordered pairs of the 14 contracts, with one example per group, every choice settles in 190, and in 6 the choice decides (2 of 16 example choices never settle); those 6 are exactly the ordered pairs of two different 2+2 groupings, whose groups all cross. With all local moves the answer is trivial (doing nothing settles, a swap inside a group cycles). Counts the pairs whose join is one block (that free moves reach exactly a block of the join holds by definition, and is not checked). Run as an exploration, without a stated prediction. Results in `results/contract_shadow.txt`. | seconds |

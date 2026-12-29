# constellations

*Finite and Infinite: Rules, Games and the Self*, sections 2 and 16. Rebuilt on 29 Dec 2026. Uses `../engine/eng_exec.py` (Eng's definition of execution).

| Script | What it checks | Result against the document | Run time |
|---|---|---|---|
| `fission.py` | Fission under Eng's definition, every diagram up to six stars, with the constellations of `checks/fission.sg` in the Stellar repository: three divisions then a stop, no food, a gap, another form, two cells sharing a portion, and the portions without a generation number. Six predictions. Writes `results/fission.txt`. | Same as the document and the 25 Dec notes in `fission.sg`: rings of 1 to 6 portions, each leaving as many formless daughters, the search cut at the size limit, no result holding the cell. | 10 s |
| `mll_tests.py` | MLL proof structures as constellations (Eng, Definition 68.3): two proofs of one formula pass the same tests and end alike; another colour connects to nothing, one bridge per atom makes it pass; a loop never ends; a split gives two stars. Fusion of perfect constellations (Eng's compression strategy), cross-checked against Eng's diagrams on the small cases. Five predictions. Writes `results/mll_tests.txt`. | Same. | seconds |
| `forming.py` | Forming and dissolving, one example per conclusion: forming adds nothing when each boundary belongs to two parts; a boundary shared with the test changes the result; dissolving into the shared pattern meets more partners. Three predictions. Writes `results/forming.txt`. | Same. Not rebuilt: "forming can change the timing of the joins", which has no exact form in Eng's execution (no time). | seconds |

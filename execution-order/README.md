# execution-order

Fusion order, loops and copies (*Before and Together: Execution Order in Stellar Resolution*; the
computer checks named in the Lean file FusionLoops of StellarExecution). The growth-class scripts,
`loop_class.py` and `hyperbolic_no_competition.py`, and the recorded cells for the tables by growth
class and for `mirrors_vars.json`, belong to *Self-Duality and Half-Duality*, section 21.

| Script | Checks | Run, seed, size |
|---|---|---|
| `fusion_rerun.py` | Library: case generator, judging at four stars, settling loop cases at 4, 5 and 6 stars. | |
| `fusion_rerun_run.py` | Draws 1,500 three-part cases and judges all three orders, neutral rays inert and connecting. | seed 2026, neutral share 0.2, 60 s per case; about an hour |
| `fusion_rerun_tables.py` | The tables from the saved results; writes `results/fusion_rerun_kinds.json`. | seconds |
| `multiplicity_bookkeeping.py` | The counts behind the fusion-order tables, which compare sets. With the helper `as_constellation` (one star per distinct first-stage result), 19 of the 639 judged cases of kind none without a failed diagram differ in counts; in each a first stage gives some star twice (for example A = [+q(X)], M = [+q(Y)], which meet nothing). With each first-stage star kept as often as it occurs, the three orders agree with multiplicities in all 708 cases without competition or failed diagram, and counts differ only in the 149 cases whose sets differ; the condition library agrees on the 19, both splits. K1-K5, all as predicted. Results in `results/multiplicity_bookkeeping.csv`, `results/multiplicity_bookkeeping.txt`. | same draw, four stars; seconds |
| `fusion_rerun_neutral_settle.py` | Settles the connecting-neutral cases that grow at four stars. | same draw |
| `conditions_ab.py` | Library: conditions (a) no lost partner and (b) no vanished partner; joint against staged runs, with multiplicities. | |
| `conditions_ab_run.py` | (a), (b) and multiplicities on every case without competition, both splits. | same draw; expanded size up to 6 |
| `conditions_ab_mirrors.py` | The same with mirrors (connecting neutral rays). | same draw |
| `mirrors_conditions_needed.py` | The conditions stay needed with mirrors: the late-clash and vanished-partner cases with a mirror added. | up to 6 stars; about 9 minutes |
| `confluence_6410.py` | Eng's Theorem 64.10 (confluence by colours) fails on the late-clash constellation. | seconds |
| `hyperbolic_no_competition.py` | Hand-built hyperbolic constellations without competition: the three orders agree. | seconds |
| `colours_ab.py` | Library: staging by colours (links of colours C first, then D on the results) against all at once, with multiplicities; colour forms of (a) no lost partner and (b) no vanished partner. | |
| `colours_ab_run.py` | Staging by colours on the seed-2026 draw, q first and p first: `none` for the cases without competition, `competition` for the rest. | expanded size up to 6, 60 s per run; seconds without competition, about 45 minutes with |
| `symmetric_pieces.py` | Symmetric pieces: S = [+c(X), -c(X), +p(X)] closes into c-cycles (rotation symmetry), B = [-p(Y), +b(Y), -b(Y)] closes b-cycles; no competition, (a) and (b) hold. Up to six stars: 11 diagrams all at once, 15 staged (by stars or by colours), as predicted by hand; control B0 = [-p(Y)]: 3 and 3. The diagrams of the two runs do not match one to one when a piece has a symmetry. | about 30 s |
| `symmetric_quotient.py` | Library: staged diagrams counted up to isomorphism and up to the symmetries of the pieces (automorphisms of a first-stage piece permute the rays of its result star). On the symmetric example: 11 staged, 11 all at once, by stars and by colours; control 3 and 3. | about 15 s |
| `symmetric_quotient_run.py` | The same count on the seed-2026 draw, staged four ways (A with M first, M with B first, q first, p first). | 60 s per staging; about 72 minutes |
| `symmetric_quotient_tables.py` | Crosses that run with the earlier condition runs: of the 4,281 runs where (a) and (b) hold (2,980 without competition, 1,301 with), 8 differed in counts as before, none up to the symmetries of the pieces; all 8 have a piece with a symmetry. | seconds |
| `competition_handbuilt.py` | Hand-built constellations with competition, staged by stars, with (a), (b), a weaker (b) asking only for some partner of the ray, and counts up to piece symmetries. Where (a) and (b) hold (competition inside the first part, inside the rest, a rest ray with partners on both sides, with a symmetric piece) the runs agree; a first-part ray with partners on both sides fails (b) (but not the weaker form) and the runs differ, 3 against 2; own copy and the rest fails (b), 0 against 1. All as predicted. | seconds |
| `girard_reading.py` | Girard's reading (Transcendental syntax I, sections 2.2-2.4): diagrams are trees, normal form the correct results with no free coloured ray, no saturation. Staged by colours against all at once; Girard's admissibility test (rays of a star with the same variables, rays pairwise not matchable). The late clash and its uniform variant A, M' = [+q(f X), r(X)], B: empty both ways in Girard's reading, two stars staged and none all at once in Eng's. | seconds |
| `girard_reading_run.py` | The same on the seed-2026 draw, both colour orders: of 2,988 runs (12 too slow) staged and joint agree as sets and with multiplicities in all, including the 69 where Eng's reading differs; 1,082 have a non-empty normal form; 56 cases are Girard-admissible. Results in `results/girard_reading_results.jsonl`, `results/girard_reading_table.csv`. | about 17 minutes |
| `girard_loops.py` | Girard's completeness with Eng's diagrams: loops and copies allowed, a diagram kept when it is correct and leaves no active ray free, no saturation (StellarExecution/GirardReading.lean, `cut_complete`). Staged by colours or by stars against all at once, as sets, as multisets and up to the symmetries of the pieces. Late clash and its variant: empty both ways. Symmetric example S, B: 11 all at once, 15 staged, 11 up to the symmetries of the pieces, same sets, either colour first. A = [+p(X), q(X)], B = [-p(a)], A first: with every colour q(a) all at once and nothing staged; with the facing ray left uncoloured, q(a) both ways. | seconds |
| `girard_loops_run.py` | The same on the seed-2026 draw, both colour orders: of 2,992 runs (4 cases too slow) staged and joint give the same result sets in all, including the 69 where Eng's reading differs; the multisets agree in 2,979; the 13 that differ each have a piece with a symmetry, and agree up to the symmetries of the pieces. 357 cases have a complete joint diagram with a cycle (3,325 of 3,963 complete joint diagrams); all 714 of their runs agree up to the symmetries of the pieces. Results in `results/girard_loops_results.jsonl`, `results/girard_loops_table.csv`. | about 3 minutes |
| `loop_class.py` | Library: growth class from walks that enter and leave each star by different rays (spectral radius: 0 spherical, 1 flat, above 1 hyperbolic). | |

`results/`: the draw (`fusion_rerun_draw.json`), the judgements (`fusion_rerun_results.json`), the
first trial draw with neutral share 1/3 (`fusion_rerun_inert4.json`), the condition runs (`.jsonl`)
and their tables (`.csv`), the colour-staging runs (`colours_ab_results.jsonl`, `colours_ab_competition.jsonl`), the counts up to piece symmetries (`symmetric_quotient_results.jsonl`, `symmetric_quotient_table.csv`), tables by growth class, `fusion_rerun_report.md`, and
`settled_loop_cases.json` (the 248 loop cases of the older run, used as a control).

`from-recorded-cells/`: code kept verbatim from notebook cells that made some of the tables. It is
not standalone (it uses names that earlier cells left in memory) and is kept so that each table has
its code beside it.

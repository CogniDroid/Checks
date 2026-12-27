# execution-order

Fusion order, loops and copies (*Self-Duality and Half-Duality*, section 21; the computer checks
named in the Lean file FusionLoops of FourSided).

| Script | Checks | Run, seed, size |
|---|---|---|
| `fusion_rerun.py` | Library: case generator, judging at four stars, settling loop cases at 4, 5 and 6 stars. | |
| `fusion_rerun_run.py` | Draws 1,500 three-part cases and judges all three orders, neutral rays inert and connecting. | seed 2026, neutral share 0.2, 60 s per case; about an hour |
| `fusion_rerun_tables.py` | The tables from the saved results; writes `results/fusion_rerun_kinds.json`. | seconds |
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
| `loop_class.py` | Library: growth class from walks that enter and leave each star by different rays (spectral radius: 0 spherical, 1 flat, above 1 hyperbolic). | |

`results/`: the draw (`fusion_rerun_draw.json`), the judgements (`fusion_rerun_results.json`), the
first trial draw with neutral share 1/3 (`fusion_rerun_inert4.json`), the condition runs (`.jsonl`)
and their tables (`.csv`), the colour-staging runs (`colours_ab_results.jsonl`, `colours_ab_competition.jsonl`), tables by growth class, `fusion_rerun_report.md`, and
`settled_loop_cases.json` (the 248 loop cases of the older run, used as a control).

`from-recorded-cells/`: code kept verbatim from notebook cells that made some of the tables. It is
not standalone (it uses names that earlier cells left in memory) and is kept so that each table has
its code beside it.

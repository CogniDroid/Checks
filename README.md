# Checks

Computer checks behind a set of documents on duality and half-duality in linear logic and
stellar resolution: *Self-Duality and Half-Duality*, *The Triangle Grid: Mirrors, Flips and
Half-Turns*, *Four-Sided Calculus: First Draft*, *A Cycle and a Direction: Cyclic Linear Logic
with Arrows*, *Finite and Infinite: Rules, Games and the Self* and *Before and Together: Execution
Order in Stellar Resolution*. Where a document says
"Checked by computer", the check is here: every case up to a stated size, or a stated number of
cases drawn at random with a fixed seed.

Each script names, in its first line (`# Refers to: …`), the document and the place it checks.

## Folders

| Folder | Topic |
|---|---|
| `engine/` | Execution of constellations (unification, diagrams, saturation, correctness), shared by the stellar checks |
| `execution-order/` | Fusion order, loops and copies; conditions for staging; Eng's Theorem 64.10; Girard's reading (*Before and Together*) |
| `mirrors-and-groups/` | Mirrors carried by data: swaps and signed counters, the cube's reflection groups |
| `four-sided-calculus/` | Weighted nets, the cut-free prover, schema families and crossings |
| `cycle-and-direction/` | Nets with a cycle and a direction: the cyclic and directed readings |
| `triangle-grid/` | Signs on split pyramids and on the polytopes of the 3-sphere |
| `four-supports/` | The model on four supports: BV's seq against the self-dual connectives |
| `four-roles/` | The small models of the four roles: two participants sharing clay |
| `games/` | Best replies, the record of play and levels of prediction in small games |
| `rules-from-examples/` | Anti-unification of examples, tested as rules |
| `interaction-graphs/` | Seiller's interaction graphs: records of meetings, mirrors, crossing |
| `constellations/` | Constellations under Eng's definition: fission, MLL proof structures as tests, forming |
| `proof-nets/` | Cut elimination in MLL proof nets: the number of steps |
| `tests-and-types/` | Tests that come and go: closed types, added and withdrawn tests |

Each folder has its own README with what each script checks, how big the run is, and its seed.
Results sit in a `results/` folder next to the scripts that make them.

## Running

Python 3.10 or later. Most scripts need only the standard library; some use `numpy`, `pandas`
or `python-sat`. Run a script from anywhere: `python3 <folder>/<script>.py`. Scripts that run many
cases in parallel use `multiprocessing` with fork, so they need Linux or macOS.

Results are JSON, JSON lines or CSV. In JSON a list stands for a tuple (terms are nested tuples in
the code); to convert back: `def tup(x): return tuple(tup(a) for a in x) if isinstance(x, list) else x`.

No Stellogen code is included; checks run in Stellogen itself are kept elsewhere.

## License

Apache License 2.0; see `LICENSE`.

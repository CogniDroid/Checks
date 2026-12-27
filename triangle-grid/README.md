# triangle-grid

*The Triangle Grid: Mirrors, Flips and Half-Turns*, section 3.

| Script | Checks | Needs |
|---|---|---|
| `pyramid_splits.py` | Counts of upright and hanging pyramids and tetrahedra per level of splitting ("Points inside the cube, and pyramids at every size"). | numpy |
| `pyramid_signs.py` | Signs on the split pyramids, fused and attracted, by SAT. | numpy, python-sat |
| `three_sphere_signs.py` | Signs on the 16-cell, 24-cell and 600-cell under the i-turn, by SAT. | numpy, python-sat |

Each writes its CSV to `results/`.

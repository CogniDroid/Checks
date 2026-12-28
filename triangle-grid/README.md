# triangle-grid

*The Triangle Grid: Mirrors, Flips and Half-Turns*, section 3.

| Script | Checks | Needs |
|---|---|---|
| `pyramid_splits.py` | Counts of upright and hanging pyramids and tetrahedra per level of splitting ("Points inside the cube, and pyramids at every size"). | numpy |
| `pyramid_signs.py` | Signs on the split pyramids, fused and attracted, by SAT. | numpy, python-sat |
| `three_sphere_signs.py` | Signs on the 16-cell, 24-cell and 600-cell under the i-turn, by SAT. | numpy, python-sat |
| `angles_returns.py` | Directions on the triangle grid (the angles idea of 27 Dec, not yet in a document), with predictions stated in the file: a direction returns to a grid point exactly when tan θ/√3 is rational (controls 30°, 60°, s = 1/2, 2/5); near-return records are exactly the convergent denominators of the slope in grid coordinates (√2 − 1, (√5 − 1)/2, e − 2, π − 3, up to 20,000 cells); the three-gap theorem for N up to 300; and the tiny angle 0.00000001°, whose first near-return is 4,961,960,058 cells out. All held. Writes `results/angles_returns.txt` (the others write CSV). | standard library |
| `stellar_returns.py` | Whether a stellar test tells an exact return from an approach (follows `angles_returns.py`), with nine guesses stated in the file: walks for rational slopes, a counting walk standing for irrational ones, near misses and rho shapes, in Eng's reading, Girard's trees and Girard's completeness with loops, diagrams up to 7 stars. All nine held. | the three readings from `../engine/` and `../execution-order/` |
| `stellar_blending.py` | Heights written as k binary digits, rounded, so heights in one bin blend (follows `stellar_returns.py`), k = 1..12 in the four directions of `angles_returns.py` and the tiny angle, with eight predictions stated in the file: engines against plain counts of closed walks, the point's own return, the journey's shortest loop, stitched loops, the full-blend rule (smallest denominator in the bin), growth. Six held; B4 (sooner exactly when an earlier near-return is within one bin) and B7 (square-root band 1/4 to 4) failed. | the readings from `../engine/` and `../execution-order/` |
| `stellar_growth.py` | How fast the closed diagrams multiply with heights blended (follows `stellar_blending.py`): growth rate of the journey and of the full blend, against the path's closed stretches, with five predictions stated in the file. C1 to C3 and C5 held (C5 by estimate); C4 (growth follows the share of branching bins) failed. | numpy |
| `stellar_growth_exact.py` | Exact whole-number checks of the estimates in `stellar_growth.py`: closed walks through the start bin at the path's own length (at least 10^1010 closed diagrams for sqrt2 - 1 at 12 digits, 10^210 for the golden direction) and exact totals at 7 and 8 digits. Both predictions failed: loops through the start bin are far fewer than the estimate over all bins, and the path's closed stretches repeat as diagrams. | |

Each writes its results to `results/`.

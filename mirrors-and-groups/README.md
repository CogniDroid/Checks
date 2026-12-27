# mirrors-and-groups

Mirrors carried by data. A position is a short list of signed counters, `(int (sg U V) N)`: zero
`(o o)`, positive `(t f)`, negative `(f t)`, the size `N` counted in `s`. Each mirror is a pair of
uncoloured rays. The test counts the positions reached within n stars.

| Script | Checks | Size |
|---|---|---|
| `swaps_counters.py` | Three places a + b + c = 0: the triangle group (3,3,3) (*Self-Duality and Half-Duality*, section 21, "Swaps and counters together"). | 13 stars |
| `mirror_test_cube.py` | Exact growth of the reflection groups [4,3,3], [4,3,4], [4,3,6], from integer Cartan matrices (*The Triangle Grid*, section 3). | word length 16, 16, 14 |
| `mirror_groups_stellar.py` | Constellations that read [4,3,3] (signed permutations) and [4,3,4] (signed affine windows, period 7): positions within n stars equal the exact growth; leaving out one mirror gives each smaller group (*The Triangle Grid*, section 3). | 19 and 17 stars; about 3 minutes |
| `mirror_groups_adder.py` | Mirrors that add counters: four signed counters from (1, 1, 1, 1); mirror i negates its counter and hands it over unit by unit to its neighbours (c units each, from the integer Cartan matrix), one star per unit, so one mirror step is a chain of stars. Counted by mirror steps the positions equal the exact growth of [4,3,3], [4,3,4] and [4,3,6]; counted by stars they grow polynomially (*The Triangle Grid*, section 3). | 18, 15 and 13 mirror steps; up to 400 stars; about 90 s |

# mirrors-and-groups

Mirrors carried by data. A position is a short list of signed counters, `(int (sg U V) N)`: zero
`(o o)`, positive `(t f)`, negative `(f t)`, the size `N` counted in `s`. Each mirror is a pair of
uncoloured rays. The test counts the positions reached within n stars.

| Script | Checks | Size |
|---|---|---|
| `swaps_counters.py` | Three places a + b + c = 0: the triangle group (3,3,3) (*Self-Duality and Half-Duality*, section 21, "Swaps and counters together"). | 13 stars |
| `square_grid_244.py` | The square grid (2,4,4): two signed counters, s1 swaps them, s2 negates the second, s0 sends the first to 5 - a; start (2, 1) inside an alcove. Positions within n stars equal the exact growth, from the group directly and from Bott's formula (1+t)(1+t+t^2+t^3)/((1-t)(1-t^3)); leaving out one mirror gives 8, 8 and 4, as predicted (*The Triangle Grid*, section 3). Results in `results/square_grid_244.txt`. | 13 stars; about 7 s |
| `mirror_test_cube.py` | Exact growth of the reflection groups [4,3,3], [4,3,4], [4,3,6], from integer Cartan matrices (*The Triangle Grid*, section 3). | word length 16, 16, 14 |
| `mirror_groups_stellar.py` | Constellations that read [4,3,3] (signed permutations) and [4,3,4] (signed affine windows, period 7): positions within n stars equal the exact growth; leaving out one mirror gives each smaller group (*The Triangle Grid*, section 3). | 19 and 17 stars; about 3 minutes |
| `mirror_groups_adder.py` | Mirrors that add counters: four signed counters from (1, 1, 1, 1); mirror i negates its counter and hands it over unit by unit to its neighbours (c units each, from the integer Cartan matrix), one star per unit, so one mirror step is a chain of stars. Counted by mirror steps the positions equal the exact growth of [4,3,3], [4,3,4] and [4,3,6]; counted by stars they grow polynomially (*The Triangle Grid*, section 3). | 18, 15 and 13 mirror steps; up to 400 stars; about 90 s |
| `flat_meeting.py` | Does flat space meet itself? A flat structure is one loop (k = 2: a directed step or two mirrors). A step closes into a cycle of n copies only when its shift, done n times, comes back: no shift, [+c(X), -c(X)], at every length; shift s, [+c(X), -c(s(X))], never (every closed cycle fails); period 2 and 3 at multiples of 2 and 3. Two mirrors, [m(X), n(X)], close at every even length and carry no shift ([m(X), n(s(X))] the same); one mirror closes at once. M1-M7 held, as predicted (`results/flat_meeting.txt`; *Self-Duality*, section 21, "Steps and mirrors"; *Before and Together*, section 6). | up to 6 copies; seconds |

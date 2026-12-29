# Refers to: Finite and Infinite: Rules, Games and the Self, section 16 ("Fission in stars": the part checked "by
# computer under Eng's definition of execution, every diagram up to six stars"). The Stellogen part of that check is
# kept in the Stellar repository (checks/fission.sg), with its constellations, which are used here unchanged.
# Rebuilt on 29 Dec 2026: the script of 25 Dec 2026 was lost. Predictions are the document's statements and the
# notes of 25 Dec in fission.sg, written here before the run.
#
# Eng's definition (engine/eng_exec.py): stars are reusable, a star may connect to itself, only saturated correct
# diagrams count; here every diagram up to six star occurrences. A cell is (+cell F N), F its form, N its generation;
# a food portion for generation k is [(-cell F k) (+cell F k+1) (daughter (of F k))].
#
# Predictions:
#  X1. One cell (+cell a 0) and the portions for 0, 1, 2: one result, the lineage [(+cell a 3) (daughter (of a 0))
#      (daughter (of a 1)) (daughter (of a 2))]: three divisions, then it stops, since no portion fits generation 3.
#  X2. No food: the cell unchanged, (+cell a 0).
#  X3. A gap (portions 0 and 2): [(+cell a 1) (daughter (of a 0))], and portion 2 left over as it was.
#  X4. Another form, (f b): as X1 with a replaced by (f b).
#  X5. Two cells, (+cell a 0) and (+cell b 0), and one portion for generation 0: both divide (stars are reusable, so
#      the food does not run out): [(+cell a 1) (daughter (of a 0))] and [(+cell b 1) (daughter (of b 0))].
#  X6. Without the generation number, three portions [(-cell F) (+cell F) (daughter F)] and the cell (+cell a):
#      the portions close into rings of every size, each ring leaving as many formless daughters (here 1 to 6, the
#      size limit), so the result never ends (the search is cut at the size limit); and the cell disappears: no
#      result holds it.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, '..', 'engine', 'eng_exec.py')).read())
out = []; ok = {k: True for k in range(1, 7)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL X%d: %s' % (k, m))
Z = ('0',)
def n(k): return Z if k == 0 else ('s', n(k - 1))
def cell(form, k): return ('+', ('cell', form, n(k)))
def food(k): return [('-', ('cell', 'F', n(k))), ('+', ('cell', 'F', n(k + 1))), (None, ('daughter', ('of', 'F', n(k))))]
def daughter(form, k): return (None, ('daughter', ('of', form, n(k))))
def results(PHI, maxv=6):
    res, trunc = execute(PHI, maxv); return {c: m for c, m in res.items()}, trunc
def canon(stars): return sorted(canon_star(s) for s in stars)
def show(res): return ['[%s]' % ' '.join(c) for c in sorted(res)]
a, fb = ('a',), ('f', ('b',))

res, tr = results([[cell(a, 0)], food(0), food(1), food(2)])
exp = canon([[cell(a, 3), daughter(a, 0), daughter(a, 1), daughter(a, 2)]])
line('X1. %s (cut at the size limit: %s)' % (show(res), tr))
if sorted(res) != exp or tr: fail(1, 'lineage')
res, tr = results([[cell(a, 0)]])
line('X2. %s' % show(res))
if sorted(res) != canon([[cell(a, 0)]]): fail(2, 'no food')
res, tr = results([[cell(a, 0)], food(0), food(2)])
exp = canon([[cell(a, 1), daughter(a, 0)], food(2)])
line('X3. %s' % show(res))
if sorted(res) != exp: fail(3, 'gap')
res, tr = results([[cell(fb, 0)], food(0), food(1), food(2)])
exp = canon([[cell(fb, 3), daughter(fb, 0), daughter(fb, 1), daughter(fb, 2)]])
line('X4. %s' % show(res))
if sorted(res) != exp: fail(4, 'form')
res, tr = results([[cell(a, 0)], [cell(('b',), 0)], food(0)])
exp = canon([[cell(a, 1), daughter(a, 0)], [cell(('b',), 1), daughter(('b',), 0)]])
line('X5. %s' % show(res))
if sorted(res) != exp: fail(5, 'two cells')
plain = [('-', ('cell', 'F')), ('+', ('cell', 'F')), (None, ('daughter', 'F'))]
res, tr = results([[('+', ('cell', a))], plain, plain, plain])
sizes = sorted(len(c) for c in res)
holds_cell = [c for c in res if any('a' in r.replace('daughter', '') for r in c)]
line('X6. results: %d stars, %s; ray counts %s; cut at the size limit: %s; results holding the cell: %d'
     % (len(res), show(res), sizes, tr, len(holds_cell)))
formless = all(all(r.startswith('(daughter V') for r in c) for c in res)
if not (tr and formless and sizes == [1, 2, 3, 4, 5, 6] and not holds_cell): fail(6, 'rings')

line()
for k in range(1, 7): line('X%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'fission.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

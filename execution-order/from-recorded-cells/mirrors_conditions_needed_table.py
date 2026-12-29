# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4 (the tables this cell
# made).
# Kept verbatim from a recorded notebook cell (cell 305 of the session export, 27 Dec 2026).
# NOT standalone: it uses names that earlier cells left in memory. Kept so that the file it
# made (results/mirrors_conditions_needed.csv) has its code beside it. Paths are as they were then ('.cache/' = results/).

df_m.to_csv(os.path.join(C,'mirrors_conditions_needed.csv'),index=False)
hb_src = r'''
# Are conditions (a) and (b) still needed with mirrors? The late-clash constellation and the
# vanished-partner case (H2), each with a mirror (m Z) or (m shared variable) added to one star,
# both splits; Eng's execution with connecting neutral rays as mirrors; diagrams up to 6 stars.
import os
ns = {'__file__': os.path.join(os.path.dirname(os.path.abspath(__file__)), 'conditions_ab.py')}
exec(open(ns['__file__']).read(), ns)
def matchable(r1, r2):
    u, rn = ns['unify'], ns['ren']
    if r1[0] is None and r2[0] is None: return u(rn(r1[1], 'L'), rn(r2[1], 'R'), {}) is not None
    if r1[0] is None or r2[0] is None or r1[0] == r2[0]: return False
    return u(rn(r1[1], 'L'), rn(r2[1], 'R'), {}) is not None
ns['matchable'] = matchable
def P(s, h, *a): return (s, (h,) + tuple(a))
X = 'X'
base = {'late clash': [[P('-','q','Y'), P('+','p','Y')], [P('+','q',('f','X')), P('-','q',('a',))], [P('-','p',('a',))]],
        'vanished (H2)': [[P('+','a',X), P('+','b',X), P(None,'out',X)], [P('-','a',X), P('+','c',X), P('+','d',X)],
                          [P('-','b',X), P('-','c',X), P('-','d',('f',X))]]}
for nm, PHI in base.items():
    for k in range(3):
        for term in ('Z', 'Y' if nm == 'late clash' else 'X'):
            ph = [list(st) for st in PHI]; ph[k] = ph[k] + [(None, ('m', term))]
            for first in ([0, 1], [1, 2]):
                r = ns['check'](ph, first, N=6)
                print(nm, 'mirror (m %s) on star %s' % (term, 'AMB'[k]), 'first', first, '(a)', r['a'], '(b)', r['b'],
                      'same with counts', r['joint'] == r['staged'])
'''
open(os.path.join(C,'mirrors_conditions_needed.py'),'w').write(hb_src); print('saved')
# Refers to: Before and Together: Execution Order in Stellar Resolution, section 3, "Beyond single
# cases" (the counts behind the fusion-order tables).
# The fusion-order run (fusion_rerun.py) compares the three orders, all at once, A with M first and
# M with B first, as sets of result stars. Compared with multiplicities, 19 of its 639 judged cases
# with no ray of two possible partners and no failed diagram differ (results/fusion_rerun_results.json,
# inert4, plain_dict_same false, plain_keys_same true). This script finds out why. The helper that
# feeds a first-stage normal form to the second stage, as_constellation (engine/eng_exec.py), makes
# one star for each distinct result star and drops how often it occurs. Here the three orders are run
# again with each first-stage star repeated as often as it occurs ("kept").
# Predictions, written before the run:
#  K1. With the old helper, rerun now, exactly the same 19 of the 639 differ in counts.
#  K2. The 19 are exactly the cases among the 639 where a first stage (A with M, or M with B) gives
#      some star more than once.
#  K3. With first-stage stars kept, the three orders agree with multiplicities in all 708 judged cases
#      without competition and without a failed diagram (the 639, and the 69 where another ray has
#      two possible partners), the 19 included.
#  K4. The condition library (conditions_ab.py, which keeps one first-stage star per correct diagram)
#      gives the same counts all at once and staged, both splits, in each of the 19, with (a) and (b)
#      holding.
#  K5. Control: the sets of results do not change with the helper, in all 857 judged cases, and no
#      judged case starts to grow past four stars.
# Writes results/multiplicity_bookkeeping.csv (one row per judged case) and
# results/multiplicity_bookkeeping.txt (the verdicts and one worked case). Seconds.
import os, sys, json, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fusion_rerun as fr
D = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_draw.json')))
R = json.load(open(os.path.join(HERE, 'results', 'fusion_rerun_results.json')))
def tup(x):
    if isinstance(x, list): return tuple(tup(a) for a in x)
    return x
cases = [[[[(p, tup(t)) for p, t in st] for st in C] for C in case] for case in D['cases']]
I4 = R['inert4']
ns = fr.NS[False]
ex, asc = ns['execute'], ns['as_constellation']
def kept(res):
    out = []
    for c, n in sorted(res.items()):
        out += [asc({c: 1})[0]] * n
    return out
def run3(parts, feed, maxv=4):
    A, M, B = parts
    j, tj = ex(A + M + B, maxv)
    r1, t1 = ex(A + M, maxv); s1, u1 = ex(feed(r1) + B, maxv)
    r2, t2 = ex(M + B, maxv); s2, u2 = ex(A + feed(r2), maxv)
    return [j, s1, s2], (tj or t1 or u1 or t2 or u2), (r1, r2)
cab = {'__file__': os.path.join(HERE, 'conditions_ab.py')}
exec(open(cab['__file__']).read(), cab)
out = []
def line(s=''): out.append(s); print(s, flush=True)
rows = []; ok = {k: True for k in range(1, 6)}
saved19 = sorted(i for i, o in enumerate(I4) if o['status'] == 'judged' and fr.competition(ns, cases[i]) == 'none'
                 and not any(o['fails']) and o['plain_keys_same'] and not o['plain_dict_same'])
line('saved: %d cases of kind none, judged, no failed diagram, same sets, different counts' % len(saved19))
for i, o in enumerate(I4):
    if o['status'] != 'judged': continue
    parts = cases[i]; kind = fr.competition(ns, parts)
    old, told, (r1, r2) = run3(parts, asc)
    new, tnew, _ = run3(parts, kept)
    fails = any(o['fails'])
    rows.append(dict(case=i, kind=kind, failed_diagram=fails,
                     first_stage_max_mult=max(list(r1.values()) + list(r2.values()) + [0]),
                     old_sets_same=set(old[0]) == set(old[1]) == set(old[2]),
                     old_counts_same=old[0] == old[1] == old[2],
                     kept_sets_same=set(new[0]) == set(new[1]) == set(new[2]),
                     kept_counts_same=new[0] == new[1] == new[2],
                     sets_unchanged=all(set(a) == set(b) for a, b in zip(old, new)),
                     kept_grows=tnew, old_grows=told,
                     totals_old='/'.join(str(sum(x.values())) for x in old),
                     totals_kept='/'.join(str(sum(x.values())) for x in new)))
by = {r['case']: r for r in rows}
base = [r for r in rows if r['kind'] == 'none' and not r['failed_diagram']]
nocc = [r for r in rows if r['kind'] in ('none', 'other ray with two partners') and not r['failed_diagram']]
diff_old = sorted(r['case'] for r in base if not r['old_counts_same'])
mult = sorted(r['case'] for r in base if r['first_stage_max_mult'] >= 2)
line('judged %d; kind none without failed diagram %d; without competition or failed diagram %d'
     % (len(rows), len(base), len(nocc)))
line('K1: old helper, counts differ in %d: %s' % (len(diff_old), diff_old))
if diff_old != saved19: ok[1] = False; line('  FAIL K1: not the saved 19')
line('K2: a first stage gives a star more than once in %d: %s' % (len(mult), mult))
if mult != diff_old: ok[2] = False; line('  FAIL K2: not the same cases')
bad3 = [r['case'] for r in nocc if not r['kept_counts_same']]
line('K3: kept, counts differ in %d of %d: %s' % (len(bad3), len(nocc), bad3))
if bad3: ok[3] = False
bad4 = []
for i in diff_old:
    PHI = [C[0] for C in cases[i]]
    for first in ([0, 1], [1, 2]):
        c = cab['check'](PHI, first, 6)
        if not (c['a'] and c['b'] and c['joint'] == c['staged']): bad4.append((i, first, c['a'], c['b']))
line('K4: condition library on the 19, both splits: %d failures %s' % (len(bad4), bad4))
if bad4: ok[4] = False
bad5 = [r['case'] for r in rows if not r['sets_unchanged'] or r['kept_grows']]
line('K5: sets changed or growth past four stars with the kept helper in %d of %d: %s' % (len(bad5), len(rows), bad5))
if bad5: ok[5] = False
line('extra: of all %d judged cases, counts differ with the old helper in %d, with the kept helper in %d'
     % (len(rows), sum(not r['old_counts_same'] for r in rows), sum(not r['kept_counts_same'] for r in rows)))
line('extra: first-stage stars occurring more than once, by largest count, in the 19: %s'
     % dict(collections.Counter(by[i]['first_stage_max_mult'] for i in diff_old)))
if diff_old:
    i = diff_old[0]; A, M, B = cases[i]
    old, _, (r1, r2) = run3(cases[i], asc); new, _, _ = run3(cases[i], kept)
    show = lambda st: '[' + ', '.join(((p or '') + str(t)) for p, t in st) + ']'
    line(); line('Worked case %d: A = %s, M = %s, B = %s' % (i, show(A[0]), show(M[0]), show(B[0])))
    line('  A with M: %s' % r1); line('  M with B: %s' % r2)
    for name, x, y in zip(('all at once', 'A with M first', 'M with B first'), old, new):
        line('  %-15s old helper %s | kept %s' % (name, x, y))
line()
for k in range(1, 6): line('K%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'multiplicity_bookkeeping.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open(os.path.join(HERE, 'results', 'multiplicity_bookkeeping.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')

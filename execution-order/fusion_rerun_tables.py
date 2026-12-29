# Refers to: Before and Together: Execution Order in Stellar Resolution, section 3 (the fusion-order
# tables).
# Tables of the seed-2026 rerun (Self-Duality 21, fusion order): judged at four stars, loops that
# settle, neutral rays inert against connecting. Reads results/fusion_rerun_draw.json and
# results/fusion_rerun_results.json; writes results/fusion_rerun_kinds.json.
import os
import sys, importlib, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fusion_rerun as fr; importlib.reload(fr)
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'fusion_rerun_draw.json'))); R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'fusion_rerun_results.json')))
def tup(x):  # json turns tuples into lists; rebuild terms as tuples
    if isinstance(x, list): return tuple(tup(a) for a in x)
    return x
cases = [[[[(p, tup(t)) for p, t in st] for st in C] for C in case] for case in D['cases']]
kind_i = [fr.competition(fr.NS[False], c) for c in cases]
kind_n = [fr.competition(fr.NS[True], c) for c in cases]
I4, N4, S = R['inert4'], R['neutral4'], R['settle']

# Table 1: inert, judged completely at four stars
T1 = collections.defaultdict(lambda: [0, 0, 0]); kinds_in_judged = collections.Counter()
for i, o in enumerate(I4):
    if o['status'] != 'judged': continue
    kinds_in_judged[kind_i[i]] += 1
    comp = kind_i[i] == 'across'; clash = any(f > 0 for f in o['fails'])
    row = T1[(comp, clash)]; row[0] += 1; row[1] += (not o['plain_keys_same']); row[2] += (not o['verdict_same'])
print('TABLE 1 (inert, judged):', sum(r[0] for r in T1.values()))
for k in [(False, False), (False, True), (True, False), (True, True)]:
    print('  competition' if k[0] else '  no competition', '/ clash' if k[1] else '/ no clash', '-> count, order matters, verdict differs:', T1[k])
print('  kinds among judged:', dict(kinds_in_judged))

# Table 2: loop cases that settle
print('LOOPS:', collections.Counter(o['status'] for o in S.values()))
T2 = collections.defaultdict(lambda: [0, 0, 0, 0, 0])  # no clash same/differs, clash same/differs, verdict differs
for si, o in S.items():
    if o['status'] != 'settled': continue
    k = kind_i[int(si)]; row = T2[k]
    if o['fails_any']: row[2 if o['plain_keys_same'] else 3] += 1
    else: row[0 if o['plain_keys_same'] else 1] += 1
    row[4] += (not o['verdict_same'])
for k in ['none', 'other ray with two partners', 'with own copies only', 'across']:
    print('  ', k, 'no clash same/differs', T2[k][0], '/', T2[k][1], '| clash same/differs', T2[k][2], '/', T2[k][3], '| verdict differs', T2[k][4])

# Table 3: neutral inert vs neutral connecting
def col(res4, kinds):
    st = collections.Counter(o['status'] for o in res4)
    j = [i for i, o in enumerate(res4) if o['status'] == 'judged']
    nc = [i for i in j if kinds[i] != 'across' and not any(f > 0 for f in res4[i]['fails'])]
    om = sum(not res4[i]['plain_keys_same'] for i in nc)
    ce = sum(res4[i]['closed_exists'] for i in j)
    vd = [i for i in j if not res4[i]['verdict_same']]
    return dict(grows=st['grows'], too_slow=st['too slow'], judged=len(j), order_matters_no_comp_no_clash=f"{om} of {len(nc)}",
                closed_exists=f"{ce} of {len(j)}", verdict_differs=len(vd), verdict_differs_all_with_competition=all(kinds[i] == 'across' for i in vd))
print('TABLE 3 inert:', col(I4, kind_i)); print('TABLE 3 neutral:', col(N4, kind_n))
json.dump({'kind_inert': kind_i, 'kind_neutral': kind_n}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'fusion_rerun_kinds.json'), 'w'))
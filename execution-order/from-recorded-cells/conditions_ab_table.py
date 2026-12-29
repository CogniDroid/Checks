# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4 (the tables this cell
# made).
# Kept verbatim from a recorded notebook cell (cell 300 of the session export, 27 Dec 2026).
# NOT standalone: it uses names that earlier cells left in memory. Kept so that the file it
# made (results/conditions_ab_table.csv) has its code beside it. Paths are as they were then ('.cache/' = results/).

AB=[json.loads(l) for l in open(os.path.join(C,'conditions_ab_results.jsonl'))]
rows=[]
for r in AB:
    i=r['case']
    for split in ('AM_then_B','A_then_MB'):
        x=r[split]
        if x=='too slow': rows.append(dict(case=i+1,split=split,cls=cls(RI[i]),status='too slow')); continue
        rows.append(dict(case=i+1,split=split,cls=cls(RI[i]),status='done',ab=(x['a'] and x['b']),a=x['a'],b=x['b'],same_counts=x['same_counts'],same_sets=x['same_sets']))
dab=pd.DataFrame(rows)
print(dab.status.value_counts())
d=dab[dab.status=='done']
print(pd.crosstab([d.cls,d.ab],[d.same_counts]))
print(pd.crosstab([d.a,d.b],d.same_counts))
print('sets same but counts differ:', ((d.same_sets)&(~d.same_counts)).sum())
dab.to_csv(os.path.join(C,'conditions_ab_table.csv'),index=False)
# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4 (the tables this cell
# made).
# Kept verbatim from a recorded notebook cell (cell 303 of the session export, 27 Dec 2026).
# NOT standalone: it uses names that earlier cells left in memory. Kept so that the file it
# made (results/conditions_ab_mirrors_table.csv) has its code beside it. Paths are as they were then ('.cache/' = results/).

ABm=[json.loads(l) for l in open(os.path.join(C,'conditions_ab_mirrors.jsonl'))]
rows=[]
for r in ABm:
    i=r['case']
    for split in ('AM_then_B','A_then_MB'):
        x=r[split]
        base=dict(case=i+1,split=split,cls=cls(RN[i]),mirrors=r['mirrors'])
        if x=='too slow': rows.append(dict(base,status='too slow')); continue
        rows.append(dict(base,status='done',a=x['a'],b=x['b'],ab=x['a'] and x['b'],same_counts=x['same_counts'],same_sets=x['same_sets']))
dm=pd.DataFrame(rows)
print(dm.status.value_counts())
print(pd.crosstab([dm.cls,dm.status],dm.mirrors>0))
d=dm[dm.status=='done']
print(pd.crosstab([d.cls,d.mirrors>0,d.ab],d.same_counts))
print(pd.crosstab([d.a,d.b],d.same_counts))
dm.to_csv(os.path.join(C,'conditions_ab_mirrors_table.csv'),index=False)
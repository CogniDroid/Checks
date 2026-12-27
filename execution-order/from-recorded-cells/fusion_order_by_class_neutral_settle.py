# Refers to: Self-Duality and Half-Duality, section 21 (the tables this cell made).
# Kept verbatim from a recorded notebook cell (cell 296 of the session export, 27 Dec 2026).
# NOT standalone: it uses names that earlier cells left in memory. Kept so that the file it
# made (results/fusion_order_by_class_neutral_settle.csv) has its code beside it. Paths are as they were then ('.cache/' = results/).

S=[json.loads(l) for l in open(os.path.join(C,'fusion_rerun_neutral_settle.jsonl')) if l.strip()]
print(len(S), len({s['case'] for s in S}))
rows=[]
for s in S:
    i=s['case']; rays=[ray for part in cases[i] for st in part for ray in st]
    rows.append(dict(case=i+1,cls=cls(RN[i]),competition=K['kind_neutral'][i],mirrors=sum(1 for r in rays if m_neu(r,r)),
                     status=s['status'],late_clash=s.get('fails_any'),order_same=s.get('plain_keys_same'),verdict_same=s.get('verdict_same')))
ds=pd.DataFrame(rows); ds['comp']=ds.competition.map(lambda k:'none' if k=='none' else 'competition')
print(pd.crosstab([ds.cls,ds.comp],ds.status))
k=ds[ds.status=='settled']
print(pd.crosstab([k.cls,k.comp],[k.late_clash,k.order_same]))
print(pd.crosstab(k.cls,k.verdict_same))
print(pd.crosstab([k.cls,k.competition,k.mirrors>0],k.order_same))
ds.to_csv(os.path.join(C,'fusion_order_by_class_neutral_settle.csv'),index=False)
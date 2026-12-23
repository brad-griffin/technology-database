import pandas as pd, numpy as np
f=pd.read_csv('technology_database/family.csv'); svc=set(f[f.kind=='service'].family)
a=pd.read_csv('technology_database/archetype.csv'); proc=a[~a.family.isin(svc)]
e=pd.read_csv('processed_data/technology_database/example-parameter.csv',low_memory=False)
el=e[(e.parameter=='specific-energy-consumption')&(e.target=='electricity')&e.archetype.isin(proc.archetype)]
el=el[el.excluded.isna()&el['set-aside'].isna()&el['value-norm'].notna()]
el['v']=pd.to_numeric(el['value-norm'],errors='coerce'); el=el[el.v>0]
g=el.groupby('archetype').v
s=pd.DataFrame({'n':g.size(),'min':g.min(),'p25':g.quantile(.25),'med':g.median(),'p75':g.quantile(.75),'max':g.max()})
s['unit']=el.groupby('archetype')['unit-norm'].first()
s['spread']=s['max']/s['min']; s['iqr']=s.p75/s.p25
# largest gap in sorted log values
def gap(x):
    x=np.sort(np.log(x.values)); 
    return float(np.exp(np.max(np.diff(x)))) if len(x)>1 else 1
s['gap']=g.apply(gap)
s['family']=proc.set_index('archetype').family
c=s[(s.n>=3)&((s.spread>=2.5))].sort_values('spread',ascending=False)
pd.set_option('display.width',250)
print(len(s),'process archetypes with electricity;',len(c),'flagged')
print(c.round(3).to_string())
el.to_csv('/home/claude/el.csv',index=False)

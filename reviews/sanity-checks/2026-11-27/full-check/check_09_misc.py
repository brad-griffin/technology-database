"""Levelized energy part after the machine-drive split; filled against unfilled; SEC against efficiency; capture requests against captured CO2."""
from common_paths import *
import numpy as np
a=out('archetype.csv').set_index('archetype'); p=out('archetype-parameter.csv'); p['target']=p.target.fillna('')
p['c']=pd.to_numeric(p.central,errors='coerce'); q=p[p.grade!='not-applicable']
W=q.set_index(['archetype','parameter','target']).c; W=W[~W.index.duplicated()]
def V(k,par,t=''): return W.get((k,par,t),np.nan)
pr=rec('reference/energy-price.csv'); print(pr.columns.tolist()); pc=[c for c in pr.columns if 'price' in c or 'value' in c][0]; price=pr.set_index(pr.columns[0])[pc]; price=pd.to_numeric(price,errors='coerce')
print(price.dropna().round(2).to_dict())
sr=out('archetype-service-request.csv'); md=sr[sr['electricity-equivalent'].notna()].groupby('archetype')['electricity-equivalent'].sum()
rows=[]
for k in ['paper-machine','pulper_thermomechanical','kiln_dry-precalciner','flotation-cell_froth','reactor_haber-bosch-electrolytic','grinding-mill_ball','electric-arc-furnace','dryer_through-air']:
    sec=q[(q.archetype==k)&(q.parameter=='specific-energy-consumption')&~q.target.isin(['','fuel'])]
    e=sum(r.c*price.get(r.target,np.nan) for r in sec.itertuples())
    rows.append((k,V(k,'cost-levelized','calculated-incl-energy')-V(k,'cost-levelized','calculated'),e,e+md.get(k,0)*price.get('electricity',np.nan),md.get(k,0)))
print(pd.DataFrame(rows,columns=['k','lc energy part','carriers x price (post-split)','plus md electricity','md GJ']).round(3).to_string())
# filled vs unfilled
u=out('unfilled/archetype-parameter.csv'); u['target']=u.target.fillna(''); u['c']=pd.to_numeric(u.central,errors='coerce')
m=u.merge(p,on=['archetype','parameter','target'],how='left',suffixes=('_u','_f'))
print('unfilled rows',len(u),'absent from filled',m.c_f.isna().sum()-m.c_u.isna().sum())
d=m[(m.c_u.notna())&(m.c_f.notna())&((m.c_u-m.c_f).abs()>1e-6*m.c_u.abs().clip(lower=1e-12))]
print('sourced values changed between unfilled and filled:',len(d)); print(d.groupby(['parameter','rule-id_f'],dropna=False).size().sort_values(ascending=False).head(40).to_string())
d[['archetype','parameter','target','c_u','c_f','grade_f','rule-id_f']].to_csv('out_unfilled_vs_filled.csv',index=False)
x=d[(d['rule-id_f'].isna())&(d.grade_f=='sourced')]; x=x.assign(r=x.c_f/x.c_u); print('changed but still graded sourced with no rule:',len(x)); print(x[['archetype','parameter','target','c_u','c_f','r']].sort_values('r').head(25).to_string()); print(x[['archetype','parameter','target','c_u','c_f','r']].sort_values('r').tail(12).to_string())
# SEC vs efficiency on GJ archetypes
g=a[a['product-unit']=='GJ'].index; rows=[]
for k in g:
    s,e=V(k,'specific-energy-consumption'),V(k,'efficiency')
    if s==s and e==e and s>0:
        r=s*e/100
        if abs(r-1)>0.03: rows.append((k,s,e,r,a.loc[k,'family'],a.loc[k,'product']))
print('GJ archetypes where SEC x efficiency != 1 (>3%):',len(rows)); print(pd.DataFrame(rows,columns=['k','sec','eff','sec*eff','family','product']).round(3).to_string())
# co2-to-capture requests
c=sr[sr.request.str.contains('capture|CO2',case=False,na=False)]
print(c.request.value_counts().head(12).to_string())
cc=c[c.request.str.lower().str.contains('co2 to capture')]
for r in cc.itertuples():
    cap=V(r.archetype,'emissions-captured','co2'); 
    print(f'{r.archetype:55s} request {r.quantity:8.4f} {str(r.unit)[:22]:22s} captured {cap:8.4f} ratio {cap/r.quantity if r.quantity else np.nan:6.3f} node {str(r.node)[-28:]}')
ccs=[k for k in a.index if '_ccs-' in k]; print('ccs variants without a co2-to-capture request:',[k for k in ccs if k not in set(cc.archetype)])

"""Bounds, ordering, size identity, carrier sums, grade checks on archetype-parameter.csv."""
from common_paths import *
import numpy as np
a=out('archetype.csv').set_index('archetype'); p=out('archetype-parameter.csv'); 
p['target']=p.target.fillna('')
num=p[p.grade!='not-applicable'].copy()
for c in ['central','low','high']: num[c]=pd.to_numeric(num[c],errors='coerce')
print('== central NaN (not n/a):',num.central.isna().sum()); print(num[num.central.isna()].groupby('parameter').size())
o=num[(num.low>num.central*(1+1e-6))|(num.high<num.central*(1-1e-6))]
o=o[~((o.central<0))]
print('== low>central or high<central:',len(o)); print(o.groupby(['parameter','grade']).size().to_string())
o[['archetype','parameter','target','central','low','high','n','grade','rule-id']].to_csv('out_ordering.csv',index=False)
print('== negatives'); neg=num[num.central<0]; print(neg.groupby('parameter').size().to_string())
neg[['archetype','parameter','target','central','unit','grade','rule-id']].to_csv('out_negative.csv',index=False)
def P(par,tgt=''):
    d=num[(num.parameter==par)&(num.target==tgt)].set_index('archetype'); return d
cf=P('capacity-factor'); print('== CF >100 or <=0:'); print(cf[(cf.central>100)|(cf.central<=0)][['central','grade']])
print('CF high>100:',list(cf[cf.high>100].index)); print('CF <10:'); print(cf[cf.central<10][['central','low','high','grade','n']])
lt=P('lifetime'); print('== lifetime <5 or >60'); print(lt[(lt.central<5)|(lt.central>60)][['central','low','high','grade','n']])
ef=num[num.parameter=='efficiency']; x=ef[(ef.central>100)|(ef.central<=0)]
print('== efficiency >100 or <=0'); print(x[['archetype','target','central','low','high','grade','n']].to_string())
x=ef[(ef.central<=100)&(ef.high>100)]; print('eff high>100 with central<=100'); print(x[['archetype','target','central','low','high','grade','n']].to_string())
# size identity
cap=P('capacity'); ao=P('annual-output')
j=cap[['central','unit']].join(cf[['central']],rsuffix='_cf').join(ao[['central','unit']],rsuffix='_ao').join(a[['product-unit','type','family']])
def exp(r):
    u=r['unit']
    if u=='MW': return r['central']*r['central_cf']/100*8760*3.6
    if u=='kt/yr': return r['central']*1000*r['central_cf']/100
    return r['central']*r['central_cf']/100
j['expected']=j.apply(exp,axis=1); j['ratio']=j.central_ao/j.expected
bad=j[(j.ratio-1).abs()>0.02]
print('== capacity x CF != annual output (>2%):',len(bad),' missing cap/ao:',j.central.isna().sum(), j.central_ao.isna().sum()); print(bad[['central','unit','central_cf','central_ao','expected','ratio','type']].to_string())
print('archetypes with no capacity:',sorted(set(a.index)-set(cap.index)))
print(j.groupby(['unit','unit_ao','product-unit']).size())
# carrier sums
sec=num[num.parameter=='specific-energy-consumption']
tot=sec[sec.target==''].set_index('archetype').central
car=sec[~sec.target.isin(['','fuel'])].groupby('archetype').central.sum()
fuel=sec[sec.target=='fuel'].set_index('archetype').central
c=pd.DataFrame({'total':tot,'carriers':car,'fuel':fuel}); c['ratio']=c.carriers/c.total
bad=c[((c.ratio-1).abs()>0.02)|c.total.isna()|c.carriers.isna()]
print('== SEC carriers sum != total:',len(bad)); print(bad.to_string())
c.to_csv('out_sec_carrier_sum.csv')
print('archetypes with no SEC total row:',sorted(set(a.index)-set(sec.archetype)))
print('SEC n/a rows:',(p[(p.parameter=='specific-energy-consumption')].grade=='not-applicable').sum())
print('SEC targets:',sec.target.value_counts().to_string())

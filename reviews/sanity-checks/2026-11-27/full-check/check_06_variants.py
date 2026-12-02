"""CCS variants and efficient variants against their hosts."""
from common_paths import *
import numpy as np
a=out('archetype.csv').set_index('archetype'); p=out('archetype-parameter.csv'); p['target']=p.target.fillna('')
p['c']=pd.to_numeric(p.central,errors='coerce'); q=p[p.grade!='not-applicable']
hosts=rec('fill/host-archetype.csv'); print(hosts.columns.tolist(), hosts.status.value_counts(dropna=False).to_dict() if 'status' in hosts else '')
hosts=hosts[(hosts.get('status','active').fillna('active')=='active')].set_index('archetype').host
def V(k,par,tgt=''):
    r=q[(q.archetype==k)&(q.parameter==par)&(q.target==tgt)]
    return r.c.iloc[0] if len(r) else np.nan
W=q.set_index(['archetype','parameter','target']).c
W=W[~W.index.duplicated()]
def V(k,par,tgt=''):
    return W.get((k,par,tgt),np.nan)
cv=out('ccs-variant.csv')
ccs=[k for k in a.index if '_ccs-' in k]
print('ccs variants:',len(ccs),'with host record:',sum(k in hosts.index for k in ccs),'no host:',[k for k in ccs if k not in hosts.index])
rows=[]
for k in ccs:
    h=hosts.get(k)
    if h is None: continue
    r={'variant':k,'host':h}
    for par in ['capacity','capacity-factor','annual-output','lifetime']:
        r[par]=V(k,par)/V(h,par) if V(h,par) else np.nan
    for par in ['capex','opex-fixed','opex-variable','specific-energy-consumption']:
        r[par]=V(k,par)/V(h,par) if V(h,par) else np.nan
    r['lc']=V(k,'cost-levelized','calculated')/V(h,'cost-levelized','calculated')
    ht=V(h,'emissions-total','co2'); vt=V(k,'emissions-total','co2'); cap=V(k,'emissions-captured','co2'); r['host_tot']=ht; r['var_tot']=vt; r['captured']=cap
    r['net_check']=(vt+cap)/ht if ht else np.nan
    bio=V(h,'emissions-biomass','co2'); r['host_bio']=bio
    r['capt_frac']=cap/(ht+(bio if bio==bio else 0)) if ht==ht else np.nan
    r['share']=V(k,'share-to-capture'); 
    r['dE']=V(k,'specific-energy-consumption')-V(h,'specific-energy-consumption'); r['GJ_per_tCO2']=r['dE']/cap if cap else np.nan
    r['dCapex_per_tCO2']=(V(k,'capex')-V(h,'capex'))/cap if cap else np.nan
    rows.append(r)
d=pd.DataFrame(rows).set_index('variant'); d.to_csv('out_ccs_vs_host.csv')
print(d.round(3).drop(columns=['host']).to_string())
# efficient variants
ev=a[a.type=='efficient variant'].index
rows=[]
for k in ev:
    h=hosts.get(k)
    if h is None: rows.append({'variant':k,'host':None}); continue
    r={'variant':k,'host':h}
    for par in ['specific-energy-consumption','capex','opex-fixed','capacity','capacity-factor','annual-output','lifetime']:
        r[par]=V(k,par)/V(h,par) if V(h,par) else np.nan
    r['co2']=V(k,'emissions-total','co2')/V(h,'emissions-total','co2') if V(h,'emissions-total','co2') else np.nan
    r['eff']=V(k,'efficiency')/V(h,'efficiency') if V(h,'efficiency') else np.nan
    r['lc_e']=V(k,'cost-levelized','calculated-incl-energy')/V(h,'cost-levelized','calculated-incl-energy') if V(h,'cost-levelized','calculated-incl-energy') else np.nan
    r['unit_same']=a.loc[k,'product-unit']==a.loc[h,'product-unit']
    rows.append(r)
e=pd.DataFrame(rows).set_index('variant'); e.to_csv('out_efficient_vs_host.csv')
print('efficient variants:',len(e),'no host:',list(e[e.host.isna()].index))
x=e[(e['specific-energy-consumption']>=0.999)|(e.co2>1.001)|(e['capacity']-1).abs().gt(0.001)|(e['capacity-factor']-1).abs().gt(0.001)|(e['specific-energy-consumption']<0.5)]
print('variant not better / size differs / saving>50%:'); print(x.round(3).to_string())
x=e[(e.capex<0.98)&(e['specific-energy-consumption']<0.98)]; print('cheaper AND more efficient than host:'); print(x.round(3)[['host','specific-energy-consumption','capex','opex-fixed','lc_e']].to_string())
# moderate vs strong ordering
for k in ev:
    if k.endswith('_efficiency-strong'):
        m=k.replace('_efficiency-strong','_efficiency-moderate')
        if m in a.index:
            s1,s2=V(k,'specific-energy-consumption'),V(m,'specific-energy-consumption')
            if s1>=s2: print('STRONG not below MODERATE:',k,s1,s2)
            c1,c2=V(k,'capex'),V(m,'capex')
            if c1<c2: print('strong cheaper than moderate:',k,c1,c2)

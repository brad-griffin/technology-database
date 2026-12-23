"""Combustion CO2 vs fuel x emission factor; CCS variants vs hosts; efficient variants vs hosts."""
from common_paths import *
import numpy as np
a=out('archetype.csv').set_index('archetype'); p=out('archetype-parameter.csv'); p['target']=p.target.fillna('')
p['c']=pd.to_numeric(p.central,errors='coerce'); q=p[p.grade!='not-applicable']
EF={'natural-gas':0.0500,'coal':0.090,'coke':0.107,'petroleum-coke':0.0855,'diesel':0.0699,'oil':0.0735,'refinery-gas':0.055,'coke-oven-gas':0.0405,'blast-furnace-gas':0.26,'gasoline':0.0675,'propane':0.0606,'waste-fuel':0.08,'process-off-gas':0.055,'by-product-gas':0.055}
BIO={'biomass','black-liquor','charcoal','bioliquid','biogas'}; NON={'electricity','steam','heat','hydrogen','solar','geothermal','nuclear','waste-heat'}
sec=q[q.parameter=='specific-energy-consumption']
rows=[]
for k,g in sec.groupby('archetype'):
    car=g[~g.target.isin(['','fuel','not-stated','component'])].set_index('target').c
    exp=sum(v*EF[t] for t,v in car.items() if t in EF); unk=[t for t in car.index if t not in EF and t not in BIO and t not in NON]
    fuelrow=g[g.target=='fuel'].c; fossil=sum(v for t,v in car.items() if t in EF)
    rows.append((k,exp,fossil,';'.join(f'{t}={v:.3g}' for t,v in car.items()),';'.join(unk), fuelrow.iloc[0] if len(fuelrow) else np.nan))
e=pd.DataFrame(rows,columns=['archetype','expected','fossil','carriers','unknown','fuelrow']).set_index('archetype')
def P(par,tgt=''):
    return q[(q.parameter==par)&(q.target==tgt)].set_index('archetype').c
e['comb']=P('emissions-combustion','co2'); e['proc']=P('emissions-process','co2'); e['tot']=P('emissions-total','co2'); e['capt']=P('emissions-captured','co2')
e['grade']=q[(q.parameter=='emissions-combustion')&(q.target=='co2')].set_index('archetype').grade
e['rule']=q[(q.parameter=='emissions-combustion')&(q.target=='co2')].set_index('archetype')['rule-id']
e=e.join(a[['type','family','product-unit']]); e['r']=e.comb/e.expected
e.to_csv('out_emissions_vs_fuel.csv')
x=e[(e.expected>1e-4)&e.comb.notna()&(((e.r-1).abs()>0.25))&~e.index.str.contains('_ccs-')]
print('combustion CO2 vs fuel x EF off by >25% (non-CCS):',len(x)); print(x.sort_values('r')[['expected','comb','r','proc','tot','grade','rule','carriers','family']].to_string())
x=e[(e.expected<1e-6)&(e.comb>1e-3)]; print('combustion CO2 with no fossil carrier:'); print(x[['comb','carriers','fuelrow','grade','rule']].to_string())
x=e[(e.expected>1e-3)&((e.comb.isna())|(e.comb==0))]; print('fossil carrier but zero/missing combustion CO2:'); print(x[['expected','comb','proc','tot','carriers','type']].to_string())
# total = comb + proc
e['sumparts']=e.comb.fillna(0)+e.proc.fillna(0)
x=e[e.tot.notna()&((e.tot-e.sumparts).abs()>0.02*e.tot.abs().clip(lower=1e-6))&~e.index.str.startswith('capture-unit')]
print('total != combustion+process:',len(x)); print(x[['comb','proc','tot','sumparts','capt','type']].to_string())
print('fuel row vs fossil+bio carriers:')

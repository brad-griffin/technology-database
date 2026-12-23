"""Grade propagation, levelized-cost recomputation, capex/opex sanity."""
from common_paths import *
import numpy as np, re
a=out('archetype.csv').set_index('archetype'); p=out('archetype-parameter.csv'); p['target']=p.target.fillna('')
order=['sourced','converted','identity','estimated','proxy','guess']
rk={g:i for i,g in enumerate(order)}
# grade propagation from the inputs text
bad=[]
for i,r in p[p.inputs.notna()&p.grade.isin(order)].iterrows():
    gs=re.findall(r'\b(sourced|converted|identity|estimated|proxy|guess)\b',str(r.inputs))
    if gs:
        w=max(rk[g] for g in gs)
        if w>rk[r.grade]: bad.append((r.archetype,r.parameter,r.target,r.grade,order[w],r['rule-id'],str(r.inputs)[:160]))
b=pd.DataFrame(bad,columns=['archetype','parameter','target','grade','worst-input','rule','inputs'])
print('rows graded better than an input named in `inputs`:',len(b)); print(b.groupby(['rule','grade','worst-input']).size().sort_values(ascending=False).head(40).to_string())
b.to_csv('out_grade_propagation.csv',index=False)
# sourced with n=0 / filled with n>0
print('sourced n==0:',((p.grade=='sourced')&(p.n==0)).sum(),' non-sourced n>0:'); print(p[(p.grade!='sourced')&(p.n>0)].groupby(['grade','rule-id']).size().to_string())
print('grade NaN:',p.grade.isna().sum())
# levelized recompute
def P(par,tgt=''):
    d=p[(p.parameter==par)&(p.target==tgt)&(p.grade!='not-applicable')].set_index('archetype'); return pd.to_numeric(d.central,errors='coerce')
capex=P('capex'); fom=P('opex-fixed'); vom=P('opex-variable'); cf=P('capacity-factor'); life=P('lifetime'); lc=P('cost-levelized','calculated'); lce=P('cost-levelized','calculated-incl-energy')
d=pd.DataFrame({'capex':capex,'fom':fom,'vom':vom,'cf':cf,'life':life,'lc':lc,'lce':lce})
crf=0.08/(1-(1.08)**(-d.life)); d['calc']=(d.capex*crf+d.fom.fillna(0))/(d.cf/100)+d.vom.fillna(0); d['r']=d.lc/d.calc
print('levelized recompute: n',d.r.notna().sum(),'off >1%:',((d.r-1).abs()>0.01).sum()); print(d[(d.r-1).abs()>0.01].to_string())
print('no calculated LC:',list(d[d.lc.isna()].index)); print('no incl-energy LC:',d.lce.isna().sum())
print('capex missing:',list(d[d.capex.isna()].index)); print('capex<=0:',list(d[d.capex<=0].index)); print('fom missing',list(d[d.fom.isna()].index))
print('multi capex rows:'); print(p[(p.parameter=='capex')].groupby('archetype').size().loc[lambda s:s>1])
d['fom_share']=d.fom/d.capex
print('fixed O&M share of capex >30% or <0.3%:'); print(d[(d.fom_share>0.30)|(d.fom_share<0.003)][['capex','fom','fom_share']].join(a[['family','type']]).to_string())
d.to_csv('out_levelized.csv')

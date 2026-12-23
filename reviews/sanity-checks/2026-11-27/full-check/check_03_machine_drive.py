"""Machine-drive split: does total = carriers + electricity taken by requests? Any double count?"""
from common_paths import *
import numpy as np
a=out('archetype.csv').set_index('archetype'); p=out('archetype-parameter.csv'); p['target']=p.target.fillna('')
sr=out('archetype-service-request.csv'); up=out('unfilled/archetype-parameter.csv'); up['target']=up.target.fillna('')
md=sr[sr['electricity-equivalent'].notna()]
print('machine-drive request rows:',len(md),'archetypes:',md.archetype.nunique()); print(md.request.value_counts().to_string())
print(md.unit.str.replace(r' per .*','',regex=True).value_counts())
eq=md.groupby('archetype')['electricity-equivalent'].sum()
sec=p[(p.parameter=='specific-energy-consumption')&(p.grade!='not-applicable')].copy(); sec['central']=pd.to_numeric(sec.central,errors='coerce')
tot=sec[sec.target==''].set_index('archetype').central
car=sec[~sec.target.isin(['','fuel'])].groupby('archetype').central.sum()
el=sec[sec.target=='electricity'].set_index('archetype').central
c=pd.DataFrame({'total':tot,'carriers':car,'elec':el,'md':eq}).fillna({'md':0})
c['recon']=(c.carriers+c.md)/c.total
c['type']=a.type; c['family']=a.family
c.to_csv('out_md_recon.csv')
x=c[c.md>0]
print('with md: recon stats',x.recon.describe().to_string())
print('md archetypes where total != carriers+md (>2%):'); print(x[(x.recon-1).abs()>0.02].to_string())
y=c[(c.md==0)&((c.carriers/c.total-1).abs()>0.02)]
print('no md, carriers != total:'); print(y.to_string())
print('md share of original electricity: ', (x.md/(x.md+x.elec)).describe().to_string())
# compare with unfilled electricity (pre-split?)
uel=up[(up.parameter=='specific-energy-consumption')&(up.target=='electricity')].set_index('archetype'); uel=pd.to_numeric(uel.central,errors='coerce')
z=pd.DataFrame({'filled_el':el,'unfilled_el':uel,'md':eq}).dropna(subset=['filled_el','unfilled_el'])
z['md']=z.md.fillna(0); z['d']=(z.filled_el+z.md)/z.unfilled_el
print('unfilled electricity is pre-split? ratio (filled+md)/unfilled:',z[z.md>0].d.describe().to_string())
print((z[z.md>0].filled_el/z[z.md>0].unfilled_el).describe().to_string())
# CCS variants
cc=[k for k in x.index if '_ccs-' in k]
print('ccs variants with md:',len(cc))
hosts=rec('fill/host-archetype.csv').set_index('archetype').host
for k in cc:
    hst=hosts.get(k); print(k,'| host',hst,'| md',round(x.md[k],4),'host md',round(c.md.get(hst,np.nan),4),'| elec',x.elec[k],'host elec',c.elec.get(hst))
ccn=[k for k in a.index if '_ccs-' in k and k not in x.index]
print('ccs variants w/o md whose host has md:',[(k,hosts.get(k)) for k in ccn if c.md.get(hosts.get(k),0)>0])
# request quantity vs elec-equiv x eff
md2=md.copy(); md2['eff']=md2.quantity/md2['electricity-equivalent']; print(md2.groupby('request').eff.describe().to_string())
# nodes requested: exist + have a provider
ap=out('archetype-application.csv'); prov=set(ap.node)
import re
secmap=rec('reference/machine-drive-request.csv'); print(secmap.columns.tolist()); print(secmap['apply'].value_counts()); 
print('rulings for archetypes not in db:',set(secmap.archetype)-set(a.index)); 
proc=a[(a['product-unit']!='GJ')].index
print('archetypes with electricity but no ruling row:',len([k for k in el.index if k not in set(secmap.archetype)]))
print([k for k in el.index if k not in set(secmap.archetype)][:60])

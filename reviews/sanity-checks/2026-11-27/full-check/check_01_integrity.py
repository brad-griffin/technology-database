"""Referential integrity, bounds, ordering, and size-consistency checks."""
from common_paths import *
import numpy as np
a=out('archetype.csv'); p=out('archetype-parameter.csv'); sp=out('archetype-secondary-parameter.csv')
fl=out('archetype-flow.csv'); sr=out('archetype-service-request.csv'); ap=out('archetype-application.csv')
h=out('cims-hierarchy.csv'); ht=out('cims-hierarchy_technology.csv'); cov=out('coverage.csv')
ex=out('example.csv'); sl=out('source-list.csv'); cv=out('ccs-variant.csv'); cb=out('carbon-balance-check.csv')
K=set(a.archetype); H=set(h.branch)
print('archetypes',len(a),'dupes',a.archetype.duplicated().sum())
for nm,d in [('param',p),('sec-param',sp),('flow',fl),('svc-req',sr),('application',ap),('coverage',cov),('ccs-variant',cv),('carbon',cb),('alt-carrier',out('archetype-alternative-carrier.csv')),('sector-cop',out('archetype-sector-cop.csv')),('sector-size',out('archetype-sector-size.csv')),('levelized',out('levelized-check.csv'))]:
    miss=set(d.archetype.dropna())-K
    print(nm,'unknown archetypes:',sorted(miss)[:10], '| archetypes absent from table:',len(K-set(d.archetype)))
print('example archetypes unknown:',sorted(set(ex.archetype.dropna())-K-{'(none)'})[:20])
print('ccs hosts unknown', set(cv.host)-K)
# nodes
print('application nodes not in hierarchy:',sorted(set(ap.node)-H)[:10])
print('hier-tech technologies unknown:',sorted(set(ht.technology.dropna())-K)[:10])
print('hier-tech branches not in hier:',len(set(ht.branch)-H))
srn=sr.node.dropna().unique()
import fnmatch
bad=[n for n in srn if '<sector>' in n and n not in H and not any(fnmatch.fnmatchcase(x,n) for x in H)]
print('svc-req nodes not in hierarchy:',bad[:20])
# application vs hier-tech consistency
s1=set(zip(ap.archetype,ap.node)); s2=set(zip(ht.technology.dropna(),ht[ht.technology.notna()].branch))
print('application not in hier-tech',len(s1-s2),list(s1-s2)[:5],'| hier-tech not in application',len(s2-s1),list(s2-s1)[:5])
# archetype applies-to vs application
noapp=a[~a.archetype.isin(ap.archetype)]
print('archetypes with no application:',len(noapp)); print(noapp.type.value_counts().to_dict())
print('  no-connection text in applies-to:',(noapp['applies-to'].astype(str).str.contains('no connection')).sum())
x=a[a.archetype.isin(ap.archetype) & a['applies-to'].astype(str).str.contains('no connection')]
print('  has application but says no connection:',list(x.archetype))
print('reference/component WITH application:',list(a[a.type.isin(['reference','component'])&a.archetype.isin(ap.archetype)].archetype))
print('non-ref w/o application:',list(noapp[~noapp.type.isin(['reference','component'])].archetype))
# sources
S=set(sl['source-id'])
def ids(s):
    return [t.strip() for t in str(s).replace(',',';').split(';') if t.strip() and t.strip()!='nan']
missing=set()
for v in p.sources.dropna().unique():
    for t in ids(v):
        if t not in S: missing.add(t)
print('param sources not in source-list:',sorted(missing)[:20],len(missing))
print('example sources not in source-list:',sorted(set(ex['source-id'].dropna())-S)[:20])
print('svc-req source-ids not in source list:',sorted({t for v in sr['source-id'].dropna() for t in ids(v)}-S)[:30])
# n-examples
print('archetypes with n-examples 0:',(a['n-examples']==0).sum())
exc=ex[ex.archetype!='(none)'].groupby('archetype').size()
m=a.set_index('archetype')['n-examples']
d=(m-exc.reindex(m.index).fillna(0))
print('n-examples != example.csv count:',(d!=0).sum(), d[d!=0].head(10).to_dict())

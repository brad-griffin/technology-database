"""Node-level consistency: product and unit per node, sibling spreads, request units against providers, nodes with no provider, circular requests."""
from common_paths import *
import numpy as np, fnmatch, re
a=out('archetype.csv').set_index('archetype'); p=out('archetype-parameter.csv'); p['target']=p.target.fillna('')
p['c']=pd.to_numeric(p.central,errors='coerce'); q=p[p.grade!='not-applicable']
ap=out('archetype-application.csv'); sr=out('archetype-service-request.csv'); h=out('cims-hierarchy.csv')
print(ap.via.value_counts().head(), ap.note.notna().sum())
ap=ap.join(a[['product','product-unit','type']],on='archetype')
g=ap.groupby('node').agg(n=('archetype','count'),units=('product-unit',lambda s:'|'.join(sorted(set(s)))),products=('product',lambda s:'|'.join(sorted(set(map(str,s))))))
mu=g[g.units.str.contains(r'\|')]; print('nodes with >1 product unit:',len(mu)); print(mu.to_string())
mp=g[g.products.str.contains(r'\|')&~g.units.str.contains(r'\|')]; print('nodes with >1 product name (same unit):',len(mp)); print(mp.head(80).to_string())
W=q.set_index(['archetype','parameter','target']).c; W=W[~W.index.duplicated()]
def V(k,par,tgt=''): return W.get((k,par,tgt),np.nan)
rows=[]
for node,d in ap.groupby('node'):
    for par in ['specific-energy-consumption','capex','lifetime','capacity','capacity-factor','opex-fixed']:
        v=pd.Series({k:V(k,par) for k in d.archetype}).dropna(); v=v[v>0]
        if len(v)>=2:
            rows.append((node,par,len(v),v.min(),v.median(),v.max(),v.max()/v.min(),v.idxmin(),v.idxmax()))
s=pd.DataFrame(rows,columns=['node','par','n','min','median','max','spread','argmin','argmax']); s.to_csv('out_node_spread.csv',index=False)
for par,thr in [('specific-energy-consumption',8),('capex',30),('lifetime',4),('capacity',200),('capacity-factor',3)]:
    x=s[(s.par==par)&(s.spread>thr)].sort_values('spread',ascending=False)
    print(f'== {par}: nodes with max/min > {thr}:',len(x)); print(x.head(30).to_string())
# service requests: provider check
prov=ap.groupby('node').agg(units=('product-unit',lambda s:'|'.join(sorted(set(s)))),n=('archetype','count'))
H=set(h.branch)
def expand(node,arch):
    if node in H: return [node]
    if '*' in node: return [x for x in H if fnmatch.fnmatchcase(x,node)]
    return []
norows=[];unitrows=[]
for i,r in sr.iterrows():
    nodes=expand(str(r.node),r.archetype)
    if not nodes: norows.append((r.archetype,r.request,r.node,'node not found')); continue
    for n in nodes:
        if n not in prov.index: norows.append((r.archetype,r.request,n,'no providing archetype'))
        else:
            u=str(r.unit); pu=prov.units[n]
            m=re.match(r'^\s*([^\s/]+(?:\s[^\s/]+)*?)\s*(?:/| per )',u)
            unitrows.append((r.archetype,r.request,n,u,pu))
nr=pd.DataFrame(norows,columns=['archetype','request','node','problem']); print('requests to nodes with no provider:',len(nr)); print(nr.groupby(['node','problem']).archetype.agg(lambda s:f'{len(s)}: '+', '.join(list(s)[:4])).to_string())
ur=pd.DataFrame(unitrows,columns=['archetype','request','node','req-unit','provider-unit']); ur['lead']=ur['req-unit'].str.replace(r'\s*(/| per ).*','',regex=True)
print(ur.groupby(['lead','provider-unit']).size().to_string())
ur.to_csv('out_request_units.csv',index=False)
# circular: archetype requests a node it serves; or 2-cycles
serves=ap.groupby('archetype').node.apply(set).to_dict()
edges=set()
for i,r in sr.iterrows():
    for n in expand(str(r.node),r.archetype):
        if n in serves.get(r.archetype,set()) and (r.quantity or 0)>0: print('SELF-REQUEST:',r.archetype,r.request,n,r.quantity)
        edges.add((r.archetype,n))
node_arch=ap.groupby('node').archetype.apply(set).to_dict()
import collections
G=collections.defaultdict(set)
for k,n in edges:
    for k2 in node_arch.get(n,()): G[k].add(k2)
cyc=set()
for k in G:
    for k2 in G[k]:
        if k in G.get(k2,()) and k<k2: cyc.add((k,k2))
print('2-cycles (A requests a node B serves and B requests a node A serves):',len(cyc)); print(sorted(cyc)[:40])
neg=sr[sr.quantity<0]; print('negative requests:',len(neg)); print(neg[['archetype','request','node','quantity','unit']].to_string())
print('zero requests:',(sr.quantity==0).sum())

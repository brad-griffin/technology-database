"""Workbook against the CSVs: every numeric column that maps cleanly to a parameter is compared."""
from common_paths import *
import numpy as np, openpyxl, warnings
warnings.filterwarnings('ignore')
wb=openpyxl.load_workbook(f'{OUT}/technology-database.xlsx',read_only=True,data_only=True)
def sheet(name):
    rows=list(wb[name].iter_rows(values_only=True)); hdr=rows[3]
    d=pd.DataFrame(rows[5:],columns=[str(h) if h is not None else f'_{i}' for i,h in enumerate(hdr)])
    d=d[d.archetype.notna()]; return d
a=out('archetype.csv').set_index('archetype'); p=out('archetype-parameter.csv'); p['target']=p.target.fillna('')
p['c']=pd.to_numeric(p.central,errors='coerce'); W=p[p.grade!='not-applicable'].set_index(['archetype','parameter','target']).c; W=W[~W.index.duplicated()]
A=sheet('archetypes'); print('archetypes sheet rows',len(A),'unique',A.archetype.nunique(),'not in csv',set(A.archetype)-set(a.index),'missing',len(set(a.index)-set(A.archetype)))
print([c for c in A.columns][:153])
def cmp(d,col,par,tgt=''):
    if col not in d.columns: print('no column',col); return
    bad=0;n=0;ex=[]
    for k,v in zip(d.archetype,d[col]):
        try: v=float(v)
        except: continue
        c=W.get((k,par,tgt),np.nan); n+=1
        if c!=c or abs(v-c)>1e-3*max(abs(c),1e-9): bad+=1; ex.append((k,v,c))
    print(f'{col:40s} vs {par}:{tgt}  compared {n}  differ {bad}', ex[:4])
for col,par,t in [('capex','capex',''),('opex-fixed','opex-fixed',''),('opex-variable','opex-variable',''),('lifetime','lifetime',''),('capacity','capacity',''),('capacity-factor','capacity-factor',''),('annual-output','annual-output',''),('efficiency','efficiency',''),('specific-energy-consumption','specific-energy-consumption',''),('energy-delivered','specific-energy-consumption',''),('cost-levelized_calculated','cost-levelized','calculated'),('cost-levelized_calculated-incl-energy','cost-levelized','calculated-incl-energy')]:
    cmp(A,col,par,t)
E_=sheet('energy-requests'); print([c for c in E_.columns if not c.endswith(('_low','_high','_n'))])
for col in ['electricity','natural-gas','coal','fuel','steam','biomass']:
    cmp(E_,col,'specific-energy-consumption',col)
M=sheet('emissions-produced'); 
for col,par,t in [('total_co2','emissions-total','co2'),('combustion_co2','emissions-combustion','co2'),('process_co2','emissions-process','co2'),('captured_co2','emissions-captured','co2')]:
    cmp(M,col,par,t)
S=sheet('service-requests'); print([c for c in S.columns if not c.endswith(('_low','_high','_n'))][:60])
sr=out('archetype-service-request.csv'); md=sr[sr['electricity-equivalent'].notna()].groupby('archetype')['electricity-equivalent'].sum()
if 'machine-drive-electricity' in S.columns:
    x=S.drop_duplicates('archetype').set_index('archetype')['machine-drive-electricity']; x=pd.to_numeric(x,errors='coerce').dropna()
    j=pd.DataFrame({'wb':x,'csv':md}); print('md electricity: wb n',x.notna().sum(),'csv n',len(md),'differ',((j.wb-j.csv).abs()>1e-3*j.csv.abs()).sum(), 'only one side',j.isna().any(axis=1).sum())
st=pd.to_numeric(S.drop_duplicates('archetype').set_index('archetype')['steam'],errors='coerce').dropna()
stc=W.xs('specific-energy-consumption',level=1).xs('steam',level=1)
j=pd.DataFrame({'wb':st,'csv':stc}); print('steam request vs SEC steam: differ',((j.wb-j.csv).abs()>1e-3*j.csv.abs()).sum(),'only wb',j.csv.isna().sum(),'only csv',j.wb.isna().sum()); print(j[(j.wb-j.csv).abs()>1e-3*j.csv.abs()].head(8), j[j.isna().any(axis=1)].head(8))
print('---- refined: rows whose workbook product-unit equals the CSV product unit, family not heat-supply')
B=A[A.archetype.isin(a.index)].copy(); B['pu']=B.archetype.map(a['product-unit']); B['fam']=B.archetype.map(a.family)
B=B[(B['product-unit']==B.pu)&(B.fam!='heat-supply')].drop_duplicates('archetype')
print('rows',len(B))
for col,par,t in [('capex','capex',''),('opex-fixed','opex-fixed',''),('opex-variable','opex-variable',''),('lifetime','lifetime',''),('capacity-factor','capacity-factor',''),('annual-output','annual-output',''),('efficiency','efficiency',''),('energy-delivered','specific-energy-consumption',''),('cost-levelized_calculated','cost-levelized','calculated')]:
    cmp(B,col,par,t)
E2=E_[E_.archetype.isin(B.archetype)].drop_duplicates('archetype'); cmp(E2,'electricity','specific-energy-consumption','electricity'); cmp(E2,'natural-gas','specific-energy-consumption','natural-gas')
M2=M[M.archetype.isin(B.archetype)].drop_duplicates('archetype'); cmp(M2,'total_co2','emissions-total','co2')

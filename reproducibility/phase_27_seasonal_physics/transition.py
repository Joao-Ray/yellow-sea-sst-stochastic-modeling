"""Explore how the two definitions covary with upper-ocean evolution at fixed Bohai sites."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
a=np.load('spring_fields.npz')
u=pd.read_csv('panel.csv.gz').query('region=="Bohai" and season=="MAM"').sort_values(['year','cell'])
assert np.array_equal(u.cell,np.tile(a['cell'],10))
o=np.load(__import__('sys').argv[1])
def months(field,start,end):
    return field.reshape(10,12,651)[:,start:end,a['cell']].mean(1).ravel()
# Month zero is December. Compare February with May.
for k,x in [('mld',o['mld']),('delta9',o['t0.494']-o['t9.573'])]:
    u[k+'_change']=months(x,5,6)-months(x,2,3)
u['inside']=a['fields'][1,0,20:].ravel()
u['diff']=u.memory-u.inside
def partial(w,k,y):
    d=rankdata(w[['depth','km',k,y]],axis=0)
    x=np.c_[np.ones(len(w)),d[:,:2]]
    r=d[:,2:]-x@np.linalg.lstsq(x,d[:,2:],rcond=None)[0]
    return np.corrcoef(r.T)[0,1]
rows=[]
for k in ['mld','delta9','mld_change','delta9_change']:
    w=u.dropna(subset=[k])
    for y in ['memory','inside','diff','skill']:
        vals=[partial(p,k,y) for year,p in w.groupby('year')]
        rows.append([k,y,w.cell.nunique(),w[k].median(),np.median(vals),sum(v>0 for v in vals),*vals])
pd.DataFrame(rows,columns=['field','outcome','cells','median_field','median_partial','positive',*range(2016,2026)]).to_csv('transition.csv',index=False,float_format='%.7g')
def centre(z):
    return z-z.mean(1,keepdims=True)-z.mean(0)+z.mean()
vals=[]
for k in ['mld','delta9','mld_change','delta9_change']:
    w=u.dropna(subset=[k])
    for y in ['memory','inside','diff','skill']:
        p=[w.pivot(index='year',columns='cell',values=col).values for col in (k,y)]
        vals.append([k,y,np.corrcoef(*[centre(z).ravel() for z in p])[0,1]])
pd.DataFrame(vals,columns=['field','outcome','within_r']).to_csv('transition_within.csv',index=False)
u.groupby('cell')[['diff','delta9','mld_change']].median().join(pd.read_csv('../phase_26_sst_validation/analysis/geography.csv')[['lon','lat']]).to_csv('spring_map.csv')

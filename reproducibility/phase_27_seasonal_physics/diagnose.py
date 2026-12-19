"""Exploratory physical covariates, kept entirely outside the prediction stage."""
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata

g=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv')
o=np.load(sys.argv[1])
b=np.load('../phase_16/glorys_shelf_2024.npz')
iy,ix=[abs(b[k][:,None]-o[k]).argmin(0) for k in ['y','x']]
for k,ref in [('mld',b['mlotst']),('t0.494',b['sst'][7]),('t40.344',b['thetao'])]:
    np.testing.assert_allclose(o[k][o['months']=='2024-08'][0],ref[iy,ix],atol=2e-6,equal_nan=True)
assert np.array_equal(o['months'],pd.date_range('2015-12-01',periods=120,freq='MS').strftime('%Y-%m'))
def seasonal(x):
    return x.reshape(40,3,651).mean(1)
tkeys=sorted([k for k in o if k.startswith('t')],key=lambda k:float(k[1:]))
z=np.array([float(k[1:]) for k in tkeys])
temp=np.stack([o[k] for k in tkeys],1)
gradient=-np.diff(temp,axis=1)/np.diff(z)[None,:,None]
# Only use complete profiles to avoid different search depths.
peak=np.max(gradient,axis=1)
mid=((z[1:]+z[:-1])/2)[np.argmax(gradient,axis=1)]
data=dict(mld=seasonal(o['mld']),delta9=seasonal(temp[:,0]-temp[:,2]),
          delta40=seasonal(temp[:,0]-temp[:,-1]),t40=seasonal(temp[:,-1]),
          max_gradient=seasonal(peak),peak_depth=seasonal(np.where(peak>0,mid,np.nan)))
weather=np.load('era5.npz')
dt=pd.to_datetime(weather['time'])
assert len(dt)==160 and (dt.month==np.tile(np.repeat([1,4,7,10],4),10)).all()
for key in ['wind','heat']:
    data[key]=weather[key].reshape(40,4,651).mean(1)
panel=pd.read_csv('maps.csv.gz').query('season!="ANN"').copy()
index=(panel.year-2016)*4+panel.season.map(dict(DJF=0,MAM=1,JJA=2,SON=3))
for k,v in data.items():
    panel[k]=v[index,panel.cell]
panel['depth']=g.depth.values[panel.cell]
panel['km']=g.km.values[panel.cell]
panel['saving']=(panel.H-panel.target)**2-(panel.HM-panel.target)**2
panel.to_csv('panel.csv.gz',index=False,float_format='%.8g',compression={'method':'gzip','mtime':0})
pd.read_csv('panel.csv.gz').query('season=="JJA"').groupby('cell')[['mld','delta9','t40']].median().to_csv('summer_map.csv')

def partial(x,y,c):
    d=np.column_stack([np.ones(len(x)),rankdata(c,axis=0)])
    a=rankdata(np.column_stack([x,y]),axis=0)
    res=a-d@np.linalg.lstsq(d,a,rcond=None)[0]
    return np.corrcoef(res.T)[0,1]
def demean(a):
    return a-a.mean(0)-a.mean(1,keepdims=True)+a.mean()
def r(a,b):
    return np.corrcoef(a.ravel(),b.ravel())[0,1]
def gain(t):
    return 100*(1-np.sqrt(((t.HM-t.target)**2).sum()/((t.H-t.target)**2).sum()))
rows=[];cold=[];desc=[];annual=[]
for (s,reg),f in panel.groupby(['season','region']):
    for k in data:
        u=f.dropna(subset=[k])
        desc.append([s,reg,k,len(u),u.cell.nunique(),u[k].median()])
        # Balanced locations only for two-way deviations
        u=u[u.groupby('cell').year.transform('size')==10].sort_values(['year','cell'])
        n=u.cell.nunique()
        if n<20:continue
        for outcome in ['memory','skill','saving']:
            x=u[k].to_numpy().reshape(10,n)
            y=u[outcome].to_numpy().reshape(10,n)
            control=u[['depth','km']].values[:n]
            p=np.array([partial(a,b,control) for a,b in zip(x,y)])
            for i,v in enumerate(p):
                annual.append([s,reg,k,outcome,2016+i,n,v])
            jack=[r(demean(np.delete(x,i,0)),demean(np.delete(y,i,0))) for i in range(10)]
            rows.append([s,reg,k,outcome,n,np.median(p),sum(p>0),r(demean(x),demean(y)),min(jack),max(jack)])
    if s=='JJA' and reg!='Bohai':
        d=f.dropna(subset=['t40'])
        for cut in [9,10,11]:
            for label,sub in [('cold',d[d.t40<=cut]),('warm',d[d.t40>cut])]:
                if len(sub):
                    cold.append([reg,cut,label,len(sub),sub.cell.nunique(),sub.year.nunique(),sub.depth.median(),
                                 sub.memory.median(),sub.skill.median(),gain(sub)])
for name,results,cols in [
    ('physics',rows,'season region variable outcome cells partial_median positive within_r omit_min omit_max'),
    ('physical_years',annual,'season region variable outcome year cells partial'),
    ('coverage',desc,'season region variable records sites median'),
    ('cold',cold,'region threshold group records sites years depth memory skill gain')]:
    pd.DataFrame(results,columns=cols.split()).to_csv(name+'.csv',index=False,float_format='%.7g')

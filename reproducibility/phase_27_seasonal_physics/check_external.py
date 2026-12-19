"""Same sampling rule for 2023, 2024 and 2025. Annual predictions on sampled cells."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import spearmanr
old=Path('../phase_26_sst_validation')
T=np.load(old/'source/daily.npz')['T'].astype(float)
dates=pd.date_range('1982-01-01','2025-12-31')
t=np.arange(len(dates))/365.2425
ang=2*np.pi*t[:,None]*np.arange(1,7)
X=np.c_[np.ones(len(t)),np.sin(ang),np.cos(ang),t-t.mean()]
log=pd.read_csv('obs_sources.csv')
assert len(log)==40 and log.sha256.str.len().eq(64).all()
g=pd.read_csv(old/'analysis/geography.csv')
p=pd.read_csv(old/'analysis/predictions7.csv')
obs=pd.read_csv('external.csv.gz',parse_dates=['date'])
v=pd.read_csv(old/'analysis/pass_means.csv.gz',parse_dates=['date']).rename(columns={'source':'product'})
obs=pd.concat([obs,v[obs.columns]],ignore_index=True)
obs=obs[(obs['product']=='iQuam')|obs.date.dt.day.isin([1,8,15,22])].copy()
assert not obs.duplicated(['date','cell','product']).any()
obs['month']=obs.date.dt.month
obs['shared']=obs.groupby(['date','cell']).cell.transform('size')==2
obs['region']=g.region.values[obs.cell]
summary=[];ordering=[]
for year,z in obs.groupby(obs.date.dt.year):
    n=dates.get_loc(f'{year}-01-01')-30
    C=X@np.linalg.lstsq(X[:n],T[:n],rcond=None)[0]
    i=dates.get_indexer(z.date)
    j=z.cell.to_numpy()
    z=z.copy()
    z['origin']=T[i-7,j]-C[i-7,j]
    z['observed']=z.temp-C[i,j]
    z['grid']=T[i,j]-C[i,j]
    z['sq']=(z.origin-z.observed)**2
    for src,a in z.groupby('product'):
        percell=[]
        for cell,b in a.groupby('cell'):
            if len(b)>=6 and b.month.nunique()>=3:
                percell.append([cell,len(b),b.origin.corr(b.observed),b.origin.corr(b.grid)])
        metrics=pd.DataFrame(percell,columns=['cell','dates','obs','grid'])
        for k,reg in enumerate(['Bohai','North','South','Basin']):
            for subset,h in [('available',a),('paired',a[a.shared])]:
                f=h if k==3 else h[h.region==k]
                summary.append([year,src,reg,subset,len(f),f.cell.nunique(),f.date.nunique(),np.sqrt(f.sq.mean()),np.sqrt(f.groupby('cell').sq.mean().mean())])
            u=metrics.merge(p[(p.year==year)&(p.region==reg)],left_on='cell',right_on='id',validate='one_to_one')
            for count in [6,8,10]:
                w=u[u.dates>=count]
                for ref in ['obs','grid']:
                    scores=[spearmanr(w[ref],w[m]).statistic if len(w)>=10 else np.nan for m in ['H','HM','HL','HLM']]
                    ordering.append([year,src,reg,count,ref,len(w),*scores])
pd.DataFrame(summary,columns='year source region subset pairs cells days AP_rmse cell_rmse'.split()).to_csv('external_errors.csv',index=False)
pd.DataFrame(ordering,columns='year source region minimum ref cells H HM HL HLM'.split()).to_csv('external_ranks.csv',index=False)
# Archived station, measured vertical temperature contrast, no extrapolation.
a=pd.read_csv(old/'analysis/station.csv',parse_dates=['utc_date'])
a['season']=np.array(['DJF','MAM','JJA','SON'])[a.utc_date.dt.month%12//3]
a['contrast']=a.shallow_c-a.deep_c
for k in ['shallow_c','deep_c','analysis']:
    a[k]=(a.forecast-a[k])**2
rows=[]
for (s,y),u in a.groupby(['season',a.year+(a.utc_date.dt.month==12)]):
    rows.append([s,y,len(u),u.contrast.median(),*np.sqrt(u[['shallow_c','deep_c','analysis']].mean())])
pd.DataFrame(rows,columns='season year days median_delta shallow_rmse deep_rmse grid_rmse'.split()).to_csv('station.csv',index=False)

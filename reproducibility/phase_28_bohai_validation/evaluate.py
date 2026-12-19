"""Pair the same cell, dates, OISST origins and fitted background across reference products."""
from pathlib import Path
import sys
import numpy as np
import netCDF4 as nc
import pandas as pd
from scipy.stats import spearmanr
p=Path(sys.argv[1]); sat=Path(sys.argv[2])
pred=pd.read_csv('predictions.csv',float_precision='round_trip')
q=pred.query('year==2026').set_index('cell')
def acspo():
    rows=[]
    for f in [p/'leo202604.nc',p/'leo202605.nc']:
        with nc.Dataset(f) as d:
            t=pd.to_datetime(d['time'][:].data,unit='s').normalize()
            assert t.equals(pd.date_range(t[0],t[0]+pd.offsets.MonthEnd(0))) and t[0].day==1
            x,y=d['longitude'][:].data,d['latitude'][:].data
            z=d['sea_surface_temperature'][:].filled(np.nan)
            valid=(d['quality_level'][:].filled(0)==5)&np.isfinite(z)&(z>=-2)&(z<=35)
            for j,r in q.iterrows():
                i,k=np.where((np.floor(y[:,None]*4)==int(r.lat*4))&(np.floor(x*4)==int(r.lon*4)))
                a=z[:,i,k];mask=valid[:,i,k]
                for h in np.flatnonzero(mask.sum(1)>0):
                    rows.append([t[h],j,mask[h].sum(),a[h,mask[h]].mean()])
    return pd.DataFrame(rows,columns='date cell pixels sst'.split())
obs=acspo()
good=obs[obs.pixels>=5]
assert set(obs.date.dt.month)=={4,5}
good.groupby('date').agg(cells=('cell','size'),pixels=('pixels','sum')).reindex(
    pd.date_range('2026-04-01','2026-05-31',name='date'),fill_value=0).to_csv('acspo_partial.csv')
print(good.shape,good.cell.nunique(),q[['lat','lon']].agg(['min','max']))
products={}
for k in ['slstr','multi']:
    products[k]=pd.read_csv(sat/(k+'.csv'),parse_dates=['date'])
rows=[]; counts=[]; cells=[]
for name,obs in products.items():
    assert not obs.duplicated(['cell','date']).any()
    for year,df in obs.groupby(obs.date.dt.year):
        d=np.load(p/f'origin{year}.npz')
        idx=pd.DatetimeIndex(d['dates']).get_indexer(df.date)
        ids=q.index.get_indexer(df.cell)
        assert min(idx.min(),ids.min())>=0
        df=df.copy()
        df['origin']=d['origin'][idx,ids]
        df['grid']=d['target'][idx,ids]
        df['observed']=df.sst-d['bg'][idx,ids]
        df['month']=df.date.dt.month
        models=pred[pred.year==year].set_index('cell')
        for cut in [1,3,5,7]:
            b=df[df.pixels>=cut]
            detail=[]
            for cell,v in b.groupby('cell'):
                if len(v)<15 or v.month.nunique()<3:continue
                detail.append([cell,len(v),v.origin.corr(v.observed),v.origin.corr(v.grid)])
            data=pd.DataFrame(detail,columns=['cell','days','external','matched']).set_index('cell').join(models)
            for threshold in [15,30,45]:
                u=data[data.days>=threshold]
                counts.append([name,year,cut,threshold,len(u),u.days.sum(),u.km.median()])
                if len(u)<10:continue
                for ref in ['external','matched','skill']:
                    scores=[spearmanr(u[ref],u[k]).statistic for k in 'HTI']
                    rows.append([name,year,cut,threshold,len(u),ref,*scores])
                if cut==5 and threshold==30:
                    cells.append(u[['days','external','matched','skill']].assign(source=name,year=year))
for fn,arr,names in [('reference_scores',rows,'source year pixels days cells reference H T I'),
                     ('reference_coverage',counts,'source year pixels days cells cell_days median_coast_km')]:
    table=pd.DataFrame(arr,columns=names.split())
    table.to_csv(fn+'.csv',index=False,float_format='%.8g')
    print(table.query('year==2026 & pixels==5 & days==30').round(3))
pd.concat(cells).to_csv('reference_cells.csv',float_format='%.8g')
# Separate dispersion and linear association in the percentile MSE.
results=[]
for year,u in pred.groupby('year'):
    for k in 'HTI':
        v=u[k].to_numpy();y=u.Y.to_numpy()
        truth=(y*y).mean();spread=(v*v).mean();alignment=2*(v*y).mean()
        mse=((v-y)**2).mean()
        assert abs(truth+spread-alignment-mse)<1e-12
        results.append([year,k,truth,spread,alignment,mse,v.std(),np.corrcoef(v,y)[0,1]])
pd.DataFrame(results,columns='year model truth spread alignment mse sd pearson'.split()).to_csv('decomposition.csv',index=False)

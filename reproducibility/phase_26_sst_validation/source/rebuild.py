from pathlib import Path
import numpy as np,pandas as pd
D=Path(__file__).resolve().parent;O=D.parent/'analysis';O.mkdir(exist_ok=True)
d=np.load(D/'daily.npz');T=d['T'].astype(float)
date=pd.date_range('1982-01-01','2025-12-31');assert T.shape==(len(date),651) and np.isfinite(T).all()
t=np.arange(len(date))/365.2425;ang=2*np.pi*t[:,None]*np.arange(1,7)
h=np.c_[np.ones(len(t)),np.sin(ang),np.cos(ang),t-t.mean()]
def corr(a,b):
 a=a-a.mean(0);b=b-b.mean(0);return (a*b).sum(0)/np.sqrt((a*a).sum(0)*(b*b).sum(0))
ref=pd.read_csv(D/'results/link_grid.csv').sort_values(['year','lat','lon'])
q=ref[ref.year==2016];assert (q.lon==d['x']).all() and (q.lat==d['y']).all()
st=pd.read_csv(D/'sors.csv',parse_dates=['utc_date']);j=np.flatnonzero((d['x']==124.625)&(d['y']==37.375))[0]
series=[];leads=[1,3,7,15,30];mm=[];past=[];acc=[];auds=[];years=np.arange(1996,2026)
for yr in years:
 test=np.where(date.year==yr)[0];n=test[0]-30;C=h@np.linalg.lstsq(h[:n],T[:n],rcond=None)[0];Z=T-C;B=Z[:n]
 # No target-year label is available during fitting.
 m=np.full(651,91)
 for k in range(1,91):
  ix=np.flatnonzero(m==91)
  if not len(ix):break
  a=B[:,ix];m[ix[corr(a[:-k],a[k:])<=1/np.e]]=k
 mm.append(m)
 acc.append(np.array([corr(Z[test-k],Z[test]) for k in leads]))
 past.append(np.array([corr(B[:-k],B[k:]) for k in leads]))
 if yr>=2016:
  w=ref[ref.year==yr];auds.append([yr,(m!=w.training_memory.values).sum(),abs(acc[-1][2]-w.ap_acc7.values).max(),(m==91).sum()])
 s=st[st.year==yr].copy()
 if len(s):
  idx=date.get_indexer(s.utc_date);assert (idx>=0).all()
  s['forecast']=Z[idx-7,j]+C[idx,j];s['analysis']=T[idx,j];s['climate']=C[idx,j];s['origin_anomaly']=Z[idx-7,j]
  series.append(s[['utc_date','year','shallow_c','deep_c','forecast','analysis','climate','origin_anomaly','oisst']])
 print(yr,(m==91).sum(),flush=True)
np.savez_compressed(O/'fields.npz',memory=mm,skill=acc,training=past,lead=leads,years=years)
pd.DataFrame(auds,columns=['year','different_memory','max_ACC_difference','noncrossings']).to_csv(O/'audit.csv',index=False)
s=pd.concat(series);print('station grid check',abs(s.analysis-s.oisst).max());s.to_csv(O/'station.csv',index=False)

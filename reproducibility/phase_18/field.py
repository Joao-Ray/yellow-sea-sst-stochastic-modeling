import pandas as pd,numpy as np,glob,hashlib,itertools
from pathlib import Path
raw={};D={};manifest=[]
for f in sorted(glob.glob('4*.gz')):
 a=pd.read_csv(f,sep=r'\s+',skiprows=[1]);assert a['#YY'].eq(2023).all()
 t=pd.to_datetime(dict(year=a['#YY'],month=a.MM,day=a.DD,hour=a.hh,minute=a.mm))
 s=pd.Series(a.WTMP.values,index=t);s=s[s.between(-2,40)].groupby(level=0).mean()
 raw[f[:5]]=s; m=s.resample('D').agg(['count','mean']);D[f[:5]]=m['mean'].where(m['count']>=72)
 manifest.append([f,'https://www.ndbc.noaa.gov/data/historical/stdmet/'+f[:5]+'h2023.txt.gz',hashlib.sha256(Path(f).read_bytes()).hexdigest(),len(s),D[f[:5]].count()])
pd.DataFrame(manifest,columns=['file','url','sha256','unique_valid','eligible_days']).to_csv('DATA_MANIFEST.csv',index=False)
d=pd.DataFrame(D).reindex(pd.date_range('2023-01-01','2023-12-31'));d.to_csv('daily.csv')
rows=[]
for a,b in itertools.combinations(D,2):
 if a[:2]!=b[:2]:continue
 x=d[a]-d[b]
 print(a,b,x.count(),x.mean(),x.std(),x.autocorr(),x.diff().autocorr())
 for k in range(-14,15):
  y=d[a].diff();z=d[b].diff().shift(-k)
  rows.append([a,b,k,(y+z).count(),y.corr(z),x.autocorr(k),x.diff().autocorr(k)])
pd.DataFrame(rows,columns=['A','B','lag','n_change','cross_change','acf_gap','acf_gap_change']).to_csv('lags.csv',index=False)
def info(x):
 return [(v+v.shift()).count() for v in (x,x.diff())]+[x.autocorr(),x.diff().autocorr()]
z=[]
for a,b in itertools.combinations(D,2):
 if a[:2]!=b[:2]:continue
 m=(raw[a]-raw[b]).resample('D').agg(['count','mean'])
 z.append([a,b,*info(d[a]-d[b]),*info(m['mean'].where(m['count']>=72))])
pd.DataFrame(z,columns=['a','b','n','nd','r','rd','sync_n','sync_nd','sync_r','sync_rd']).to_csv('sync.csv',index=False)

from base import *
from scipy.stats import spearmanr
from scipy.signal import detrend
rng=np.random.default_rng(234)
a=pd.read_csv('results/link_grid.csv')
rows=[]
for yr,g in a.groupby('year'):
 n=np.nonzero(year==yr)[0][0]-30;z=T-fit(T,n);ii=np.where(year==yr)[0]
 for h in [1,3,5,7,10,15,20,30]:
  acc=corr(z[ii-h],z[ii]);r=corr(z[:n-h],z[h:n])
  if h==7:assert np.allclose(acc,g.ap_acc7)
  for size in [1,2]:
   blocks=pd.DataFrame(dict(lon=x//size,lat=y//size,memory=g.training_memory.values,r=r,ACC=acc,rmse=np.sqrt(((z[ii]-z[ii-h])**2).mean(0)))).groupby(['lon','lat']).mean()
   for pred in ['memory','r']:
    for key in ['ACC','rmse']:rows.append([yr,h,size,pred,key,len(blocks),spearmanr(blocks[pred],blocks[key]).statistic])
pd.DataFrame(rows,columns='year h degrees predictor target blocks rho'.split()).to_csv('results/blocks.csv',index=False)
R=T@W.T;annual=pd.DataFrame(R,columns=names).groupby(year).mean();annual.index.name='year';annual.to_csv('results/annual.csv')
sl=[]
for col in names:
 z=annual[col].to_numpy();b=np.polyfit(np.arange(44),z,1);e=detrend(z)
 for L in [3,5]:
  idx=((rng.integers(44,size=(2000,int(np.ceil(44/L)),1))+np.arange(L))%44).reshape(2000,-1)[:,:44]
  t0=np.arange(44)-21.5;lo,hi=np.quantile((b[0]+e[idx]@t0/(t0@t0))*10,[.025,.975])
  sl.append([col,L,10*b[0],lo,hi])
pd.DataFrame(sl,columns='region block_years slope lo hi'.split()).to_csv('results/trends.csv',index=False)
A=R-fit(R,len(R))
# Resample identical consecutive starting years for both seasons.
for L in [3,5]:
 B=((rng.integers(44,size=(1000,int(np.ceil(44/L)),1))+np.arange(L))%44).reshape(1000,-1)[:,:44]
 H=np.array([np.bincount(row,minlength=44) for row in B])
 dif=[]
 for s in [0,2]:
  ar=[]
  for h in range(1,181):
   k=np.where(season[:-h]==s)[0];u=A[k];v=A[k+h]
   l,m,p,o,g=[H@np.array([np.bincount(year[k]-1982,weights=f[:,j],minlength=44) for j in range(4)]).T for f in [u,v,u*v,u*u,v*v]]
   n=(H@np.bincount(year[k]-1982,minlength=44))[:,None]
   ar.append((p-l*m/n)/np.sqrt((o-l*l/n)*(g-m*m/n)))
  dif.append(cross(np.array(ar),1/np.e))
 delta=dif[0]-dif[1]
 print('DJF minus JJA',L,'valid',np.isfinite(delta).sum(0),np.nanpercentile(delta,[2.5,50,97.5],axis=0))

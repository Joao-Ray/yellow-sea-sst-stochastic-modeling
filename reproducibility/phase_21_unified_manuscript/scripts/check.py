from netCDF4 import Dataset
import numpy as np,pandas as pd,matplotlib.pyplot as p
from scipy.stats import norm as N
from scipy.optimize import brentq
from pathlib import Path
root=Path('source_data')
v=pd.read_csv(root/'regional.csv')
fig,axes=p.subplots(3,2,figsize=(7,6),layout='constrained')
def save(f,k):
 for e in ['png','svg','pdf']:f.savefig(f'figures/Fig{k}.'+e,dpi=600)
for i,((area,g),file,(a,b,c,d)) in enumerate(zip(v.groupby('area',sort=False),['yellow_bohai_','kuroshio_extension_','NorthSea'],[(117,126,32,41),(142,160,32,40),(0,8,54,60)])):
 with Dataset(root/(file+'2024.nc')) as ds:
  x,y=ds['lon'][:],ds['lat'][:]
  t=ds['sst'][:].astype(float).filled(np.nan)[:,(y>=c)&(y<=d)][:,:,(x>=a)&(x<=b)]
 A=t[7:-30];B=2*A-t[:-37];Y=t[37:]
 D=(A-Y)**2-(B-Y)**2
 z=np.isfinite(D)
 L=np.nanmean(D,(1,2));R=np.nanmean(np.where(z,.2*abs(B-A),np.nan),(1,2))
 assert np.allclose(L,g.D) and np.allclose(R,g.radius) and np.array_equal(z.sum((1,2)),g.cells)
 assert np.array_equal(abs(L)>.1+R,g.stable)
 print(area,len(g),sum(abs(L)>.1),sum(g.stable),sum(abs(L)<R),np.corrcoef(L[:-1],L[1:])[0,1])
 h,j=axes[i];h.plot(g.day,L,color='#185B92',lw=.7);h.axhline(0,color='grey',lw=.5);h.set_ylabel('Gap (°C²)')
 h.set_title('ace'[i]+'   '+area,loc='left',fontsize=10)
 m=pd.to_datetime('2024-01-01')+pd.to_timedelta(g.day-1,unit='D')
 u=g.groupby(m.dt.month)[['nominal','stable']].mean()
 for k,col in zip(u,['#BF482B','#007F78']):j.plot(u.index,u[k],'.-',color=col,label=k)
 j.set(ylim=(-.03,1.06),xticks=[2,4,6,8,10,12]);j.set_title('bdf'[i]+'   Fraction of days',loc='left',fontsize=10)
axes[0,1].legend(fontsize=7,ncol=2);h.set_xlabel('Target day');j.set_xlabel('Month');save(fig,7)
q=N.ppf(.95)
def f(r,power):return sum(N.cdf(N.ppf(power)-np.sqrt(a+b/r)) for a,b in [(.36,.5),(1.44,.72)])-.05
print(brentq(lambda r:f(r,.95),.001,.2),brentq(lambda p:f(.05,p),.1,.999))
rng=np.random.default_rng(2101);rows=[]
for r in [.001,.01,.02,.04,.05,.08,.1]:
 for n in [1,5,10,25,50,100,250,1000]:
  sd=np.sqrt(2*(r+(1-r)/n));Z=rng.normal(size=100000)
  for theta in [0,1.1]:
   cut=.1+N.ppf(.975)*sd
   y=theta+sd*Z
   rows.append([r,n,theta,N.sf((cut-theta)/sd)*(2 if theta==0 else 1),np.mean((abs(y) if theta==0 else y)>cut),np.mean(y<0)])
w=pd.DataFrame(rows,columns='r n theta theory estimate negative'.split());w.to_csv(root/'simulation.csv',index=False)
print('max deviation',abs(w.theory-w.estimate).max())
fig,ax=p.subplots(1,2,figsize=(7,2.7),layout='constrained')
for r,color in zip([.001,.04,.1],['#185B92','#007F78','#BF482B']):
 g=w[(w.r==r)&(w.theta>0)]
 ax[0].semilogx(g.n,g.theory,color=color,label=str(r));ax[0].scatter(g.n,g.estimate,color=color,s=12)
 ax[1].semilogx(g.n,g.negative,'.-',color=color)
ax[0].legend(title='r',fontsize=7)
for h,title in zip(ax,['a   Correct declaration','b   Negative sample mean']):h.set(xlabel='Joint purchases',ylabel='Probability');h.set_title(title,loc='left',fontsize=10)
save(fig,8)
casts=pd.read_csv(root/'casts.csv').set_index('cycle')
for row in pd.read_csv(root/'retention_summary.csv').itertuples(index=False,name=None):
 edge,scale,total,*expected=row
 counts=np.zeros(5,int)
 for i in casts.index:
  if i+1 not in casts.index:continue
  v=casts.loc[[i,i+1],['T'+str(edge),'S'+str(edge)]].to_numpy()
  if not np.isfinite(v).all():continue
  bounds=[]
  for (x,y),h in zip(v.T,[scale,.1*scale]):
   if x==0:bounds.append((0,int(abs(y)<=h)*2-1));continue
   a,b=sorted([(y-h)/x,(y+h)/x]);bounds.append((max(a,0),min(b,1)))
  (a,b),(c,d)=bounds
  counts[(int(a>b)+2*int(c>d)) or 4*int(max(a,c)>min(b,d))]+=1
 print(edge,scale,counts)
 assert list(counts)==expected

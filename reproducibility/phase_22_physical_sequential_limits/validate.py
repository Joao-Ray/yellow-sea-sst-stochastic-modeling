from bounds import *
from netCDF4 import Dataset
from itertools import product
h0=np.array([[.5,2**-.5],[.5,-2**-.5],[0,1],[1,0]])
for r in [0,.01,.03,.05]:
 distances=envelope(r,40)
 for B in range(41):
  if B not in [0,2,5,13,26,40]:continue
  best=np.zeros(2)
  for k in range(B//5+1):
   for n in range((B-5*k)//2+1):
    m=(B-5*k)//2-n
    idx=np.repeat(np.arange(4),[n,m,k,k])
    X=h0[idx]
    V=X@np.diag([1,r])@X.T+np.diag(np.where(idx==3,2,1-r))
    for i in [0,1]:
     f=(idx==i).astype(float);V+=r/2*np.outer(f,f)
    for i,t in enumerate([[.6,2**-.5],[-1.2,-1.2/np.sqrt(2)]]):
     d=X@t;best[i]=max(best[i],d@np.linalg.solve(V,d))
  assert np.allclose(best,distances[:,B]**2)
for x in pd.read_csv('bounds.csv').dropna(subset=['new_k']).itertuples():
 for k in [x.new_k-1,x.new_k]:
  sd=np.sqrt(2*(x.r+(1-x.r)/k))
  assert (norm.cdf((1.1-critical(sd))/sd)>=.95)==(k==x.new_k)
assert np.isclose(np.dot([1,-1],[.1,.1]),0)
assert max(np.dot([1,-1],x) for x in product([-.1,.1],repeat=2))==.2
assert 1*1==np.linalg.norm([[0,1],[1,0]],2)*2/2
q=Path('../phase_21_unified_manuscript/source_data')
rows=[]
for (area,g),file,(a,b,c,d) in zip(pd.read_csv(q/'regional.csv').groupby('area',sort=False),['yellow_bohai_','kuroshio_extension_','NorthSea'],[(117,126,32,41),(142,160,32,40),(0,8,54,60)]):
 with Dataset(q/(file+'2024.nc')) as f:
  x,y=f['lon'][:],f['lat'][:]
  T=f['sst'][:].astype(float).filled(np.nan)[:,(y>=c)&(y<=d)][:,:,(x>=a)&(x<=b)]
 A=T[7:-30];Y=T[37:];B=2*A-T[:-37]
 l=np.where(np.isfinite(A+B+Y),2*(B-A),np.nan)
 D=np.nanmean((A-B)*(A+B-2*Y),axis=(1,2))
 box=np.nanmean(abs(l),(1,2));common=abs(np.nanmean(l,(1,2)))
 assert np.allclose(D,g.D) and np.allclose(box*.1,g.radius) and np.all(common<=box+1e-12)
 weights=np.cos(np.deg2rad(y[(y>=c)&(y<=d)]))[None,:,None]*np.isfinite(l)
 areaweight=weights/weights.sum((1,2),keepdims=True)
 weighted=lambda z:np.nansum(z*areaweight,(1,2))
 assert np.allclose((A+.1-(Y+.1))**2-(B+.1-(Y+.1))**2,(A-Y)**2-(B-Y)**2,equal_nan=True)
 for day,L,u,v,count,wd,wb,wc,km in zip(g.day,D,box,common,np.isfinite(l).sum((1,2)),weighted((A-Y)**2-(B-Y)**2),weighted(abs(l)),abs(weighted(l)),weights.sum((1,2))*6371**2*np.deg2rad(abs(x[1]-x[0]))*np.deg2rad(abs(y[1]-y[0]))):
  rows.append([area,day,L,u,v,max(abs(L)-.1,0)/u if u else np.nan,count,wd,wb,wc,km])
df=pd.DataFrame(rows,columns='area day D cell_slope common_slope cell_budget_C cells area_D area_box area_common approximate_km2'.split())
df.to_csv('physical.csv',index=False)
for region,g in df.groupby('area',sort=False):
 print(region,*[sum(abs(g.D)>.1+.1*g[k]) for k in ['cell_slope','common_slope']],g.cell_budget_C.median(),*[sum(abs(g.area_D)>.1+.1*g[k]) for k in ['area_box','area_common']])
print('PASS')
import runpy
mod=runpy.run_path('../phase_19/ocean_physics/exchange.py')
casts=mod['casts']()
pairs=pd.DataFrame(mod['pairs'](casts)).set_index(['bottom_dbar','start','end'])
c=pd.DataFrame(casts).set_index('cycle')
details=[]
for edge,scale,total,*expected in pd.read_csv(q/'retention_summary.csv').itertuples(index=False,name=None):
 counts=np.zeros(5,int)
 for i in c.index:
  if i+1 not in c.index:continue
  v=c.loc[[i,i+1],['T'+str(edge),'S'+str(edge)]].to_numpy()
  if not np.isfinite(v).all():continue
  def possible(X):
   grid=[0.,1.]
   for x,y in X:
    if x:grid.extend([np.clip((y+scale)/x,0,1),np.clip((y-scale)/x,0,1)])
   return any(np.all(abs(X[:,1]-X[:,0]*t)<=scale+1e-10) for t in grid)
  X=v.T*np.array([[1],[10]])
  category=int(not possible(X[:1]))+2*int(not possible(X[1:]))
  if not category and not possible(X):
   category=4
   a,b=c.loc[i],c.loc[i+1]
   details.append([edge,scale,i,i+1,a.utc,b.utc,(pd.Timestamp(b.utc)-pd.Timestamp(a.utc)).total_seconds()/3600,pairs.loc[(edge,i,i+1),'km'],a.position_qc,b.position_qc,a.time_qc,b.time_qc])
  counts[category]+=1
 assert list(counts)==expected and sum(counts)==total
pd.DataFrame(details,columns='edge scale first last start end hours km pos1 pos2 time1 time2'.split()).to_csv('conflicts.csv',index=False)
print('Raw Argo PASS')

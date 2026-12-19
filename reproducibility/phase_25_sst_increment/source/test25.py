from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
from scipy.spatial import cKDTree
from scipy.optimize import linear_sum_assignment
D=Path(__file__).resolve().parent;O=D.parent/'analysis'
def write(n,rows,names):
 df=pd.DataFrame(rows,columns=names.split());df.to_csv(O/(n+'.csv'),index=False);return df
q=pd.read_csv(D/'results/link_grid.csv').query('year==2016').sort_values(['lat','lon']).reset_index(drop=True)
x,y,d,r=[q[k].to_numpy() for k in ['lon','lat','depth','region']]
# Distance to ETOPO1 land nodes, computed on a sphere. An alternative proxy uses positive land only.
e=np.load(D/'etopo_shelf.npz')
def xyz(x,y):
 x,y=np.deg2rad(x),np.deg2rad(y);return np.c_[np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)]
def coast(mask):
 u,v=np.where(mask);return 2*6371*np.arcsin(cKDTree(xyz(e['x'][v],e['y'][u])).query(xyz(x,y))[0]/2)
c=coast(e['z']>=0);c2=coast(e['z']>0)
q['km']=c;q['km_positive_land']=c2;q.to_csv(O/'geography.csv',index=False)
f=np.load(O/'fields.npz');M,A,L,leads,years=[f[k] for k in ['memory','skill','training','lead','years']]
def rank(u):return (rankdata(u,axis=-1)-.5)/u.shape[-1]-.5
def norm(u):
 u=u-u.mean(-1,keepdims=True);return u/np.sqrt((u*u).sum(-1,keepdims=True))
def rho(a,b):return (norm(rank(a))*norm(rank(b))).sum(-1)
regs=['Bohai','North','South','Basin'];masks=[r==i for i in range(3)]+[r>=0]
scores=[];coef=[];means=[];spatial=[];sensitivity=[];pairs=[];delete=[];tiles=[];unc=[]
rng=np.random.default_rng(2501)
starts=rng.integers(0,10,(5000,5));bs=np.stack([starts,(starts+1)%10],axis=2).reshape(5000,10)
def regfit(features,target,k,train_end):
 design=np.stack(features,axis=-1)
 v=design[5:train_end].reshape(-1,len(features));b=target[5:train_end].ravel()
 co=np.linalg.lstsq(v,b,rcond=None)[0]
 return design[k]@co,co
def gain(a,b):return 100*(1-np.sqrt(b.mean(-1)/a.mean(-1)))
for reg,mask in zip(regs,masks):
 for hi,h in enumerate(leads):
  raw=A[:,hi][:,mask];Y=rank(raw);mem=rank(M[:,mask]);lag=rank(L[:,hi][:,mask])
  hist=np.zeros_like(Y)
  for i in range(2,len(Y)):hist[i]=Y[:i-1].mean(0)
  methods={'H':[hist],'HM':[hist,mem],'L':[lag],'LM':[lag,mem],'HL':[hist,lag],'HLM':[hist,lag,mem],'M':[mem]}
  er={k:[] for k in methods};gen={k:[] for k in methods}
  for i in range(20,30):
   yr=years[i];pred={}
   for key,fts in methods.items():
    phat,co=regfit(fts,Y,i,19);pred[key]=phat
    rolling,_=regfit(fts,Y,i,i-1)
    err=(phat-Y[i])**2;er[key].append(err);gen[key].append(np.mean((rolling-Y[i])**2))
    scores.append([reg,h,yr,key,rho(phat,Y[i]),np.sqrt(err.mean()),np.sqrt(gen[key][-1]),rho(rolling,Y[i])])
    if i==20:coef.append([reg,h,key,*np.pad(co,(0,3-len(co)),constant_values=np.nan)])
   if h==7:
    for pos,j in enumerate(np.flatnonzero(mask)):spatial.append([reg,yr,j,x[j],y[j],Y[i,pos],*[pred[k][pos] for k in ['H','HM','HL','HLM']]])
  for key in methods:er[key]=np.array(er[key])
  for k1,k2 in [('H','HM'),('L','LM'),('HL','HLM')]:
   v,w=er[k1].mean(1),er[k2].mean(1);ci=np.percentile(gain(v[bs],w[bs]),[2.5,97.5])
   diff=rho(M[20:,mask],raw[20:])
   means.append([reg,h,k1,k2,np.median(diff),sum(diff>0),np.sqrt(v.mean()),np.sqrt(w.mean()),gain(v,w),*ci,sum(w<v),gain(np.array(gen[k1]),np.array(gen[k2]))])
   if h==7:
    tile=np.floor(x[mask])*100+np.floor(y[mask]);keys=np.unique(tile)
    aa,bb=[np.stack([ee[:,tile==k].sum(1) for k in keys],1) for ee in (er[k1],er[k2])]
    count=rng.multinomial(len(keys),np.ones(len(keys))/len(keys),size=len(bs))
    for name,wt in [('space',np.tile(np.arange(10),(len(bs),1))),('joint',bs)]:
     distrib=gain((aa[wt]*count[:,None]).sum(2),(bb[wt]*count[:,None]).sum(2))
     unc.append([reg,k1,name,len(keys),*np.percentile(distrib,[2.5,97.5])])
    loo=np.array([gain(np.delete(v,j),np.delete(w,j)) for j in range(10)])
    unc.append([reg,k1,'omit_year',10,loo.min(),loo.max()])
 # Spatial diagnostics. Regional ranking, then residualization on each support.
 ix=mask&(d>0);m=M[20:];a=A[20:,2]
 def record(tag,idx,cs=[]):
  ma,ay=rank(m[:,idx]),rank(a[:,idx])
  if cs:
   F=np.column_stack([np.ones(idx.sum())]+[rank(b[idx]) for b in cs])
   def res(o):return o-(F@np.linalg.lstsq(F,o.T,rcond=None)[0]).T
   ma,ay=res(ma),res(ay)
  v=(norm(ma)*norm(ay)).sum(1)
  sensitivity.append([reg,tag,idx.sum(),rho(d[idx],c[idx]),np.median(v),sum(v>0),*v])
 for tag,controls in [('positive',[]),('depth',[d]),('shore',[c]),('both',[d,c]),('full',[d,c,x,y]),('alt',[d,c2,x,y])]:record(tag,ix,controls)
 for k in [5,10,15,20,25,30]:
  for base,nm in [(d,'depth'),(c,'shore')]:
   sub=ix&(base>k)
   if sub.sum()>=10:record(nm+str(k),sub)
 for width in [5,10,20]:
  left=np.flatnonzero(ix&(d<=20));right=np.flatnonzero(ix&(d>20))
  cost=abs(c[left,None]-c[right]);u,v=linear_sum_assignment(np.where(cost<=width,cost,1e6));ok=cost[u,v]<=width
  le,ri=left[u[ok]],right[v[ok]]
  for j1,j2 in zip(le,ri):pairs.append([reg,width,j1,j2,c[j1],c[j2],d[j1],d[j2]])
  for label,js in [('shallow',le),('deep',ri)]:
   if len(js)>=5:record(label+'_match'+str(width),np.isin(np.arange(651),js))
 tile=np.floor(x)*100+np.floor(y)
 for k in np.unique(tile[ix]):
  keep=ix&(tile!=k);delete.append([reg,k,keep.sum(),np.median(rho(m[:,keep],a[:,keep]))])
write('annual_scores',scores,'region lead year model rho rmse expanding_rmse expanding_rho')
write('coefficients',coef,'region lead model b1 b2 b3')
s=write('increment',means,'region lead base added memory_rho positive rmse0 rmse1 gain lo hi wins expanding')
print(s.query('lead==7').round(4).to_string(index=False));print(s.query('base=="H"').pivot(index='region',columns='lead',values='gain').round(3))
write('predictions7',spatial,'region year id lon lat target H HM HL HLM')
write('uncertainty',unc,'region base scheme n lo hi')
z=write('confounding',sensitivity,'region test n depth_coast_rho median positive '+' '.join(map(str,years[20:])))
print(z.pivot(index='test',columns='region',values='median').round(3))
write('matched_pairs',pairs,'region caliper id0 id1 shore0 shore1 depth0 depth1')
write('delete_block',delete,'region block n median')

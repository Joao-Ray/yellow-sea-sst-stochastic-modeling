from base import *
from sklearn.ensemble import ExtraTreesRegressor
from scipy.stats import spearmanr
R=T@W.T
D=[];F=[];S=[];grid=[];folder=root/'pred';folder.mkdir(exist_ok=True)
for yr in range(2016,2026):
 n=np.where(year==yr)[0][0];test=np.where(year==yr)[0];orig=test-30
 C=fit(T,n);Z=T-C;A=Z@W.T;N=n-30
 assert max(orig)<n+len(test) and max(np.arange(14,N))+30<n
 train=np.arange(14,N);B=Z[:n];E=np.linalg.eigh(B.T@B)[1][:,-12:];U=Z@E
 feats=lambda i:np.c_[U[i],U[i-1],U[i-7],X[i,1:3]]
 targets=np.column_stack([U[train+h] for h in lags])
 model=ExtraTreesRegressor(n_estimators=48,max_depth=13,min_samples_leaf=12,max_features=.7,n_jobs=3,random_state=yr).fit(feats(train),targets)
 ph=corr(B[:-1],B[1:]);phi=corr(A[:n-1],A[1:n])
 memory=np.full(len(x),np.nan)
 for h in range(1,91):
  pending=np.flatnonzero(np.isnan(memory))
  if not len(pending):break
  memory[pending[corr(B[:-h,pending],B[h:,pending])<=1/np.e]]=h
 for k,h in enumerate(lags):
  i=test-h;truth=Z[test];obs=A[test];j=np.arange(14,n-h)
  ar=(U[j]*U[j+h]).sum(0)/(U[j]**2).sum(0)
  pred={'climate':truth*0,'raw':T[i]-C[test],'AP':Z[i],'OU':Z[i]*ph**h,'EOFAR':(U[i]*ar)@E.T,'tree':model.predict(feats(i))[:,12*k:12*k+12]@E.T}
  P={key:z@W.T for key,z in pred.items()};P['OU']=A[i]*phi**h
  for key,L,alpha in [('AR7',7,0),('ridge',14,50)]:
   P[key]=np.empty_like(obs)
   for col in range(4):
    f=A[:,col];V=np.column_stack([np.roll(f,m) for m in range(L)])
    coef=np.linalg.solve(V[j].T@V[j]+alpha*np.eye(L),V[j].T@f[j+h])
    P[key][:,col]=V[i]@coef
  if yr>=2023 and h in (1,7,30):np.savez_compressed(folder/f"{yr}_{h}.npz",**{key:(z+C[test]).astype("f4") for key,z in pred.items()})
  for key,z in pred.items():
   for col in range(4):F.append([yr,h,names[col],key,np.sqrt((((z-truth)**2)@W[col]).mean())])
  if h==7:
   acc=corr(Z[i],truth);rm=lambda a:np.sqrt((a*a).mean(0))
   gain=1-rm(pred['EOFAR']-truth)/rm(Z[i]-truth)
   grid.extend(zip([yr]*len(x),x,y,reg,dep,memory,acc,gain))
   for metric,z in [('AP_ACC',acc),('EOF_gain',gain)]:S.append([yr,metric,spearmanr(memory,z,nan_policy='omit').statistic])
  for key,z in P.items():
   for col in range(4):
    D.extend(zip(date[test],season[test],[h]*len(i),[names[col]]*len(i),[key]*len(i),obs[:,col],z[:,col]))
 print(yr,flush=True)
df=pd.DataFrame(D,columns='date season h region model obs forecast'.split());df.to_csv(folder/'daily.csv.gz',index=False)
pd.DataFrame(grid,columns='year lon lat region depth training_memory ap_acc7 eof_gain7'.split()).to_csv('results/link_grid.csv',index=False)
pd.DataFrame(S,columns='year metric rho'.split()).to_csv('results/link.csv',index=False)
pd.DataFrame(F,columns='year lead region model grid_rmse'.split()).to_csv('results/spatial.csv',index=False)
df['year']=df.date.dt.year
rng=np.random.default_rng(2302);rows=[]
for (h,name),g in df.groupby(['h','region']):
 for s,lab in enumerate(ss):
  sub=g if s==4 else g[g.season==s]
  q=sub.pivot(index='date',columns='model',values='forecast');a=sub[sub.model=='AP'].set_index('date').obs.loc[q.index]
  er=q.sub(a,axis=0);mse=(er**2).groupby(q.index.year).mean()
  boot=np.sqrt(rng.multinomial(10,[.1]*10,1000)@mse.values/10)
  lo,hi=np.percentile(100*(1-boot/boot[:,[q.columns.get_loc('AP')]]),[2.5,97.5],axis=0)
  rm=np.sqrt((er**2).mean())
  for j,key in enumerate(q.columns):rows.append([name,lab,h,key,len(a),rm[key],abs(er[key]).mean(),er[key].mean(),a.corr(q[key]) if key!='climate' else np.nan,100*(1-rm[key]/rm.AP),lo[j],hi[j]])
pd.DataFrame(rows,columns='region season h model n RMSE MAE bias ACC gain_pct lo hi'.split()).to_csv('results/skills.csv',index=False)

from base import *
rng=np.random.default_rng(2301)
C=fit(T,len(T));Z=T-C;A=Z@W.T;raw=(T-fit(T,len(T),False))@W.T
trend=np.linalg.lstsq(X,T,rcond=None)[0][-1]*10
rows=[];series=[];maps=[];out=[];q=np.load(root/'forcing.npy');dates=(year>=2015)&(year<=2024)
for i,name in enumerate(names):
 for j in range(8):
  k=q[:,j];q[:,j]=k-X[dates]@np.linalg.lstsq(X[dates],k,rcond=None)[0]
 break
for s,label in enumerate(ss):
 sel=(season==s) if s<4 else np.ones(len(t),bool)
 b=np.nonzero(sel)[0];M=[];r=[];rr=[];clean=[];G=[]
 weights=rng.multinomial(44,np.ones(44)/44,size=400)
 for h in range(1,181):
  k=b[b+h<len(t)]
  u=A[k];v=A[k+h];r.append(corr(u,v));rr.append(corr(raw[k],raw[k+h]))
  clean.append([corr(u[m,j],v[m,j]) if m.sum()>50 else np.nan for j in range(4) for m in [~(I[k]|I[k+h])[:,W[j]>0].any(1)]])
  vals=[weights@np.array([np.bincount(year[k]-1982,weights=f[:,j],minlength=44) for j in range(4)]).T for f in [u,v,u*v,u*u,v*v]]
  n=(weights@np.bincount(year[k]-1982,minlength=44))[:,None]
  l,m,p,o,g=vals;G.append((p-l*m/n)/np.sqrt((o-l*l/n)*(g-m*m/n)))
  if h<=90:M.append(corr(Z[k],Z[k+h]))
 r,rr,M,clean=map(np.array,[r,rr,M,clean]);ci=np.nanpercentile(cross(np.array(G),1/np.e),[2.5,97.5],axis=0)
 for j,name in enumerate(names):
  tau=-1/np.log(r[0,j]);sd=A[b,j].std();eps=A[1:,j]-r[0,j]*A[:-1,j];idx=b[b<len(t)-2]
  first=np.nonzero(r[:,j]<0)[0];integral=.5+r[:first[0] if len(first) else 180,j].sum()
  idx=np.nonzero(sel&dates)[0];idx=idx[idx+1<=np.where(dates)[0][-1]]
  q0=q[idx-np.where(dates)[0][0]]
  rows.append([name,label,(T[b]@W[j]).mean(),sd,trend@W[j],cross(r,1/np.e)[j],*ci[:,j],cross(r,.5)[j],integral,cross(rr,1/np.e)[j],cross(clean,1/np.e)[j],tau,1/tau,sd*np.sqrt(2/tau),corr(eps[b[b<len(t)-2]],eps[b[b<len(t)-2]+1]),corr(q0[:,j],A[idx+1,j]-A[idx,j]),corr(q0[:,j+4],abs(A[idx+1,j]-A[idx,j]))])
  series.extend([[name,label,h+1,r[h,j],rr[h,j],clean[h,j]] for h in range(180)])
 for j in range(len(x)):maps.append([names[reg[j]],label,x[j],y[j],dep[j],trend[j],T[b,j].mean(),Z[b,j].std(),cross(M,1/np.e)[j],M[0,j],I[b,j].mean()])
 print(label,flush=True)
pd.DataFrame(rows,columns='region season SST_C sd trend_decade memory lo hi half integral no_detrend ice_screen OU_days rate diffusion innovation_r1 heat_r wind_r'.split()).to_csv('results/memory.csv',index=False)
pd.DataFrame(series,columns='region season lag detrend no_detrend ice_screen'.split()).to_csv('results/acf.csv',index=False)
pd.DataFrame(maps,columns='region season lon lat depth trend_decade SST_C sd memory r1 ice'.split()).to_csv('results/grid.csv',index=False)

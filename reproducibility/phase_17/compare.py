import pandas as pd,numpy as np,matplotlib.pyplot as plt
from scipy.stats import norm
d=pd.read_csv('daily.csv');l=pd.read_csv('lags.csv')
rng=np.random.default_rng(1701)
fig,ax=plt.subplots(2,2,figsize=(9,6),layout='constrained')
res=[]
for g,x in d.groupby('grid'):
 y=x.difference.to_numpy()
 r=l[(l.grid==g)&(l['mode']=='raw')]
 ax[0,0].plot(r.lag,r['corr'],'o-',ms=3,label=g)
 for w in [14,28,56]:
  ix=(rng.integers(0,len(y),(2000,int(np.ceil(len(y)/w)),1))+np.arange(w))%len(y)
  def corr(k):
   # resample lagged pairs indexed by day, not observations joined across blocks
   z=np.r_[np.full(k,np.nan),y[:-k]]
   a=np.where(np.isfinite(y+z),y,np.nan)[ix].reshape(2000,-1)[:,:len(y)]
   b=np.where(np.isfinite(y+z),z,np.nan)[ix].reshape(2000,-1)[:,:len(y)]
   a-=np.nanmean(a,1)[:,None];b-=np.nanmean(b,1)[:,None]
   return np.nansum(a*b,1)/np.sqrt(np.nansum(a*a,1)*np.nansum(b*b,1))
  res.append([g,w,*np.quantile(corr(1)-corr(7),[.025,.5,.975])])
pd.DataFrame(res,columns=['grid','block','q025','median','q975']).to_csv('blocks.csv',index=False)
print(np.min(np.array(res)[:,2].astype(float)))
ax[0,0].set(title='A   OISST minus 46026, 2024',xlabel='Lag (days)',ylabel='Correlation')
ax[0,0].legend(fontsize=7)
n=np.arange(1,101)
for tau in [0,.04,.2,.79]:
 phi=(.79-tau)/(1-tau);q=1+(n-1)*(1-phi)/(1+phi)
 I=q/(1-tau+tau*q)
 ax[0,1].plot(n,I,label=f'floor {tau:g}')
ax[0,1].set(title='B   Same lag-one correlation (0.79)',xlabel='Repeated samples',ylabel='Precision');ax[0,1].legend(fontsize=8)
rho=np.linspace(0,.2,401);K=.9*np.log(19);T=(2*norm.ppf(.95))**2
def prec(n,r):return n/(1+(n-1)*r)
m=np.arange(0,101)
marg=prec(m+1,.2)-prec(m,.2)
ax[1,0].step(m[:10],marg[:10],where='mid',label='Repeat')
ax[1,0].axhline(.25,color='C1',label='Independent reference')
ax[1,0].set(title='C   Equal costs, persistent variance 0.2',xlabel='Past repeat count',ylabel='Next precision increment');ax[1,0].legend(fontsize=8)
lo=np.divide(2*K*(1-rho),1-2*K*rho,out=np.full_like(rho,np.nan),where=2*K*rho<1)
hi=np.ceil(np.divide(T*(1-rho),1-T*rho,out=np.full_like(rho,np.nan),where=T*rho<1))
a=ax[1,1];a.plot(rho,lo,label='Sequential lower');a.plot(rho,hi,label='Fixed feasible');a.axvspan(1/T,.2,color='grey',alpha=.2,label='Repeat-only impossible')
a.set(title='D   Binary gap 1, unit variance and price',xlabel='Persistent variance',ylabel='Samples',ylim=(0,100));a.legend(fontsize=7)
for p in ax.flat:p.spines[['right','top']].set_visible(False)
for e in ['pdf','svg','png','tiff']:fig.savefig('Persistence.'+e,dpi=300,**({'pil_kwargs':{'compression':'tiff_lzw'}} if e=='tiff' else {}))
print('threshold',1/T,'first switch',np.where(marg<.25)[0][0],marg[:7])

import numpy as np,pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
z=norm.ppf(.95)
def critical(s):
 return brentq(lambda c:norm.sf((c-.1)/s)+norm.sf((c+.1)/s)-.05,.1,.1+4*s)
def envelope(r,N):
 h=np.zeros((2,N+1))
 for k in range(N//5+1):
  n,m=np.tril_indices((N-5*k)//2+1)
  n=n-m
  i=2*(n+m)+5*k
  u=n/(1-r+n*r/2);v=m/(1-r+m*r/2)
  a=(u+v)/4+k/2;b=(u-v)/np.sqrt(8);c=(u+v)/2+k/(1-r)
  det=a*c-b*b
  for j,(x,y) in enumerate([(.6,1/np.sqrt(2)),(-1.2,-1.2/np.sqrt(2))]):
   val=((a+r*det)*x*x+2*x*y*b+(c+det)*y*y)/(1+a+r*c+r*det)
   np.maximum.at(h[j],i,val)
 return np.sqrt(np.maximum.accumulate(h,axis=1))
def run():
 rows=[];paths=[]
 old=pd.read_csv('../phase_21_unified_manuscript/source_data/finite_cap_oracle.csv')
 s0=brentq(lambda s:critical(s)+z*s-1.1,.01,.5)
 for r in [0,.005,.01,.02,.03,.04,.05]:
  N=400;h=envelope(r,N)
  if not r:assert np.isclose(h[0,2]**2,.512)
  mass=norm.cdf(z-h).sum(axis=0)
  I=lambda j,q:.5*np.maximum(.95-norm.cdf(norm.ppf(q)+h[j,:-1]),0).sum()
  q=brentq(lambda q:I(0,q)-I(1,.05-q),0,.05)
  k=lambda s:int(np.ceil(2*(1-r)/(s*s-2*r))) if s*s>2*r else np.nan
  kk=k(s0)
  prev=old[np.isclose(old.r,r)]
  rows.append([r,prev.expected_cost_lower_at_cap.max(),I(0,q),q,np.argmax(mass<=.05)/2 if min(mass)<=.05 else np.nan,k(1/(z+norm.ppf(.975))),kk,kk*2.5])
  paths.extend(zip([r]*(N+1),np.arange(N+1)/2,*h,mass))
 pd.DataFrame(paths,columns='r B plus_distance minus_distance required_size'.split()).to_csv('paths.csv',index=False)
 df=pd.DataFrame(rows,columns='r old_E_grid new_E_lower_cut200 qplus cap_lower_le200 old_k new_k upper'.split())
 print(df.to_string(index=False));df.to_csv('bounds.csv',index=False)
if __name__=='__main__':run()

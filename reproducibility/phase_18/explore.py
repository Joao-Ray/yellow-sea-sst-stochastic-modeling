import numpy as np
from scipy.special import ndtr
from scipy.signal import fftconvolve
def calc(t,b,W,B,h=.0025):
 x=np.arange(-10,4+h/2,h);n=len(x)-1
 shift=0 if W else -h
 f=ndtr((x+shift-(t+b-.7)*48/35)/np.sqrt(192/175))
 a=np.diff(f);hit=1-f[-1];cost=3
 if not W:a[0]+=f[0]
 k=ndtr((np.arange(1-n,n+1)*h+shift-(t-.6)/2)*np.sqrt(2))
 for j,u in enumerate(B):
  i=round((u+10)/h);hit+=sum(a[i:]);a[i:]=0
  if j==len(B)-1:break
  cost+=2.5*(1-hit)
  hit+=a@(1-k[2*n-1:n-1:-1])
  z=fftconvolve(a,np.diff(k),'valid')
  if not W:z[0]+=a@k[n-1::-1]
  a=z
 return hit,cost
if __name__=='__main__':
 for slope in [-.03,-.02,-.01,0,.01,.02,.03,.04]:
  for N in range(27,36):
   lo,hi=2.2,3.3
   for _ in range(10):
    m=(lo+hi)/2;B=m+slope*(np.arange(N+1)-10)
    e=calc(.1,.2,0,B)[0]+calc(-.0975,.0125,0,B)[0]
    if e>.04932:lo=m
    else:hi=m
   p,c=calc(1.1,0,1,B)
   if p>.9503:print(slope,N,m,e,p,c,flush=True);break

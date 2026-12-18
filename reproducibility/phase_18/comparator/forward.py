import numpy as np
from scipy.signal import fftconvolve
from scipy.special import ndtr
def run(t,b,alt):
 h=.0025;B=2.74;n=5096
 x=np.arange(-4000,1097)*h-(0 if alt else h)
 f=ndtr((x-(t+b-.7)*48/35)/np.sqrt(192/175))
 a=np.diff(f);hit=1-f[-1];cost=3
 if not alt:a[0]+=f[0]
 k=ndtr((np.arange(1-n,n+1)*h-(0 if alt else h)-(t-.6)/2)*np.sqrt(2))
 for j in range(30):
  cost+=2.5*(1-hit)
  hit+=a@(1-k[2*n-1:n-1:-1])
  z=fftconvolve(a,np.diff(k),'valid')
  if not alt:z[0]+=a@k[n-1::-1]
  a=z
 return hit,cost
tie=run(.1,.2,False)[0]+run(-.0975,.0125,False)[0]
h,c=run(1.1,0,True)
print(tie,1-h+.0001,c)
assert 0<.049992472-tie<.001 and 0<.04984579-(1-h+.0001)<.0002 and 0<28.3384752025-c<.005

import numpy as np
from scipy.signal import fftconvolve
from scipy.special import ndtr
from scipy.optimize import differential_evolution
def lower(x):
 z,b=x
 return (.9*np.log(19)-2*(z-b)**2)/max((1-z)**2/2,(z-.2+b/2)**2/2,((1-z)**2+z*z)/5)
print('restricted converse',lower((.55051,.19796)), -differential_evolution(lambda x:-lower(x),[(0,1),(0,.2)],seed=17,tol=1e-11).fun)
def backwards(t,ds,alt=False,h=.01,B=2.82,N=32):
 # probability of future hit given current lattice state
 n=round((B+10)/h); grid=h*np.arange(n)-10; delta=0 if alt else -h
 F=lambda x:ndtr((x-(t-.6)/2)*np.sqrt(2))
 k=np.diff(F(np.arange(1-n,n+1)*h+delta))[::-1]
 w=np.zeros(n);s=w.copy()
 for _ in range(N):
  s+=1-w
  w=fftconvolve(w,k)[n-1:2*n-1]+1-F(B-grid+delta)+(0 if alt else w[0]*F(-10-grid+delta))
 x=np.r_[grid,B][:,None]+delta
 G=ndtr((x-(48/35)*(np.array(ds)*(-1)+t-.5))/np.sqrt(192/175))
 a=np.diff(G,axis=0)
 if not alt:a[0]+=G[0]
 return 1-G[-1]+a.T@w,3+2.5*(a.T@s+N*G[0])
if __name__=='__main__':
 H={i:backwards(i/100,np.arange(4)*.05)[0] for i in range(-9,11)}
 tie=max(max(H[i]+H[1-i][::-1]) for i in range(1,11))
 hit,c=backwards(1.1,[.2],True)
 print(tie,1-hit+.0001,c)
 assert 0<.048994346-tie<.0004 and 0<29.6089066175-c[0]<.004
 for rho in [0,.5]:
  rng=np.random.default_rng(1717);n=200000
  x=rng.normal(.3,np.sqrt(7/12),n)
  z=rng.normal(size=n)
  a=(x-.7)*48/35;b=(-x-.5)*48/35
  hit=np.maximum(a,b)>=2.82
  for j in range(32):
   v=.1+np.sqrt(2*rho)*z+np.sqrt(2-2*rho)*rng.normal(size=n)
   a+=(v-.6)/2;b+=(-v-.6)/2;hit|=np.maximum(a,b)>=2.82
  print(rho,hit.mean())
  assert abs(hit.mean()-(.45114 if rho else .0435))<.008

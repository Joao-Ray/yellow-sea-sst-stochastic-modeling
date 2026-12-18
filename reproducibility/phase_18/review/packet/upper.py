"""Integer certificate for the continuous Phase 11 benchmark, no random sampling."""
import math
import numpy as np
from fractions import Fraction as F
from functools import lru_cache

# Compare rational thresholds if fed integers or Fraction observations.
def decide(ordinary, joint):
    assert len(ordinary)==3
    x=sum(ordinary)*F(1,3)
    p=(x-F(7,10))*F(48,35)
    m=(-x-F(5,10))*F(48,35)
    pairs=iter(joint)
    for i in range(28):
        if max(p,m)>=(F(1107,400) if i<27 else F(627,400)):
            return (1 if p>m else -1),3+i*F(5,2)
        if i<27:
            a,b=next(pairs)
            p+=(a-b-F(3,5))*F(1,2)
            m+=(b-a-F(3,5))*F(1,2)
    return 0,F(141,2)

Q=3*10**9
S=10**80
# Scale normal CDF by Q. Return integer within 1 units.
@lru_cache(None)
def primitive(w):
    # w is squared standardized displacement, 0<=w<64
    if w>=64:return Q
    a,b=w.numerator,w.denominator
    r=math.isqrt(a*S*S//b)
    s=t=S
    for n in range(1,181):
        t=t*a//(2*b*n)
        s+=(-1)**n*(t//(2*n+1))
    c=398942280401432677939946059934 # floor(10^30/sqrt(2*pi))
    return Q//2+(r*s*c*Q+S*S*10**30//2)//(S*S*10**30)

def cdf(x,v):
    h=primitive(x*x/v)
    return Q-h if x<0 else h
M=400;n=5107
def law(start,end,mu,v,shift):
 f=np.array([cdf(F(i+shift,M)-mu,v) for i in range(start,end+1)],dtype=np.int64)
 return np.maximum(0,np.diff(f)-2),np.maximum(0,f-1),np.maximum(0,Q-f-1)
def run(i,win=False):
 t=F(i,M);s=0 if win else -1
 p,L,R=law(1-n,n+1,(t-F(3,5))/2,F(1,2),s)
 p=p[:2*n-1]
 lo=L[n-1::-1];hi=R[2*n-1:n-1:-1]
 w=np.full(n,0 if win else Q,dtype=np.int64)
 w[-480:]=Q if win else 0
 V=[]; u=np.zeros(n,dtype=np.int64)
 for k in range(28):
  V.append(u if win and k<27 else w)
  if k==27:break
  if win:u=(np.convolve(u,p[::-1],"valid")+hi*Q)//Q
  z=np.convolve(w,p[::-1],'valid')
  w=(z+(hi*Q if win else lo*w[0]))//Q
  assert w.min()>=0 and w.max()<=Q
 out=[]
 for j in ([80] if win else range(0,80,5)):
  a,l,r=law(-4000,1107,F(48,35)*(t-F(j,M)-F(1,2)),F(192,175),s)
  if win:
   hits=[int(a@v)//Q+int(r[-1]) for v in V]
   return Q-hits[-1]+300000,6*Q+5*sum(Q-h for h in hits[:-1])
  a[0]+=l[0];out.append(Q-int(a@w)//Q)
 return out
if __name__=='__main__':
 H={i:run(i) for i in range(-39,41)}
 worst=max((H[i][j]+H[1-i][15-j],i,j) for i in range(1,41) for j in range(16))
 miss,cost=run(440,True)
 print(worst,miss,cost,cost/(2*Q),cost/(2*Q)/24.48)
 assert max(worst[0],miss)<=Q//20 and cost*1000<56304*Q
 assert sum(F(9409,1000)**i/math.factorial(i) for i in range(40))>11000
 assert decide([F(3)]*3,[])==(1,3) and decide([0]*3,[(0,0)]*31)==(0,F(141,2))

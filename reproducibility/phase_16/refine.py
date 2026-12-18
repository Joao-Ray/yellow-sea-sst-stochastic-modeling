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
    for i in range(33):
        if max(p,m)>=F(141,50):
            return (1 if p>m else -1),3+i*F(5,2)
        if i<32:
            a,b=next(pairs)
            p+=(a-b-F(3,5))*F(1,2)
            m+=(b-a-F(3,5))*F(1,2)
    return 0,83

Q=10**9
S=10**80
# Scale normal CDF by Q. Return integer within 2 units.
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
    return Q//2+(r*s*c*Q)//(S*S*10**30)

def cdf(x,v):
    h=primitive(x*x/v)
    return Q-h if x<0 else h
def lower(edges,mean,var):
    f=np.array([cdf(F(j,100)-mean,var) for j in edges],dtype=np.int64)
    return np.maximum(np.diff(f)-4,0),np.maximum(f-2,0),np.maximum(Q-f-2,0)

def certify(t,alt=False,b=F(0)):
    # State j/100, j=-1000,...,289. Ceiling for null, floor for winner.
    left=-1000; right=282; n=right-left
    d=0 if alt else -1
    I=F(96,175)
    a,L,R=lower(range(left+d,right+d+1),I if alt else I*(F(5,2)*(t-b-F(1,10))-1),2*I)
    p,B,T=lower(range(1-n+d,n+d+1),(t-F(3,5))/2,F(1,2))
    if not alt:a[0]+=L[0]
    hit=int(R[-1])
    cost=6*Q
    # For starting index j, increments >= n-j hit, increments < -j exit below.
    tail=T[2*n-1:n-1:-1]
    low=B[n-1::-1]
    for i in range(32):
        assert 0<=a.min() and int(a.sum())+hit<=Q
        cost+=5*(Q-hit)
        hit+=int(a@tail)//Q
        z=np.convolve(p,a,mode='valid')//Q
        if not alt:z[0]+=int(a@low)//Q
        a=z
    return (Q-hit,cost) if alt else Q-int(a.sum())

@lru_cache(None)
def H(i,j):return certify(F(i,100),b=F(j,100))
def check():
    tie=max((H(i,j)+H(1-i,15-j),i,j) for i in range(1,11) for j in range(0,20,5))
    miss,cost=certify(F(11,10),True)
    assert tie[0] <= Q//20 and miss+100000 <= Q//20 and F(cost,2*Q)/F(237715,10000)<F(1246,1000)
    assert sum(F(9588,1000)**i/math.factorial(i) for i in range(30))>10000
    assert decide([F(277,100)]*3,[])==(1,3) and tie[0]==48994346 and miss==46178402 and cost==59217813235
    print(tie,miss+100000,cost/2e9)
if __name__=='__main__':check()

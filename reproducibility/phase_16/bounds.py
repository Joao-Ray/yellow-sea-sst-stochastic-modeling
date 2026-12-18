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
        if max(p,m)>=F(29,10):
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

def certify(t,alt=False):
    # State j/100, j=-1000,...,289. Ceiling for null, floor for winner.
    left=-1000; right=290; n=right-left
    d=0 if alt else -1
    I=F(96,175)
    a,L,R=lower(range(left+d,right+d+1),I if alt else I*(F(5,2)*(t-F(1,10))-1),2*I)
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

if __name__=='__main__':
    assert decide([3]*3,[])==(1,3)
    assert decide([0]*3,[(0,0)]*32)==(0,83)
    assert decide([-3]*3,[])==(-1,3)
    H={i:certify(F(i,40)) for i in [-3,-2,0,2,3,4]}
    print('One-sided upper in billionths at theta=i/40',H)
    tie=max(H[4]+H[-3],H[3]+H[-2],H[2]+H[0])
    miss,cost=certify(F(11,10),True)
    print('Tie upper, miss upper including wrong crossing in billionths, cost upper in half-billionths',tie,miss+100000,cost)
    assert tie<=Q//20 and miss+100000<=Q//20 and cost<61*Q
    assert tie==48619427 and miss+100000==48735430 and cost==60688690360
    z=F(55051,100000)
    beta=F(12,5)-4*z
    k=F(9,5)*sum(F(9,10)**(2*j+1)/(2*j+1) for j in range(100))
    rate=max((1-z)**2/2,(z-F(1,5)+beta/2)**2/2,((1-z)**2+z*z)/5)
    assert 0<beta<F(1,5) and (k-2*(z-beta)**2)/rate>F(237715,10000)
    assert F(cost,2*Q)/F(237715,10000)<F(1277,1000)
    assert sum(F(986,100)**i/math.factorial(i) for i in range(20))>10000
    assert F(32**181,math.factorial(181))<F(1,10**59)
    # Machin identity, even number of alternating terms gives lower bound.
    def atan_bound(q,n):
        return sum(F((-1)**i,(2*i+1)*q**(2*i+1)) for i in range(n))
    lo=16*atan_bound(5,30)-4*atan_bound(239,31)
    hi=16*atan_bound(5,31)-4*atan_bound(239,30)
    c=398942280401432677939946059934
    assert 2*hi*c*c < 10**60 < 2*lo*(c+1)**2

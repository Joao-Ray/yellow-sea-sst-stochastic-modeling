"""One-sided directed lower masses and symmetric factor integration."""
from flint import arb as A,ctx
import numpy as np
from functools import lru_cache
ctx.prec=128
Q=3_000_000_000
grid=np.arange(-1200,554) # steps 1/200, round both barriers up
N=len(grid)
@lru_cache(None)
def cdf(i,d):
    # Q times Phi(i/sqrt(d)), rounded down with <2 units lost
    if i<0:return Q-1-cdf(-i,d)
    x=Q/2*(1+(A(i)/(2*A(d)).sqrt()).erf())
    y=x.floor().unique_fmpz()
    if y is None:
        assert x>Q-1
        return Q-1
    return int(y)
def vector(start,stop,a,b,d):
    return np.fromiter((cdf(a*j+b,d) for j in range(start,stop)),dtype=np.int64)
def bins(t):return np.maximum(0,np.diff(t)-1)
def prob(s,k):
    # factor center k/4. 400 times score increment, variance 79600
    t=vector(1-N,N+1,2,120-20*s-5*s*k,79600)
    jump=bins(t)[::-1].copy()
    tail=(Q-1-t[N:])[::-1]
    v=(grid>=314).astype(np.int64)*Q
    for _ in range(27):
        v=(np.convolve(jump,v,'valid')+tail*Q)//Q
    # initial score scaled by 14000
    t=vector(-1200,555,70,(3-s)*3840,215040000)
    return int(bins(t)@v)//Q+int(Q-1-t[-1])
total=A(0)
for k in range(-19,20,2):
    x,y=prob(1,k),prob(-1,k)
    assert 0<x<Q and 0<y<Q
    union=A(x+y)/Q-A(x)*y/Q**2
    total+=union*(-A(k)**2/32).exp()/(2*A.pi()).sqrt()/2
    print(k,x,y)
total*=1-(1+A(27)/199)/96
print('lower enclosure',total)
assert total>A('.052358')

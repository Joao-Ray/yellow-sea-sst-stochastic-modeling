"""Streaming decisions. Each item is a paid scalar or a raw Phase 11 pair."""
from math import log,ceil,sqrt
from statistics import NormalDist
def decide(records,k=1,b=0,sigma=sqrt(2),power=.95,joint=True):
    delta=k-2*b
    if delta<=0:raise ValueError('No guaranteed information')
    I=delta**2/(2*sigma**2)
    A=log(40)
    x=NormalDist().inv_cdf(power+.025)
    N=ceil((x+sqrt(x*x+2*A))**2/(2*I))
    total=0
    it=iter(records)
    for n in range(1,N+1):
        v=next(it)
        total+=v[0]-v[1] if joint else v
        if delta*(abs(total)-n*(k*.1+b))/sigma**2-n*I>=A:
            return (1 if total>0 else -1),n
    return 0,N
if __name__=='__main__':
    assert decide([(0,0)]*57)==(0,57)
    assert decide([(2,0)]*57)==(1,6)
    assert decide([(0,2)]*57)==(-1,6)
    for E in [2,-2]:
        for theta in [-1,0,1]:
            b=0 if E>0 else -theta
            D=(2*E+b+theta)/3
            assert abs(3*D-2*E-b-theta)<1e-10
            for noise in [-.04,.04]:
                assert round(3*(D+noise)-4 if E>0 else -b-noise)==theta

"""Lazy sampler callbacks O(), C(), J() return only purchased data."""
from math import exp
def decide(O,C,J,rng):
    y=sum(O() for _ in range(3))/3
    first,second=J()
    signs=(1,-1)
    u=[48/35*(s*(y-.1)-.6)+(s*(first-second)-.6)/2 for s in signs]
    for s,x in zip(signs,u):
        if x>=3.06:
            return s,5.5
    for i in range(1,66):
        delta=O()-C()
        for j,s in enumerate(signs):
            w=u[j]+.4*(s*delta-.6)
            if w>=3.06 or rng.random()<exp(-2*(3.06-u[j])*(3.06-w)/.32):
                return s,5.5+2*i
            u[j]=w
    return 0,135.5
def guard(J):
    mean=sum(a-b for a,b in (J() for _ in range(48)))/48
    return int(mean>.6)-int(mean<-.6),120
if __name__=='__main__':
    class Uniform:
        def random(self):return .9999999
    assert decide(lambda:0,lambda:0,lambda:(0,0),Uniform())==(0,135.5)
    assert decide(lambda:0,lambda:0,lambda:(-10,0),Uniform())==(-1,5.5)
    assert guard(lambda:(1,0))==(1,120)

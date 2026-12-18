"""Secondary floating point check via dense backward recursion. No proof claims."""
import math
import numpy as np

def cdf(x,mean,v):
    return np.array([.5*math.erfc((mean-r)/math.sqrt(2*v)) for r in x])

def check(t,winner=False):
    mesh=np.arange(-1000,291)*.01
    n=len(mesh)-1
    shifts=np.arange(-n+1,n+1)*.01
    if not winner:
        shifts-=.01
        mesh-=.01
    initial=cdf(mesh,.32/(.25+1/3) if winner else (.32/(.25+1/3))*(2.5*(t-.1)-1),.64/(.25+1/3))
    if winner:
        assert t==1.1
    else:
        initial[0]=0
    kernel=cdf(shifts,(t-.6)/2,.5)
    transitions=np.stack([np.diff(kernel[n-1-j:2*n-j]) for j in range(n)])
    if not winner:
        transitions[:,0]+=kernel[n-1::-1]
    stop=1-kernel[-1:n-1:-1]
    values=np.zeros((n,2))
    for r in range(32):
        values=transitions@values
        values[:,0]+=stop
        values[:,1]+=2.5
        if winner:
            values[:,1]+=2.5*r*kernel[n-1::-1]
    hit,cost=np.diff(initial)@values
    return hit+1-initial[-1],3+cost+initial[0]*80

if __name__=='__main__':
    expected=np.array([.011467335,.013622693,.019155899,.026776864,.031573033,.037152092])
    estimated=np.array([check(i/40)[0] for i in (-3,-2,0,2,3,4)])
    hit,cost=check(1.1,True)
    print('Floating comparison only',estimated,hit,cost)
    assert np.all(estimated<=expected) and np.all(estimated>expected-.001)
    assert 1-hit+.0001<=.048735430 and 30.34<cost<=30.344345180

"""Independent numerical diagnostic only. No certificate and no Monte Carlo."""
import numpy as np
from scipy.special import ndtr
from scipy.signal import fftconvolve

def check(theta,b,k):
    # Positive score. Negative score equals -positive score minus a deterministic shift.
    mu=(theta+b-.7)*48/35
    sd=(48/35)*np.sqrt(.25+1/3)
    dx=1/k
    def grid(i):
        return 2.9-(np.arange(round((5.8+1.2*48/35+.6*i)*k))+.5)*dx
    def pdf(u,s):
        return dx*np.exp(-.5*(u/s)**2)/(np.sqrt(2*np.pi)*s)
    x=grid(0)
    cost=3.
    pos=ndtr((mu-2.9)/sd)
    neg=ndtr((-2.9-1.2*48/35-mu)/sd)
    p=pdf(x-mu,sd)
    mu=(theta-.6)/2
    sd=np.sqrt(.5)
    for i in range(1,33):
        cost+=2.5*p.sum()
        pos+=p@ndtr((x+mu-2.9)/sd)
        neg+=p@ndtr((-2.9-1.2*48/35-.6*i-x-mu)/sd)
        y=grid(i)
        # Kernel at target j minus source i uses -(j-i)*dx.
        kernel=pdf(-np.arange(1-len(x),len(y))*dx-mu,sd)
        p=fftconvolve(p,kernel,mode="valid")
        x=y
    return np.array([pos,neg,p.sum(),cost])

if __name__=="__main__":
    for t,b in ((.1,.2),(1.1,0),(-.1,0),(-1.1,.2)):
        results=[check(t,b,k) for k in (350,700,1400)]
        assert np.max(abs(results[1]-results[2])) < .001
        assert abs(sum(results[2][:3])-1)<.0001
        right,wrong,timeout,cost=results[-1]
        if t<0: right,wrong=wrong,right
        if abs(t)>1:
            assert right>.95126457 and cost<30.34434518
        else:
            assert right+wrong<.048619427
        print(t,b,results[2])

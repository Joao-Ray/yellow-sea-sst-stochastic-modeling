"""Package experiment. Thermometer bounds are adversarial, U is uniform."""
import csv
from math import sqrt,inf
def radii(u,c=1,Z=.04,a=.5,eps=.001,B=.006,s=.001,h=1):
    t=(1-u)*Z
    d=2*eps/a
    G=0 if t<=d else u*(Z-d/(1-u)) if t<=2*d else (u*Z+c*u*(t-2*d)/(1-c*u))/2
    return h*B+eps+u*Z-G,h*min(B,s)+eps+u*Z
def design(R,g=.4,L=.2,alpha=.05,power=.8,delta=.1):
    assert delta>2*L*alpha/(power-alpha/2) and power+alpha/2<=1
    v=min(1,max(0,(g-2*R)/(2*L)))
    q=max((power-alpha)/v,(2*power-alpha)/(1+v)) if v else inf
    if q>1:return inf,None,None
    b=max(0,power-q)
    k=delta+R+L-2*L*(alpha-2*b)/q
    assert k>L and 2*b+q<=1+1e-12
    assert b+min(q,alpha-2*b+q*v)>=power-1e-12
    return q,b,k
def policy(R,coin,read,**opts):
    q,b,k=design(R,**opts)
    if q==inf:raise ValueError('infeasible')
    if coin>=q:return 1 if coin<q+b else -1 if coin<q+2*b else 0
    x=read() # paid midpoint statistic, see supplement
    return int(x>k)-int(x< -k)
if __name__=='__main__':
    roots=[(.041+i*sqrt(.041**2-4*.04*.005))/.08 for i in (-1,1)]
    print('Known rate roots',roots)
    for u in roots:
        x,y=radii(u)
        assert abs(x-y)<1e-14
    with open('transitions.csv','w') as f:
        w=csv.writer(f)
        w.writerow('u,c,RE,RC,qE,qC,powerE,powerC,satE,satC'.split(','))
        for c in (1,.8,.4):
            for i in range(1001):
                u=i/1000
                x,y=radii(u,c)
                A,B=[design(r)[0] for r in (x,y)]
                assert A<=1 and B<=1 and (x-y)*(A-B)>=0
                sat=[design(r,g=.5)[0] for r in (x,y)]
                assert sat==[.775,.775]
                w.writerow([u,c,x,y,A,B,*[min(1,.05+(.4-2*r)/.4) for r in (x,y)],*sat])
    def gain(u):
        return u-radii(u,.8,Z=1,eps=0,B=0)[0]
    assert gain(0)<.55<gain(5/6) and gain(.99)<.55

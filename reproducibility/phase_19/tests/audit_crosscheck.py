"""Independent floating stress, never used as directed proof."""
import csv
from math import log,exp,sqrt,erfc,pi
from itertools import product
def value(q):
    return .95*log(.95/q)+.05*log(.05/(1-q))
with open('results/envelope.csv') as f:
    for row in csv.DictReader(f):
        r,b,z,q = (float(row[k]) for k in ['rho','beta','z','q'])
        R=max(.5*(1-z)**2,.5*(.2-z-b/2)**2)
        # Accumulate standardized predictive shifts from conditioning the D channel.
        penalty = [0.]
        for n in range(101):
            J = (1-r)/((1+(n-1)*r)*(1+n*r))
            penalty.append(penalty[-1]+.25*((1-2*z)**2+J)-2.5*R)
        L=min((value(q)-2*(z-b)**2-max(penalty))/R,(value(.05-q)-.72)/.18)
        assert penalty.index(max(penalty))==int(row['peak_n'])
        assert 0 < L-float(row['L']) < .00001
        assert float(row['U'])/L < float(row['ratio_upper'])
        print('rho, finite-scan lower endpoint',r,L)
y=48/35
v=(7/12)*y*y+.5
def crossing(t,b,e,s):
    mu=y*(s*(t+b-.1)-.6)+(s*t-.6)/2
    a=-2*.4*(s*(t-e)-.6)/.32
    return exp(a*(mu-3.06)+.5*v*a*a)
def bound(t,b,e):
    return sum(crossing(t,b,e,s) for s in (1,-1))
w=max((bound(i/200,j/200,k/200),i,j,k) for i,j,k in product(range(-20,21),range(41),range(-20,21)) if abs(k)*2<=j)
print('feasible grid maximum, 200 times theta,b,e',w)
assert w[0]<.049856
W=v+65*.32
print('endpoint power less rival allowance',.5*erfc((3.06-W/2)/sqrt(2*W))-exp(2*(-1.6*y-.85-3.06+v)))

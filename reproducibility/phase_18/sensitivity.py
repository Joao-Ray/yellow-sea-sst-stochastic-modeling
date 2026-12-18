from scipy.optimize import brentq
from scipy.special import rel_entr
import numpy as np
def kl(q):return rel_entr(.95,q)+rel_entr(.05,1-q)
def q(k):return brentq(lambda x:kl(x)-k,1e-25,.95,xtol=1e-15)
z=.55051;b=2.4-4*z
for g in [1,1.1,1.2]:
 # theta separation g+.1, tie .1, same auxiliary shift on positive side
 r=max((g-z)**2/2,(z-.2+b/2)**2/2,((g-z)**2+z*z)/5)
 h=(g+.2)/2
 v=(kl(.05)-2*(z-b)**2)/r
 u=brentq(lambda x:q(2*(z-b)**2+r*x)+q(2*h*h+h*h*x/2)-.05,0,100)
 print(g,v,u)

"""Exact prefix penalty and outward-rounded stopped cost bounds."""
import csv
from fractions import Fraction as F
from flint import arb as A,ctx
ctx.prec=128
def real(x):
    return A(x.numerator)/x.denominator
def kl(q):
    p=F(19,20)
    return real(p)*real(p/q).log()+real(1-p)*real((1-p)/(1-q)).log()
with open('results/envelope.csv','w') as fp:
    out=csv.writer(fp)
    out.writerow('rho,beta,z,q,peak_n,penalty,L,U,ratio_upper'.split(','))
    for rho,d,h in zip([0,10,25,50,100,250,500,1000],[197960,193078,188285,181818,166046,146404,119797,105494],[4632564,4633625,4635029,4637180,4640818,4645923,4651578,4651982]):
        r,b,q=F(rho,10000),F(d,10**6),F(h,10**8)
        z=F(3,5)-b/4
        R=(1-z)**2/2
        def penalty(n):
            return n*((1-2*z)**2/4+F(1,4)/(1+(n-1)*r)-F(5,2)*R)
        n=0
        while penalty(n+1)>penalty(n):
            n+=1
            assert n<1000
        lo=min((kl(q)-real(2*(z-b)**2+penalty(n)))/real(R),(kl(F(1,20)-q)-real(F(18,25)))/real(F(9,50)))
        L=int(float(lo)*10**5)
        assert lo>real(F(L,10**5))
        u=281253 if not rho else 359260
        out.writerow([float(r),float(b),float(z),float(q),n,str(penalty(n)),L/1e5,u/1e4,((u*100000+L-1)//L)/10000])

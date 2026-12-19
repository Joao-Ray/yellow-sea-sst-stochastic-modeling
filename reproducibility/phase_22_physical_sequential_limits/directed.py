"""Independent rational count maximization and Arb tail checks at r=3/100."""
from fractions import Fraction as F
from flint import arb,ctx
ctx.prec=160
A=lambda x:arb(x.numerator)/x.denominator
cdf=lambda x:(1+(x/arb(2).sqrt()).erf())/2
z=arb(2).sqrt()*(arb(9)/10).erfinv()
r=F(3,100)
for budget in [301,302]:
 best=[(F(-1),()),(F(-1),())]
 for k in range(budget//5+1):
  total=(budget-5*k)//2
  for n in range(total+1):
   m=total-n
   u,v=[i/(1-r+i*r/2) for i in (n,m)]
   a=(u+v)/4+F(k,2);b=(u-v)/2;c=u+v+2*k/(1-r)
   t=a*c-b*b
   for j,(x,y) in enumerate([(F(3,5),F(1,2)),(F(-6,5),F(-3,5))]):
    H=((a+r*t/2)*x*x+2*b*x*y+(c+t)*y*y)/(1+a+r*(c+t)/2)
    best[j]=max(best[j],(H,(n,m,k)))
 size=sum(cdf(z-A(h).sqrt()) for h,_ in best)
 print(F(budget,2),best,size)
 assert (size>arb(1)/20 if budget==301 else size<arb(1)/20)
s=A(2*(r+(1-r)/70)).sqrt()
cut=arb(6121)/10000
size=cdf((arb(1)/10-cut)/s)+cdf((-arb(1)/10-cut)/s)
power=cdf((arb(11)/10-cut)/s)
print('cut',cut,'size',size,'power',power)
assert size<arb(1)/20 and power>arb(19)/20
for n in [4590459675,4590459676]:
 t=arb(n)/10**11
 mass=cdf(z-(arb(36)/100+1/(2*t)).sqrt())+cdf(z-(arb(144)/100+arb(72)/(100*t)).sqrt())
 print(t,mass)
 assert (mass<arb(1)/20 if n%2 else mass>arb(1)/20)

from fractions import Fraction as F
import math
from upper import decide
from explore import calc
def atan_bound(q,n):
 return sum(F((-1)**i,(2*i+1)*q**(2*i+1)) for i in range(n))
lo=16*atan_bound(5,30)-4*atan_bound(239,31)
hi=16*atan_bound(5,31)-4*atan_bound(239,30)
c=398942280401432677939946059934
assert 2*hi*c*c < 10**60 < 2*lo*(c+1)**2
assert F(32**181,math.factorial(181))<F(1,10**59)
assert sum(F(18)**i/math.factorial(i) for i in range(20))>110000
for k in [0,26,27]:
 B=F(1107 if k<27 else 627,400)
 y=F(7,10)+B*F(35,48)
 if k==0:assert decide([y]*3,[])==(1,3)
 else:
  for delta in [0,-F(1,10**9)]:
   path=[(F(3,5),0)]*(k-1)+[(F(3,5)+2*B+delta,0)]+[(0,0)]*(27-k)
   s,t=decide([F(7,10)]*3,path)
   if not delta:assert s==1 and t==3+F(5*k,2)
   elif k==27:assert s==0
   else:assert t>3+F(5*k,2)
B=[2.7675]*27+[1.5675]
H={(i,j):calc(i/400,.2-j/80,False,B)[0] for i in range(-39,41) for j in range(16)}
w=max((H[i,j]+H[1-i,15-j],i,j) for i in range(1,41) for j in range(16))
print(w);assert w[1:]==(40,0) and w[0]<149409637/3e9

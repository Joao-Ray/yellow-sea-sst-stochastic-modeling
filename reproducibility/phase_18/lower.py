from fractions import Fraction as F
z=F('0.55051'); b=F('2.4')-4*z
R=max((1-z)**2/2,(z-F('.2')+b/2)**2/2,((1-z)**2+z*z)/5)
def loglo(x):
 if x<1:return -loghi(1/x)
 y=(x-1)/(x+1)
 return 2*sum(y**(2*j+1)/(2*j+1) for j in range(60))
def loghi(x):
 y=(x-1)/(x+1)
 return loglo(x)+2*y**121/(121*(1-y*y))
p=F('.95')
for q,k,r in [(F('.04634'),2*(z-b)**2,R),(F('.00366'),F('.72'),F('.18'))]:
 # range reduction
 x=p/q;m=0
 while x>=2:x/=2;m+=1
 v=(p*(loglo(x)+m*loglo(F(2)))+(1-p)*loglo((1-p)/(1-q))-k)/r
 print(float(q),float(v))
 assert v>F('24.48')

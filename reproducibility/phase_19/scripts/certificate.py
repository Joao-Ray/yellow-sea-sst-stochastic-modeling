"""Directed real balls. Run from phase_19."""
from flint import arb as A, ctx
from itertools import product
ctx.prec=160
y=A(48)/35
B=A(306)/100
v=4*y/5+A(1)/2
Phi=lambda z: ((z/A(2).sqrt()).erf()+1)/2
def bound(t,b,e,s):
    a=1+A(5)/2*(A(1)/5-s*(t-e))
    m=y*(s*(t+b-A(1)/10)-A(3)/5)+(s*t-A(3)/5)/2
    return (a*(m-B+a*v/2)).exp()
for T,H,E in product([-1,1],[0,2],[-1,1]):
    p=sum(bound(A(T)/10,A(H)/10,A(E)/10,s) for s in [-1,1])
    print(T,H,E,p)
    assert p<A('0.049856')
w=v+A(8)*65/25
# use lambda=2 for rival, OC mgf <=1
rival=(2*(-B-y*A(8)/5-A(17)/20+v)).exp()
p=Phi((w/2-B)/w.sqrt())-rival
z=(B-v/2)/v.sqrt()
c=A(11)/2+2*Phi(z)+A(25)/2*((B-v/2)*Phi(z)+v.sqrt()*(-z*z/2).exp()/(2*A.pi()).sqrt())
print('rival upper',rival,'power lower',p,'cost upper',c)
assert p>A('0.95713') and c<A('35.926')
h=A(1)/10
m=-2*y/5-A(1)/4-52/A(5)
var=v+A(4)/25*(130+65*64*h)
bad=Phi((m-B)/var.sqrt())
print('reused calibration terminal error lower',bad)
assert bad>A('.065') and Phi(A(-2))<A('.023')

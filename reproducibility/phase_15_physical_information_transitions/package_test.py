"""Executable paid decision and numerical endpoint checks. No data fitting."""
import numpy as np
from scipy.optimize import linprog
from transitions import design,radii,policy

def midpoint(D,aux,u,c,early,a=.5,Z=.04,eps=.001,B=.006,s=.001,h=1):
    # aux is E or C. D and aux supplied only after purchase.
    if not early:
        lo,hi=max(-B,aux-s),min(B,aux+s)
        if lo>hi+1e-12:raise ValueError('empty calibration fibre')
        return D-h*(lo+hi)/2
    # z, rz, eD, eE. Bias has symmetric independent bounds.
    values=[]
    for sign in (1,-1):
        for direction in (1,-1):
            result=linprog([0,direction,-direction,0],
                A_ub=sign*np.array([[-u,1,0,0],[c*u,-1,0,0]]), b_ub=[0,0],
                A_eq=[[a,-a,1,-1]],b_eq=[D-aux],
                bounds=[(0,Z) if sign>0 else (-Z,0),(-Z,Z),(-eps,eps),(-eps,eps)])
            if result.success: values.append(direction*result.fun)
            elif result.status!=2: raise ArithmeticError(result.message)
    if not values:raise ValueError('empty early fibre')
    return D+(min(values)+max(values))/2

def decide(coin,acquire,u,c,early,**opts):
    R=radii(u,c)[0 if early else 1]
    return policy(R,coin,lambda:midpoint(*acquire(),u,c,early),**opts)

if __name__=='__main__':
    assert decide(.999,None,.7,.4,True)==0
    rng=np.random.default_rng(1501)
    for i in range(250):
        u,c=rng.random(2)
        r=u*rng.uniform(c,1)
        z,b,ed,ee,ec,U=rng.uniform(-1,1,6)*[.04,.006,.001,.001,.001,.2]
        S=rng.normal()
        D=S-r*z+b+ed+U
        E=S-r*z-.5*(1-r)*z+b+ee+U
        for early,aux,R in zip([True,False],[E,b+ec],radii(u,c)):
            x=midpoint(D,aux,u,c,early)
            assert abs(x-S-U)<=R+1e-8
            assert decide(.1,lambda:(D,aux),u,c,early) in [-1,0,1]
    # Direct integration of the policy over the common uniform variable.
    for R in np.linspace(.002,.047,451):
        for g in [.4,.5]:
            q,b,k=design(R,g=g)
            def prob(mu):return b+q*np.clip((mu+.2-k)/.4,0,1)
            mu=np.linspace(-.1-R,.1+R,101)
            assert max(prob(mu)+prob(-mu))<=.05+1e-12
            assert prob(.1+g-R)>=.8-1e-12
    off=design(radii(.7,.4)[0])[0]
    on=design(radii(.7,1)[0])[0]
    print('500 raw-channel checks and 902 direct integrations passed. Diagnostic break-even',off-on)
    assert design(.035,g=.35)[0]==float('inf') and design(radii(.7)[0],g=.35)[0]<1
    assert design(.002,g=.31)[0]<1 and design(.007,g=.31)[0]==float('inf')
    assert all(design(t,g=.33)[0]==float('inf') for t in radii(.7))
    assert design(radii(.7)[0]-.005,g=.33)[0]<1

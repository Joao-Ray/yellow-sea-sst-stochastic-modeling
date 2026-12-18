"""Saddle design for one persistent Gaussian effect. All values are scenarios."""
import numpy as np
from scipy.optimize import minimize,minimize_scalar,brentq
from scipy.stats import norm
import pandas as pd

def solve(g,B,h,rho,prices,s,level=1.):
    """Primal: minimum relaxed price to attain level units of profiled KL.
    An independent dual uses a convex epigraph and returns its maximal constraint violation.
    """
    inv=np.linalg.inv([[1,rho],[rho,1]])
    prices=np.asarray(prices,float)
    def terms(x):
        z,b=x
        v=np.array([g-z,-z])
        rates=np.array([(g-z)**2,max(abs(z)-h*(2*B-abs(b)),0.)**2,v@inv@v])/(2*prices)
        return (z-b)**2/(2*s),rates
    bounds=[(-2*g,2*g),(-B,B)]
    def minimize_weight(w):
        def func(x):
            prior,rates=terms(x)
            return prior+rates@w
        result=minimize(func,[g/2,0.],bounds=bounds,method='SLSQP',options={'ftol':1e-12})
        return result.fun,result.x
    # Relaxed price LP with exchange of least-favourable alternatives.
    from scipy.optimize import linprog
    cut=[(0.,0.),(g,0.),(g/2,0.)]
    for step in range(100):
        prior,matrix=zip(*[terms(x) for x in cut])
        lp=linprog(prices*0+1,A_ub=-np.asarray(matrix),b_ub=np.asarray(prior)-level,
                   options={'primal_feasibility_tolerance':1.e-9})
        assert lp.success
        value,x=minimize_weight(lp.x)
        if value>level-1e-7:break
        cut.append(x)
    # At fixed total price the dual chooses a common adversarial displacement.
    def epi(v):
        prior,rates=terms(v[:2])
        return v[2]-prior-rates*lp.fun
    dual=minimize(lambda v:v[2],[*x,level+.01],bounds=bounds+[(0,None)],
                  constraints={'type':'ineq','fun':epi},method='SLSQP',options={'ftol':1e-12})
    assert abs(value-level)<1e-5 and abs(dual.fun-level)<1e-5
    return lp.x/prices,lp.fun,x,level-value,dual.fun-value

def check():
    rows=[]
    for B,h in [(.2,.5),(.5,1.)]:
        for rho in [-.5,0,.5]:
            for s in [.02,.1,1.,np.inf]:
                for p in [1.,2.,2.5,3.,4.,8.]:
                    counts,price,x,err,gap=solve(1,B,h,rho,[1,1,p],s)
                    rows.append([B,h,rho,s,p,*counts,price,*x,err,gap])
    df=pd.DataFrame(rows,columns='B h rho s joint_price ordinary calibration joint total z beta shortfall gap'.split())
    df.to_csv('results/frontier.csv',index=False)
    print(df[['shortfall','gap']].abs().max())
    print(df.query('B==.2 and rho==0 and s>0.5').round(5).to_string(index=False))

if __name__=='__main__':check()

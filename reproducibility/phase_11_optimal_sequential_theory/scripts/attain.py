"""Finite-dimensional sufficient statistics for a two-stage saddle design.
This scenario uses a common scalar in contrast units, not a seawater sensor.
"""
from frontier import solve
import numpy as np
import pandas as pd
from scipy.stats import norm,beta
from scipy.optimize import minimize

def plan(alpha,tau,B=.2,h=.5,g=1.,rho=0.,prices=(1,1,2.5)):
    L=np.log(1/alpha)
    zcrit=norm.isf(alpha/4)
    goal=.5*(zcrit+L**.25)**2
    n,_,_,_,_=solve(g,B,h,rho,prices,tau**2*goal)
    n=np.ceil(goal*n).astype(int)
    cov=np.zeros((4,4))
    cov[:2,:2]=np.eye(2)
    cov[2:,2:]=[[1,rho],[rho,1]]
    use=np.repeat(n,[1,1,2])
    V=cov/np.maximum(use[:,None],1)+tau**2
    ix=use>0
    prec=np.zeros((4,4))
    prec[np.ix_(ix,ix)]=np.linalg.inv(V[np.ix_(ix,ix)])
    def point(b,e,d):
        return np.array([d+b,b+e,d+b,b])
    def distance(t):
        d=point(t[0],t[1],g)-point(t[2],t[3],0)
        return d@prec@d
    opt=minimize(distance,[B/2,0,B/2,0],method='SLSQP',
                 bounds=[(0,B),(-h*B,h*B)]*2,
                 constraints={'type':'ineq','fun':lambda t:h*t[::2]-abs(t[1::2])},
                 options={'ftol':1.e-10,'maxiter':500})
    delta=point(opt.x[0],opt.x[1],g)-point(opt.x[2],opt.x[3],0)
    a=prec@delta/np.sqrt(opt.fun)
    assert a[0]+a[2]>0 and abs(a@V@a-1)<1e-7
    # Exact support over the three nuisance vertices. Protect size against optimizer error.
    shifts=[a@point(b,e,0) for b,e in [(0,0),(B,-h*B),(B,h*B)]]
    gap=g*(a[0]+a[2])+min(shifts)-max(shifts)
    assert gap>np.sqrt(2*goal)-1.e-4
    fallback=int(np.ceil(2*(1-rho)*(2*zcrit/g)**2))
    return n,a,min(shifts),max(shifts),gap,fallback

def run():
    rng=np.random.default_rng(1105)
    rows=[]
    for alpha in [.05,.005,.00005,1.e-12,1.e-40]:
        for tau in [.5,1/np.sqrt(np.log(1/alpha))]:
            n,a,mi,ma,gap,m=plan(alpha,tau)
            z=norm.isf(alpha/4)
            k=(1-2*alpha)*np.log((1-alpha)/alpha)
            _,lower,*_=solve(1,.2,.5,0,[1,1,2.5],tau**2*k)
            paid=n@[1,1,2.5]
            ceiling=paid+2.5*m*norm.cdf(z-gap)
            for theta in [-1.1,-.10,0,.10,1.10]:
                for b,e in [(0,0),(.2,-.1),(.2,.1)]:
                    R=5000
                    data=np.array([theta+b,b+e,theta+b,b])+rng.normal(0,tau,(R,1))+rng.normal(size=(R,4))/np.sqrt(np.maximum(1,np.repeat(n,[1,1,2])))
                    score=data@a
                    d=(a[0]+a[2])*.10
                    call=(score>d+ma+z).astype(int)-(score<-d+mi-z)
                    need=call==0
                    back=theta+rng.normal(size=R)*np.sqrt(2/m)
                    call[need]=((back>.10+z*np.sqrt(2/m)).astype(int)-(back<-.10-z*np.sqrt(2/m)).astype(int))[need]
                    right=call*theta>.1
                    wrong=(call!=0)&~right
                    cost=paid+need*2.5*m
                    mu=a@np.array([theta+b,b+e,theta+b,b])
                    exact_need=norm.cdf(d+ma+z-mu)-norm.cdf(-d+mi-z-mu)
                    exact_cost=paid+2.5*m*exact_need
                    if abs(theta)>1: assert exact_cost<=ceiling+1.e-8
                    kerr=wrong.sum()
                    rows.append([alpha,tau,theta,b,e,*n,m,k*lower,ceiling,paid,wrong.mean(),right.mean(),(call==0).mean(),cost.mean(),np.quantile(cost,.95),exact_cost,beta.ppf(.975,kerr+1,R-kerr)])
    df=pd.DataFrame(rows,columns='alpha tau theta bias gain_offset nO nC nJ fallback minimax_lower separated_upper first_cost wrong correct abstain mean p95 exact_cost wrong_upper'.split())
    df.to_csv('results/attain.csv',index=False)
    print(df.query('abs(theta)>1').groupby(['alpha','tau']).agg({'minimax_lower':'first','separated_upper':'first','wrong':'max','correct':'min','mean':'max'}).to_string())
if __name__=='__main__':run()

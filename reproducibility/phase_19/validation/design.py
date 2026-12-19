"""Prospective fixed-design scenarios, Gaussian, independent deployment blocks."""
import numpy as np
from scipy.stats import chi2
from pathlib import Path
import csv

def v(n,rho):
    k=np.arange(1,n)
    return (n+2*((n-k)*rho**k).sum())/n**2

def power(n,m,rho,tau):
    # Two projections in order (additive test, input test).
    ratio=1+tau**2/(np.array([5.,8.])*v(n,rho))
    return chi2.sf(chi2.isf(.025,m-1)/ratio,m-1)

rows=[]
for rho in [0.,.5,.8,.95]:
    for tau in [.5,1.,2.]:
        m=next(m for m in range(2,100000) if min(power(60,m,rho,tau))>=.975)
        n=next(n for n in range(1,61) if min(power(n,m,rho,tau))>=.975)
        p=power(n,m,rho,tau)
        # SE of noise-subtracted contrast variances assuming both components present.
        se=(tau**2+np.array([5.,8.])*v(n,rho))*np.sqrt(2/(m-1))
        rows.append([rho,tau,m,n,*['%.8f'%x for x in [1/v(n,rho),*p,*se]]])
with Path(__file__).with_name('planning.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('rho tau_over_sigma blocks records_per_level neff power_A power_B se_var_A se_var_B'.split())
    w.writerows(rows)

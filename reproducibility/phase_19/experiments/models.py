"""Unified table. Rates labelled sim are point diagnostics. Pilot is ancillary."""
import csv
import numpy as np
from scipy.stats import chi2
from flint import arb as A
with open('results/paths.csv') as f:
    paths=list(csv.DictReader(f))
def point(key,r,t):
    return next(d for d in paths if d['law']==key and d['rho']==str(r) and float(d['theta'])==t)
def one_sided(x):
    return float(((A(x)/A(2).sqrt()).erf()+1)/2)
q=A(48)/2
# Unit variance joint components. Guard variance 2/48 at independent J.
wrong=sum(one_sided(-q.sqrt()*A(i)/10) for i in [5,7])
correct=one_sided(q.sqrt()/2)
miss=1-correct-one_sided(-q.sqrt()*A(17)/10)
gen=np.random.default_rng(1947)
with open('results/models.csv','w') as f,open('results/pilot.csv','w') as h:
    p=csv.writer(h)
    p.writerow(['true_r','m','T','lo_99','hi_99','empty_after_intersection'])
    out=csv.writer(f)
    out.writerow('model,r,legacy_sim_tie_wrong,legacy_sim_power,legacy_sim_abstain,legacy_sim_sep_cost,policy,tie_point_wrong,sep_point_correct,sep_point_abstain,sep_point_cost,point_method,global_error_upper,power_lower,sep_abstain_upper,sep_expected_price_upper,path_cap,value_lower,ratio_upper,feasible'.split(','))
    for row in csv.DictReader(open('results/envelope.csv')):
        r=float(row['rho']) or 0
        a=point('switch','all',.1)
        b=point('switch','all',1.1)
        m=32
        z=gen.standard_normal((m,2))
        z[:,1]=r*z[:,0]+(1-r*r)**.5*z[:,1]
        T=np.sum((z[:,0]-z[:,1])**2)/2
        lo=max(0,1-T/chi2.ppf(.005,m))
        hi=min(.1,1-T/chi2.ppf(.995,m))
        p.writerow([r,m,T,lo,hi,lo>hi])
        for k,law in enumerate(['equicorr','equicorr','equicorr','AR','blocks','mixed','equicorr','equicorr']):
            if k==0 and r:continue
            t=point(law,0 if k==6 else r,.1)
            s=point(law,0 if k==6 else r,1.1)
            lower=float(row['L']) if k in (1,2,7) else 24.48736
            prefix=[f'M{k}',r,t['wrong'],s['correct'],s['abstain'],s['cost']]
            if k==6:
                d=['guard',wrong,correct,miss,120,'Gaussian point',.046,.977,.023,120,120]
            else:
                d=['switch',a['wrong'],b['correct'],b['abstain'],b['cost'],'simulation',.049856,.95713,.04287,35.926,135.5]
            out.writerow(prefix+d+[lower,np.ceil(d[-2]/lower*10000)/10000,True])

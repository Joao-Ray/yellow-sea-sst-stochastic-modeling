"""Test robustness to an independent finite noise calibration sample."""
from scipy.stats import f,chi2
import csv
import numpy as np
n=60
k=np.arange(1,n)
v=(n+2*sum((n-k)*.8**k))/n**2
with open('validation/uncertain.csv','w') as fp:
    out=csv.writer(fp)
    out.writerow(['noise_df','null_error_if_variance_10pct_higher_at_77','power_B_at_77','blocks_for_both','limit_power_B'])
    for d in (10,30,60,120,300,1000):
        r=1+1/(8*v)
        def power(m):
            return f.sf(f.isf(.025,m-1,d)/r,m-1,d)
        limit=chi2.cdf(r*chi2.ppf(.025,d),d)
        m=np.arange(2,10002)
        idx=np.where(power(m)>=.975)[0]
        out.writerow([d,chi2.sf(chi2.isf(.025,76)/1.1,76),power(77),int(m[idx[0]]) if len(idx) else 'none through 10001',limit])

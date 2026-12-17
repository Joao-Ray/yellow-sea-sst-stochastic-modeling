import pandas as pd,numpy as np
from sparse import z,dates,root
import hashlib
P='../phase_09_optimal_observation/phase_09c/'
print(pd.read_csv(P+'RSRI_RESULTS.csv').to_string(index=False))
e=pd.read_csv(P+'EOF_RESULTS.csv').iloc[-1]
print(e.contrast_radius,round(e.field_coverage*365))
h=pd.read_csv(P+'OSSE_RESULTS.csv.gz')
print('HYCOM',h.date.nunique(),len(h),h.decision.abs().sum())
O=z['O'].astype(float)
mu=O[:365].mean(0)
V=np.linalg.svd(O[:365]-mu,full_matrices=False)[2][:20].T
q=-2*z['w']*(z['E']-z['T'])
drift=np.abs((q*((O-mu)-(O-mu)@V@V.T)).sum(1))
cal=drift[dates.year==2024]
print('projection only same calibration',np.sort(cal)[int(np.ceil(.95*(len(cal)+1)))-1])
print('budget matched',pd.read_csv('results/catalogue.csv').to_string(index=False))
for p in [root/'fields.npz',*sorted((root/'cert6').glob('NorthSeaWide202[345].nc'))]:
    print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())

import numpy as np,pandas as pd
from explore import calc
N=400000
rows=[]
for phase,B in [(17,[2.74]*31),(18,[2.7675]*27+[1.5675])]:
 h,c=calc(1.1,0,1,B)
 e=calc(.1,.2,0,B)[0]+calc(-.0975,.0125,0,B)[0]
 print(phase,e,h,c)
 if phase==18:assert e<149409637/3e9 and h-.0001>1-147247087/3e9 and c<168752685865/6e9
 for rho,sd in [(0,.5),(.005,.5),(.01,.5),(.05,.5),(.5,.5),(0,.6)]:
  rng=np.random.default_rng(1801)
  y=.3+rng.normal(size=N)*np.sqrt(sd**2+1/3)
  z=rng.normal(size=N)
  p=(y-.7)*48/35;m=(-y-.5)*48/35
  hit=np.maximum(p,m)>=B[0]
  for b in B[1:]:
   x=.1+np.sqrt(2*rho)*z+np.sqrt(2-2*rho)*rng.normal(size=N)
   p+=(x-.6)/2;m+=(-x-.6)/2;hit|=np.maximum(p,m)>=b
  rows.append([phase,rho,sd,N,hit.sum(),hit.mean(),np.sqrt(hit.mean()*(1-hit.mean())/N)])
pd.DataFrame(rows,columns=['phase','rho','sdU','n','hits','rate','mcse']).to_csv('stress.csv',index=False)

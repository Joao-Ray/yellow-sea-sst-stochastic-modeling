from base import *
from scipy.stats import spearmanr
from scipy.signal import welch
from scipy.interpolate import RegularGridInterpolator
from scipy.stats import norm
from scipy.special import ndtr
R=T@W.T;out=[]
for label,a,b in [('early',1982,2003),('late',2004,2025),('full',1982,2025)]:
 z=(year>=a)&(year<=b)
 for meth,h in [('linear',X),('no_trend',X[:,:-1]),('three_harmonics',X[:,[0,1,2,3,7,8,9,13]])]:
  A=R-X[:, :h.shape[1]]@np.linalg.lstsq(h[z],R[z],rcond=None)[0] if meth!='three_harmonics' else R-h@np.linalg.lstsq(h[z],R[z],rcond=None)[0]
  for s in range(4):
   ii=np.where(z&(season==s))[0];L=[]
   for lag in range(1,181):
    k=ii[ii+lag<=np.where(z)[0][-1]]
    L.append(corr(A[k],A[k+lag]))
   for n,v in zip(names,cross(np.array(L),1/np.e)):out.append([label,meth,ss[s],n,v])
pd.DataFrame(out,columns='period model season region memory'.split()).to_csv('results/sensitivity.csv',index=False)
A=R-fit(R,len(t));f,P=welch(A,axis=0,nperseg=1024)
pd.DataFrame(np.c_[f,P],columns=['freq_day',*names]).to_csv('results/spectrum.csv',index=False)
q=np.load('../phase_16/glorys_shelf_2024.npz');mld=RegularGridInterpolator((q['y'],q['x']),q['mlotst'])(np.c_[y,x])
g=pd.read_csv('results/grid.csv');g=g[g.season=='JJA'].copy();g['MLD_Aug24']=mld
g.to_csv('results/physics.csv',index=False)
for col in ['depth','MLD_Aug24']:
 u=g[(g[col]>0)&g.memory.notna()];print(col,len(u),spearmanr(u[col],u.memory).statistic)
D=pd.read_csv(root/'pred/daily.csv.gz',parse_dates=['date']);D['year']=D.date.dt.year
rows=[]
for (name,h,model),u in D.groupby(['region','h','model']):
 z=[]
 for yr in range(2019,2026):
  tr=u[u.year<yr];te=u[u.year==yr];err=tr.obs-tr.forecast;E=te.obs-te.forecast
  q=np.quantile(abs(err),.95,method='higher');sd=err.std()
  a=E/sd;cr=sd*(a*(2*ndtr(a)-1)+2*norm.pdf(a)-1/np.sqrt(np.pi))
  z.extend(zip(abs(E)<=q,np.full(len(E),2*q),cr))
 rows.append([name,h,model,*np.mean(z,axis=0)])
pd.DataFrame(rows,columns='region h model coverage width gaussian_crps'.split()).to_csv('results/intervals.csv',index=False)

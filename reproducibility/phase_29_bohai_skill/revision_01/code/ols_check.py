"""Reconstruct the frozen fits and baseline diagnostics from archived annual ranks."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr
root=Path(__file__).resolve().parent
a=pd.read_csv(root/'inputs.csv').sort_values(['year','cell'])
assert len(a)==3069 and not a.duplicated(['year','cell']).any()
def grid(k):
    return (a.pivot(index='year',columns='cell',values=k).to_numpy()-50)/99
y,u,v=map(grid,['rank_skill','rank_T','rank_I'])
d=np.array([y[:j-1].mean(0) for j in range(5,31)])
recent=np.array([y[:j].mean(0) for j in range(5,31)])
y,u,v=y[5:],u[5:],v[5:]
co=pd.read_csv(root/'coefficients.csv').set_index('model')
fits={'D':d,'D_prime':recent}
log=[]
for k,reg in [('H',[d]),('T',[d,u]),('I',[d,v])]:
    X=np.stack(reg,-1)
    xx=X[:14].reshape(-1,len(reg)); yy=y[:14].ravel()
    beta=np.linalg.lstsq(xx,yy,rcond=None)[0]
    np.testing.assert_allclose(beta,co.loc[k].dropna(),atol=1e-11)
    fits[k]=X@beta
    w=xx[:,0]
    log.append([k,*[np.corrcoef(w,yy)[0,1],w.std(),yy.std(),beta[0]],
                np.corrcoef(w,xx[:,1])[0,1] if k!='H' else np.nan,
                np.corrcoef(yy,xx[:,1])[0,1] if k!='H' else np.nan])
pd.DataFrame(log,columns='fit r_D_y sd_D sd_y beta_D r_D_M r_y_M'.split()).to_csv(root/'training.csv',index=False)
p=pd.read_csv(root/'predictions.csv').sort_values(['year','cell'])
out=[]
for k,z in fits.items():
    if k in ['H','T','I']:np.testing.assert_allclose(z[15:].ravel(),p[k],atol=1e-11)
    for j in range(15,26):
        i,l=np.triu_indices(99,1)
        a1,b1=z[j].round(12),y[j].round(12)
        t=np.sign(b1[i]-b1[l]); m=np.sign(a1[i]-a1[l])
        out.append([2001+j,k,np.mean((z[j]-y[j])**2),spearmanr(a1,b1).statistic,
                    50*(1-(m*t)[t!=0].mean()),z[j].std(),np.mean(z[j]**2),2*np.mean(z[j]*y[j])])
b=pd.DataFrame(out,columns='year model mse rho loss_pct sd spread alignment'.split())
b.to_csv(root/'annual_metrics.csv',index=False)
for part in [b[b.year<2026],b[b.year==2026]]:
    tab=part.groupby('model')[['mse','rho','loss_pct']].mean()
    tab['rmse']=np.sqrt(tab.mse)
    print(tab)

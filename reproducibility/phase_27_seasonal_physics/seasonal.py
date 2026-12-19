"""Seven-day retrospective rank prediction, by season of target date."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

old=Path('../phase_26_sst_validation')
q=pd.read_csv(old/'analysis/geography.csv')
data=np.load(old/'source/daily.npz')
dates=pd.date_range('1982-01-01','2025-12-31')
T=data['T'].astype(float)
assert np.array_equal(q.lon,data['x']) and np.array_equal(q.lat,data['y'])
assert T.shape==(len(dates),651) and np.isfinite(T).all()
t=np.arange(len(dates))/365.2425
ang=2*np.pi*t[:,None]*np.arange(1,7)
X=np.c_[np.ones(len(t)),np.sin(ang),np.cos(ang),t-t.mean()]
years=np.arange(1996,2026)
regions=['Bohai','North','South','Basin']
rng=np.random.default_rng(2701)
start=rng.integers(0,10,(5000,5))
draw=np.stack([start,(start+1)%10],2).reshape(5000,10)
def corr(a,b):
    a=a-a.mean(0)
    b=b-b.mean(0)
    return (a*b).sum(0)/np.sqrt((a*a).sum(0)*(b*b).sum(0))
def fields(season):
    annual=season=='ANN'
    sy=dates.year if annual else dates.year+(dates.month==12)
    take=np.ones(len(T),bool) if annual else (dates.month%12//3==['DJF','MAM','JJA','SON'].index(season))
    rows=[]
    for yr in years:
        test=np.flatnonzero(take&(sy==yr))
        n=test[0]-30
        train=np.flatnonzero(take&(np.arange(len(T))<n))
        assert train[-1]<test[0]-30 and test[-1]<len(T)
        Z=T-X@np.linalg.lstsq(X[:n],T[:n],rcond=None)[0]
        m=np.full(len(q),91)
        for lag in range(1,91):
            ids=np.flatnonzero(m==91)
            if not len(ids):break
            j=train[train>=lag]
            a=Z[np.ix_(j-lag,ids)]
            b=Z[np.ix_(j,ids)]
            m[ids[corr(a,b)<=1/np.e]]=lag
        j=train[train>=7]
        L=corr(Z[j-7],Z[j])
        A=corr(Z[test-7],Z[test])
        rows.append([m,L,A])
        audit.append([season,yr,dates[n-1],dates[test[0]],dates[test[-1]],len(test),len(j),sum(m==91)])
    return np.stack(rows)
def rank(a):
    return (rankdata(a,axis=1)-.5)/a.shape[1]-.5
def gain(a,b):
    return 100*(1-np.sqrt(b/a))
def interval(a,b,tile):
    keys=np.unique(tile)
    w=rng.multinomial(len(keys),np.ones(len(keys))/len(keys),size=len(draw))
    def sampled(s):
        blocks=np.stack([s[:,tile==k].sum(1) for k in keys],1)
        return (blocks[draw].sum(1)*w).sum(1)
    return np.percentile(gain(sampled(a),sampled(b)),[2.5,97.5])
def fit(s,F):
    assert np.isfinite(F).all()
    for z,reg in enumerate(regions):
        ids=np.flatnonzero(q.region==z) if z<3 else np.arange(len(q))
        sub=q.iloc[ids]
        m,l,a=F[:,:,ids].transpose(1,0,2)
        M,L,Y=map(rank,[m,l,a])
        H=np.zeros_like(Y)
        for i in range(2,30):H[i]=Y[:i-1].mean(0)
        rho=corr(M[20:].T,Y[20:].T)
        pred={}
        for name,f in dict(H=[H],HM=[H,M],HL=[H,L],HLM=[H,L,M]).items():
            d=np.stack(f,-1)
            beta=np.linalg.lstsq(d[5:19].reshape(-1,len(f)),Y[5:19].ravel(),rcond=None)[0]
            pred[name]=d[20:]@beta
            coeff.append([s,reg,name,*beta])
        tile=np.floor(sub.lon.to_numpy())*100+np.floor(sub.lat.to_numpy())
        for key in ['H','HL']:
            u=(pred[key]-Y[20:])**2
            v=(pred[key+'M']-Y[20:])**2
            g=gain(u.mean(),v.mean())
            if s=='ANN':
                ref=original.query('region==@reg and lead==7 and base==@key').gain.item()
                assert abs(g-ref)<1e-8,(g,ref)
            by=gain(u.mean(1),v.mean(1))
            omit=gain(u.sum()-u.sum(1),v.sum()-v.sum(1))
            summary.append([s,reg,key,len(ids),np.median(m[20:]),np.median(rho),sum(rho>0),
                            np.sqrt(u.mean()),np.sqrt(v.mean()),g,*interval(u,v,tile),sum(by>0),omit.min(),omit.max()])
            for i,yr in enumerate(years[20:]):
                peryear.append([s,reg,key,yr,rho[i],by[i],omit[i]])
        if z<3:
            for i,yr in enumerate(years[20:]):
                part=pd.DataFrame(dict(season=s,year=yr,cell=ids,region=reg,memory=m[i+20],lag=l[i+20],skill=a[i+20],target=Y[i+20]))
                for k in pred:part[k]=pred[k][i]
                maps.append(part)

original=pd.read_csv(old/'analysis/increment.csv')
audit,summary,peryear,maps,coeff=[],[],[],[],[]
for s in ['ANN','DJF','MAM','JJA','SON']:
    f=fields(s)
    fit(s,f)
    print(s,'ok',flush=True)
for name,rows,cols in [
    ('summary',summary,'season region base cells median_days median_rho positive rmse0 rmse1 gain lo hi wins omit_min omit_max'),
    ('by_year',peryear,'season region base year rho gain omit_gain'),
    ('audit',audit,'season year cutoff start end days pairs censored'),
    ('fits',coeff,'season region model beta1 beta2 beta3')]:
    pd.DataFrame(rows,columns=cols.split()).to_csv(name+'.csv',index=False,float_format='%.9g')
pd.concat(maps).to_csv('maps.csv.gz',index=False,float_format='%.10g',compression={'method':'gzip','mtime':0})

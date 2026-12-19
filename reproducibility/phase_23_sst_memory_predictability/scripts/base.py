import numpy as np,pandas as pd,sys
from pathlib import Path
root=Path(sys.argv[1]);d=np.load(root/'daily.npz')
T,I,W,reg,x,y,dep=[d[k] for k in 'T I W region x y depth'.split()]
date=pd.date_range('1982-01-01','2025-12-31');year=date.year.values;season=date.month.values%12//3
names=['Bohai','North','South','Basin'];ss=['DJF','MAM','JJA','SON','All']
t=np.arange(len(date))/365.2425
a=2*np.pi*t[:,None]*np.arange(1,7)
X=np.c_[np.ones(len(t)),np.sin(a),np.cos(a),t-t.mean()]
def fit(z,n,trend=True):
 h=X if trend else X[:,:-1]
 return h@np.linalg.lstsq(h[:n],z[:n],rcond=None)[0]
def cross(R,level):
 ok=R<=level
 return np.where(ok.any(0),ok.argmax(0)+1,np.nan)
def corr(u,v):
 u=u-u.mean(0);v=v-v.mean(0)
 return (u*v).sum(0)/np.sqrt((u*u).sum(0)*(v*v).sum(0))
lags=[1,3,5,7,10,15,20,30]

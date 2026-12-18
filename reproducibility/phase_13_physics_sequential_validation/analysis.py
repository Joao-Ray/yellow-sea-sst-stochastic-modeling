import numpy as np,pandas as pd, hashlib,os
from scipy.optimize import linprog
from pathlib import Path
src=Path(os.getenv('SHELF','../phase_10a_figure_reconstruction/source_data/glorys_shelf_2024.npz'))
if src.exists():
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='30186693cd94a66912dbdfe2d76f5cdf6327be43d1c201a4cf03bd4c5c97e2ee'
    d=np.load(src)
    X,Y=np.meshgrid(d['x'],d['y'])
    S=d['sst'][7].astype(float)
    gy,gx=np.gradient(S)
    front=np.hypot(gy,gx/np.cos(np.radians(Y)))*12/111
    a=pd.DataFrame(dict(lon=X.ravel(),lat=Y.ravel(),feb=d['sst'][1].ravel(),aug=S.ravel(),
        deep=d['thetao'].ravel(),mld=d['mlotst'].ravel(),front=front.ravel()))
    a.query('122<=lon<=124 and 35<=lat<=37').dropna().to_csv('section.csv',index=False)
a=pd.read_csv('section.csv')
a['gap']=a.aug-a.deep
print('joint',len(a),a[['gap','front','mld']].median())
    
for col in ['mld','front']:
    if a[col].nunique()<2: print(col,"constant"); continue
    print(col,a[col].corr(a.gap,method='spearman'),[v[col].corr(v.gap,method='spearman') for i in range(4) if len(v:=a[(a.lon*2).astype(int)!=244+i])])
x=pd.read_csv('ocean_daily.csv')
assert (x.abstain==1).all()
z=x.pivot(index=['area','month','day'],columns='rule',values='width').reset_index()
z['delta']=z.target-z.random
rows=[]
for (area,mo),v in z.groupby(['area','month']):
    u=v.delta.to_numpy()
    # delete each contiguous seven-day window, no cyclic wrap
    loo=[np.delete(u,np.s_[i:i+7]).mean() for i in range(len(u)-6)] if len(u)>7 else [np.nan]
    rows.append([area,mo,len(u),u.mean(),min(loo),max(loo)])
out=pd.DataFrame(rows,columns='area month n mean low high'.split())
print(out)
out.to_csv('movement.csv',index=False)
rows=[]
for r in np.linspace(0,1,101):
    for i in (0,1):
        for j in (0,1):
            Z,B,e,s=2,.6,.1,.1
            R=min(B,s if j else B)+e+2*r*(min(Z,2*e/(1-r)) if i and r<1 else Z)
            H=np.array([[1,-r,1],[1,-1,1],[0,0,1]])[[0]+[1]*i+[2]*j]
            sol=linprog([-1,-r,0],np.vstack([H,-H]),[e]*(2*len(H)),bounds=[(None,None),(-Z,Z),(-B,B)])
            assert sol.success and abs(sol.fun+R)<1e-7
            rows.append([r,i,j,1+i+j,R])
t=pd.DataFrame(rows,columns='r early reference price radius'.split())
t.to_csv('exchange.csv',index=False)
print('verified',len(t))

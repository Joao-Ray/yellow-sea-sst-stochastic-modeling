import numpy as np,pandas as pd,gsw
from scipy.stats import rankdata,spearmanr
p='../phase_28_bohai_validation/'
a=pd.read_csv('layers.csv.gz');a['year']=a.month.str[:4].astype(int);a.month=a.month.str[-2:].astype(int)
b=pd.read_csv(p+'predictions.csv').query('year<2026')
b['diff']=b.M_target-b.M_inside
for z in ['0.494','9.573']:
 pr=gsw.p_from_z(-float(z),a.y.to_numpy())
 sa=gsw.SA_from_SP(a['s'+z].values,pr,a.x.values,a.y.values)
 a['r'+z]=gsw.sigma0(sa,gsw.CT_from_pt(sa,a['t'+z].values))
a['density']=a['r9.573']-a['r0.494'];a['temp']=a['t0.494']-a['t9.573'];a['sal']=a['s9.573']-a['s0.494']
a=a.merge(b,on=['year','cell'],validate='many_to_one')
assert len(a)==3960
may=a.query('month==5').dropna(subset=['mld']).copy()
may['mode']=np.isclose(may.mld,10.5288862735)
may['exceeds_depth']=may.mld>may.depth
assert may['mode'].sum()==572
may.groupby(may.depth.le(10)).agg(n=('cell','size'),mode_n=('mode','sum'),mld_gt_ETOPO=('exceeds_depth','sum')).to_csv('shallow.csv')
w=a.dropna(subset=['density','temp','sal'])
assert len(w)==3440 and w.groupby('cell').size().eq(40).all()
v=w.query('month>=3').groupby(['year','cell'])[['temp','sal','density','diff','km','depth']].mean().reset_index()
def partial(g,k):
 r=rankdata(g[['depth','km',k,'diff']],axis=0)
 x=np.c_[np.ones(len(r)),r[:,:2]]
 return np.corrcoef((r[:,2:]-x@np.linalg.lstsq(x,r[:,2:],rcond=None)[0]).T)[0,1]
def residual(k):
 z=v.pivot(index='year',columns='cell',values=k).values
 return (z-z.mean(1,keepdims=True)-z.mean(0)+z.mean()).ravel()
out=[]
for k in ['temp','sal','density']:
 r=[partial(g,k) for y,g in v.groupby('year')]
 out.append([k,np.median(r),np.corrcoef(residual(k),residual('diff'))[0,1],*r])
pd.DataFrame(out,columns=['field','median','within',*range(2016,2026)]).to_csv('spatial.csv',index=False)
d=pd.read_csv('stress.csv',parse_dates=['date'])
assert len(d)==3609 and d.groupby('date').cells.sum().eq(62).all()
d['weighted']=np.hypot(d.uflx,d.vflx)*d.cells/62
e=pd.read_csv(p+'energy.csv').set_index('year')[['net','delta']]
e['stress']=d.groupby(d.date.dt.year).weighted.sum()/d.groupby(d.date.dt.year).date.nunique()
for k in ['temp','density','sal']:
 m=w.groupby(['year','month'])[k].mean().unstack()
 e[k]=m[5]-m[2]
np.testing.assert_allclose(e.temp,e.delta,atol=1e-6)
e.to_csv('annual.csv')
rows=[]
for k in ['net','stress']:
 for h in ['temp','density']:
  r=[spearmanr(g[k],g[h]).statistic for g in [e]+[e.drop(i) for i in e.index]]
  rows.append([k,h,r[0],min(r[1:]),max(r[1:]),*r[1:]])
pd.DataFrame(rows,columns=['driver','field','rho','min','max',*e.index]).to_csv('delete_one.csv',index=False)

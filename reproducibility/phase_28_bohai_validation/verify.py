"""Verify the archived estimates offline, including the regression design from training ranks."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import rankdata,spearmanr
from docx import Document
import fitz

def read(name):
    return pd.read_csv(name+'.csv',float_precision='round_trip')
def check(x,y,tol=1e-10):
    np.testing.assert_allclose(x,y,rtol=0,atol=tol)
def rho(x,y):return spearmanr(x,y).statistic

raw=read('inputs')
assert not raw.duplicated(['year','cell']).any() and raw.shape==(31*99,5)
for v in ['rank_skill','rank_T','rank_I']:
    a=raw[v].values.reshape(31,99)
    check(rankdata(a,axis=1),a)
y,m,i=[(raw[k].values.reshape(31,99)-.5)/99-.5 for k in ('rank_skill','rank_T','rank_I')]
h=np.full_like(y,np.nan)
for j in range(2,31):h[j]=y[:j-1].mean(0)
p=read('predictions')
assert np.array_equal(raw.query('year>=2016')[['year','cell']],p[['year','cell']])
check(p.Y,y[20:].ravel())
coef=read('coefficients').set_index('model')
for k,x in zip('HTI',[[h],[h,m],[h,i]]):
    X=np.stack(x,-1)
    beta=np.linalg.lstsq(X[5:19].reshape(14*99,-1),y[5:19].ravel(),rcond=None)[0]
    check(beta,coef.loc[k].dropna())
    check((X[20:]@beta).ravel(),p[k])
p['direct']=h[20:].ravel()
s=read('scores').set_index(['year','model'])
r=read('ranking').set_index(['year','model'])
for yr,g in p.groupby('year'):
    check(rankdata(g.skill),raw.loc[raw.year==yr,'rank_skill'])
    for k in 'HTI':
        v=s.loc[yr,k]
        check(v.rmse,np.mean((g[k]-g.Y)**2)**.5)
        check(v.gain,100*(1-v.rmse/s.loc[yr,'H'].rmse))
        check(v.rho,rho(g.Y,g[k]))
        check(v.rho,r.loc[yr,k].rho)
        check(r.loc[yr,k].reranked_rmse,np.mean(((rankdata(g[k])-.5)/99-.5-g.Y)**2)**.5)
assert s.rho.abs().max()<=1
b=read('baseline')
for z in b.itertuples():
    u=p[p.year==2026] if z.period=='2026' else p[p.year<2026]
    check(z.rmse,np.mean((u[z.model]-u.Y)**2)**.5)
    check(z.rho,np.mean([rho(v[z.model],v.Y) for _,v in u.groupby('year')]))
    if z.model!='direct':assert z.gain_vs_direct<0
d=read('decomposition')
check(d.mse,d.truth+d.spread-d.alignment)
check(d.mse,read('scores').rmse**2)
e=read('equal_count')
assert len(e)==41 and np.isclose(e.gain.iloc[1:].median(),.800938,atol=.000001)
a=read('daily')
assert a.date.nunique()==len(a)==1203
check(a.shortwave+a.longwave+a.turbulent,a.net,3e-7)
f=read('energy')
check(a.groupby(a.date.str[:4]).net.sum()*.0864,f.net,1e-6)
check(f.net,f.shortwave+f.longwave+f.turbulent,2e-7)
check(rho(f.net,f.delta),.03030303,1e-7)
g=read('shared_grid')
assert g.cells.eq(61).all()
check(rho(g.net_MJ,g.delta),.07878788,1e-7)
assert read('mld_check').query("date.str.contains('-05-')",engine='python').mode_n.sum()==572
assert len(read('flux_sources'))==60 and read('nodes').query('land==0').cells.sum()==62
assert sum(x.startswith('HTTP') for x in json.load(open('slstr_sources.json'))['sha256'].values())==18
station=read('station_sources')
assert len(station)==12 and station.shelf_records.sum()==64624 and station.bohai_records.sum()==0
assert read('in_situ').empty and read('acspo_partial').cells.sum()==5201
coverage=read('reference_coverage')
scores=read('reference_scores')
assert scores.cells.min()>=10 and scores[['H','T','I']].abs().max().max()<=1
assert coverage.query('pixels==5 and days==30 and year==2026').set_index('source').cells.to_dict()=={'multi':18,'slstr':2}
cells=read('reference_cells').merge(p,on=['year','cell'],validate='many_to_one',suffixes=('_archive',''))
check(cells.skill_archive,cells.skill,1e-7)
for z in scores.query('pixels==5 and days==30').itertuples():
    w=cells[(cells.source==z.source)&(cells.year==z.year)]
    assert len(w)==z.cells
    for k in 'HTI':check(rho(w[k],w[z.reference]),getattr(z,k),1e-7)
doc=Document('Phase28_CN.docx')
assert len(doc.inline_shapes)==4 and len(doc.tables)==1
for row,k in zip(doc.tables[0].rows[1:],['H','T','I','direct'],strict=True):
    expected=[x for z in b[b.model==k].itertuples() for x in (f'{z.rmse:.4f}',f'{z.rho:.3f}')]
    assert [c.text.replace('−','-') for c in row.cells[1:]]==expected
with fitz.open('Phase28_CN.pdf') as pdf:
    assert len(pdf)==10 and all(len(pg.get_text())>500 for pg in pdf)
    assert [pg.number+1 for pg in pdf if pg.get_image_info()]==[4,5,6,7]
print('PASS: training ranks, 3 fits, 1089 cell-years, baselines, energy, satellite comparisons, coverage, Word table and PDF')

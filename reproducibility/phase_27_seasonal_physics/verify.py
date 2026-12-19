"""Read-only release checks. Run in the Phase 27 directory."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import fitz
from docx import Document
def read(name):return pd.read_csv(name+'.csv')
s=read('summary')
old=read('../phase_26_sst_validation/analysis/increment').query('lead==7 and base!="L"')
a=s.query('season=="ANN"').merge(old,on=['region','base'],validate='one_to_one')
assert len(s)==40 and len(a)==8
np.testing.assert_allclose(a.gain_x,a.gain_y,atol=1e-7)
np.testing.assert_allclose(100*(1-s.rmse1/s.rmse0),s.gain,atol=1e-6)
d=read('audit')
assert len(d)==150 and (pd.to_datetime(d.start)-pd.to_datetime(d.cutoff)).dt.days.eq(31).all()
assert (read('by_year').groupby(['season','region','base']).size()==10).all()
u=read('spring').query('cap==90 and window=="fixed" and skill_pairs=="target" and base=="H"')
assert len(u)==2
v=read('contrast')
np.testing.assert_allclose([*u.gain,u.gain.iloc[0]-u.gain.iloc[1]],v.estimate,atol=1e-6)
assert v.iloc[2].lower<0<v.iloc[2].upper
o=read('ordering')
assert sum(o.delta_target>0)==6
np.testing.assert_allclose(o.iloc[:,1:].mean(),read('ordering_blocks')['mean'])
m=read('match').query('run>0')
assert len(m)==40 and (m.median_rho<0).all() and (m.gain>0).sum()==25
t=read('transition').query('outcome=="diff"').set_index('field')
assert t.loc['delta9','positive']==10 and t.loc['mld_change','positive']==0
assert t.loc['delta9','cells']==86 and t.loc['mld_change','cells']==98
assert len(read('spring_sources'))==93 and len(read('obs_sources'))==40
for k in ['spring_sources','obs_sources']:
    assert read(k).sha256.str.fullmatch('[a-f0-9]{64}').all()
assert (read('spring_satellite').cells==17).all()
x=read('external_errors').query('region=="Basin" and subset=="paired" and source=="AMSR2"')
assert list(x.pairs)==[72,56,43]
assert sum('403' in x and 'curl' in x for x in json.load(open('ocean_sources.json'))['files'].values())==4
assert 'failed' not in json.load(open('era5_sources.json'))['hashes'].values()
with fitz.open('Phase27_CN.pdf') as doc:
    assert len(doc)==8
    assert all(len(p.get_text())>450 for p in doc)
    assert sum(len(p.get_images()) for p in doc)>=4
assert len(Document('Phase27_CN.docx').inline_shapes)==4
print('PASS: annual replication, dates, gains, ranks, matched pairs, ocean masks, source counts, observations and document structure')

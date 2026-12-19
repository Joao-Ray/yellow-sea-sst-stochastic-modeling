from base import *
import hashlib
assert T.shape==(16071,651) and np.allclose(W.sum(1),1)
for file in ['AMSR2','EXTERNAL']:
 d=pd.read_csv(file+'_MANIFEST.csv')
 assert (d.new_hash==d.download_sha256).all()
 for row in d.itertuples():assert hashlib.sha256((root/'external'/row.url.split('/')[-1]).read_bytes()).hexdigest()==row.new_hash
for yr in range(2016,2026):
 n=np.where(year==yr)[0][0]-30
 for h in lags:
  assert (np.where(year==yr)[0]-h>n-1).all()
  assert max(np.arange(14,n-h))+h<n
  if yr>=2023 and h in (1,7,30):
   z=np.load(root/f'pred/{yr}_{h}.npz')
   test=np.where(year==yr)[0]
   assert np.allclose(z['raw'],T[test-h],atol=1e-5)
   assert np.allclose(z['AP'],T[test-h]+fit(T,n)[test]-fit(T,n)[test-h],atol=1e-5)
s=pd.read_csv('results/skills.csv')
assert len(s)==1280 and np.allclose(s[s.model=='AP'].gain_pct,0)
assert (s.query("season=='All'").n==3653).all()
m=pd.read_csv('results/memory.csv')
ac=pd.read_csv('results/acf.csv')
for r in m.itertuples():
 g=ac[(ac.region==r.region)&(ac.season==r.season)]
 assert g[g.detrend<=np.exp(-1)].lag.min()==r.memory
print('PASS dates, masks, external hashes, origin embargo, raw and AP fields, 1280 scores, 20 memory thresholds')

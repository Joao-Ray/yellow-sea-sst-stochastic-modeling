"""External checks with repeated cells and fixed forecast pairs. No fitting on external observations."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
O=Path(__file__).resolve().parent.parent/'analysis'
names=['Bohai','North','South','Basin']
g=pd.read_csv(O/'geography.csv')
obs=pd.read_csv(O/'pass_means.csv.gz',parse_dates=['date'])
obs['month']=obs.date.dt.month;obs['region']=g.region.values[obs.cell]
assert not obs.duplicated(['date','cell','source']).any()
assert np.max(abs(obs.AP-obs.climate-obs.origin))<1e-6
obs['shared']=obs.groupby(['date','cell']).source.transform('size')==2
shared=obs[obs.shared].copy()
p=pd.read_csv(O/'predictions7.csv').query('year==2024')
rows=[];counts=[];rank=[];acc=[]
def calc(t,k):
 e=t[['AP','EOFAR']].sub(t.temp,axis=0)**2
 if k!='pair':e=e.groupby(t[k]).mean()
 a,b=np.sqrt(e.mean()).values
 return a,b,100*(1-b/a)
for source,z in shared.groupby('source'):
 for what,t in [('all',z),('15th',z[z.date.dt.day==15])]+[(f'month_{k}',v) for k,v in z.groupby('month')]+[(f'omit_{k}',z[z.month!=k]) for k in sorted(z.month.unique())]+[(names[k],v) for k,v in z.groupby('region')]:
  for wt in ['pair','date','cell']:
   rows.append([source,what,wt,len(t),t.date.nunique(),t.cell.nunique(),*calc(t,wt)])
 for dim in ['date','cell','month']:
  gains=[calc(z[z[dim]!=j],'pair')[2] for j in z[dim].unique()]
  counts.append([source,dim,len(gains),min(gains),max(gains)])
for source,v in obs.groupby('source'):
 for cell,t in v.groupby('cell'):
  if len(t)<3:continue
  acc.append([source,cell,g.region[cell],len(t),t.month.nunique(),t.origin.corr(t.temp-t.climate),t.origin.corr(t.grid-t.climate)])
ac=pd.DataFrame(acc,columns='source cell region dates months obs grid'.split())
ac.to_csv(O/'sampled_acc.csv',index=False)
for src,v in ac.groupby('source'):
 for cutoff in [20,30,45,60]:
  for k,name in enumerate(names):
   t=v[(v.dates>=cutoff)&(v.months>=3)&((v.region==k)|(k==3))]
   st=t.merge(p[p.region==name],left_on='cell',right_on='id',validate='one_to_one')
   assert len(st)==len(t)
   for ref in ['obs','grid','target']:
    corr=[spearmanr(st[ref],st[a]).statistic if len(st)>=10 else np.nan for a in ['H','HM','HL','HLM']]
    rank.append([src,cutoff,name,len(st),ref,*corr,corr[1]-corr[0],corr[3]-corr[2]])
def export(n,arr,cols):
 df=pd.DataFrame(arr,columns=cols.split());df.to_csv(O/(n+'.csv'),index=False);return df
err=export('matched_errors',rows,'source subset weight pairs dates cells AP EOFAR gain')
print(err.query("weight=='pair' or subset=='all'").round(4).to_string(index=False))
print(export('matched_omission',counts,'source omit n min max'))
z=export('sampled_rank',rank,'source cutoff region cells reference H HM HL HLM delta_H delta_HL')
print(z.query("cutoff==30 or (region=='Basin' and reference=='obs')").round(4).to_string(index=False))
w=pd.read_csv(O/'nearest_time.csv',parse_dates=['date']).merge(shared[shared.source=='AMSR2'][['cell','date','AP','EOFAR']],on=['date','cell'],validate='one_to_one')
assert len(w)==len(shared)//2
temporal=[]
for threshold in [1,3,6,24]:
 for src,k in [('AMSR2','temp_sat'),('iQuam','temp_ins')]:
  t=w[w.gap<=threshold].copy();t['temp']=t[k]
  temporal.append([threshold,src,len(t),t.date.nunique(),t.cell.nunique(),t.gap.median(),*calc(t,'pair')])
print(export('time_checks',temporal,'hours source pairs dates cells median_gap AP EOFAR gain').round(4))
limited=[]
for src,v in shared.groupby('source'):
 print(src,v.groupby('cell').size().to_dict())
 for limit in [1,2,5,10,20,30,60]:
  t=v[v.groupby('cell').date.transform('size')>=limit]
  for wt in ['cell','pair','date']:
   limited.append([src,limit,wt,len(t),t.cell.nunique(),*calc(t,wt)])
print(export('coverage_checks',limited,'source minimum weight pairs cells AP EOFAR gain').query("weight=='cell'").round(3))

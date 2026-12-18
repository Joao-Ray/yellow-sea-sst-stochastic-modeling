import numpy as np,pandas as pd,hashlib
from scipy.io import netcdf_file
from physical import excluded,F
from pathlib import Path
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
def panel(n,title,x,y):
 global fig,ax,num
 num=n
 fig,ax=plt.subplots(figsize=(6.6,3.4),layout='constrained')
 ax.set(title=title,xlabel=x,ylabel=y)
def save():
 if num==6:return
 for ext in ['pdf','png','svg','tiff']:
  fig.savefig(f'Fig{num}.'+ext,dpi=300,**({'pil_kwargs':{'compression':'tiff_lzw'}} if ext=='tiff' else {}))
 plt.close(fig)
d=pd.read_csv('argo_profile_audit.csv')
d=d[d.context_eligible & d.time_utc.str.startswith('2024')].copy()
d['doi']='10.17882/42182';d['original_download']='unknown';d['snapshot']='460236a';d['QC']='adjusted P T S flag 1'
d.to_csv('DATA_MANIFEST.csv',index=False)
profiles=[];levels=[]
for r in d.itertuples():
 f=Path('argo')/r.filename
 assert hashlib.sha256(f.read_bytes()).hexdigest()==r.sha256
 with netcdf_file(f,mmap=False) as ds:
  v=ds.variables
  keys=['PRES_ADJUSTED','TEMP_ADJUSTED','PSAL_ADJUSTED']
  ok=np.logical_and.reduce([v[k+'_QC'].data[0]==b'1' for k in keys])
  z,t,s=[v[k].data[0,ok].astype(float) for k in keys]
  assert len(z)==r.adjusted_qc1_levels
  if len(z)<2:continue
  assert np.all(np.diff(z)>0)
  levels.extend((r.filename,*a) for a in zip(z,t,s))
  profiles.append([r.filename,t[0]-t[-1],s[-1]-s[0],excluded(list(map(F,z-z[0])),list(map(F,t)),F(9,2))])
x=pd.DataFrame(profiles,columns=['file','dT','dS','excluded']);x.to_csv('profiles.csv',index=False)
print(len(x),x.dT.min(),x.excluded.sum())
assert len(x)==13 and x.excluded.sum()==5
l=pd.DataFrame(levels,columns=['file','p','T_C','SP']);l.to_csv('levels.csv',index=False)
u=np.linspace(0,1,501)
panel(1,'Two-layer observation operator | unforced model','Contrast retention','Response to unit initial surface anomaly')
for a in [.2,.5,.8]:
 ax.plot(u,a*(1-u),label=f'Deep, surface fraction {a}')
ax.plot(u,.5+.5*u,'k--',label='Surface, fraction 0.5');ax.legend();save()
panel(2,'KMA Argo 6990659 | 13 casts, 2024','Temperature (°C)','Pressure (dbar)')
b=ax.twiny();b.set_xlabel('Practical salinity',color='#b24c12')
for _,g in l.groupby('file'):
 ax.plot(g.T_C,g.p,color='#006899',alpha=.48);b.plot(g.SP,g.p,color='#b24c12',alpha=.48)
ax.invert_yaxis();save()
panel(3,'Gaussian information per unit price | second reading','Correlation','Shift in second coordinate')
r=np.linspace(-.9,.9,301);m=np.linspace(-1,1,301)
fig.colorbar(ax.pcolormesh(r,m,(m[:,None]-r)**2/(2*(1-r*r)),cmap='viridis'),label='Conditional KL (nats)')
ax.plot(r,r,'w--');save()
panel(4,'Prepaid designs | uniform residual, equal prices','Retention','Minimum expected cost')
a=pd.read_csv('transitions.csv');a=a[a.c==1]
for k in ['qE','qC','satE']:ax.plot(a.u,a[k],label={'qE':'Early, g=0.4','qC':'Calibration, g=0.4','satE':'Both, g=0.5'}[k])
ax.legend();save()
panel(5,'Repeated Gaussian experiment | certified intervals','Worst separated expected cost','')
for i,c in enumerate([30.34434518,29.6089066175]):
 ax.plot([23.7715,c],[i,i],'o-',lw=3);ax.text(c+.1,i,f'{c:.4f}',va='center')
ax.set(yticks=[0,1],yticklabels=['Phase 15','Phase 16'],ylim=(-.6,1.6),xlim=(23,32));ax.axvline(23.7715*1.15,ls=':',label='1.15 × lower bound');ax.legend();save()
panel(6,'Validation coverage | this analysis only','Eligibility stage','')
ax.set(xticks=[0,1,2],xticklabels=['Reprocessed casts','Platforms','Independent tests'],yticks=[0,1,2],yticklabels=['Yellow–Bohai','Kuroshio Extension','North Sea'],xlim=(-.5,2.5),ylim=(-.5,2.5))
for i,row in enumerate([[13,1,0],['NA','NA',0],['NA','NA',0]]):
 for j,val in enumerate(row):ax.text(j,i,str(val),ha='center',va='center',fontsize=15)
save()
panel(7,'Finite binary panel | error ≤ 0.05, cap 4','Required power','Mean cost (uniform prior)')
d=pd.read_csv('frontier.csv')
for k,g in d[(d.cap==4)&d.feasible].groupby('rule'):ax.plot(g.goal,g.cost,'.-',label=k)
ax.legend(ncol=2);save()
out=[]
for j,name in enumerate(['baseline','t3','uniform','drift','spatial','noisy pilot','missing','exchange','MLD','price','extreme','shift']):
 for th,bias in [(.1,.2),(1.1,0)]:
  rng=np.random.default_rng(1616);n=50000;N=lambda:rng.normal(size=n)
  U=.5*N()
  if j==1:U=rng.standard_t(3,n)/np.sqrt(12)
  if j==2:U=rng.uniform(-np.sqrt(.75),np.sqrt(.75),n)
  if j==10:U+=3*(rng.random(n)<.08)
  y=th+bias+U+N()/np.sqrt(3)+(j==5)*N()
  p=(y-.7)*48/35;q=(-y-.5)*48/35
  ans=np.zeros(n);cost=np.full(n,3.);z=N()
  for i in range(33):
   ans[(ans==0)&(p>=2.82)]=1;ans[(ans==0)&(q>=2.82)]=-1
   if i==32:break
   cost+=(ans==0)*(4 if j==9 else 2.5)
   a=th+np.sqrt(2)*N()
   if j==3:a+=.02*i
   if j==4:a=th+N()+z
   if j==7:a-=.2*th
   if j==8:a*=1+.4*np.sin(i/4)
   if j==11:a+=.25
   ok=rng.random(n)>.3 if j==6 else 1
   p+=ok*(a-.6)/2;q+=ok*(-a-.6)/2
  out.append([name,th,np.mean(ans!=0) if th==.1 else np.mean(ans<0),np.mean(ans==1) if th>1 else np.nan,np.mean(ans==0),cost.mean(),cost.max()])
d=pd.DataFrame(out,columns=['scenario','theta','risk','power','reject','mean','sample_max']);d.to_csv('stress.csv',index=False)
panel(8,'Gaussian policy under misspecification | 50,000 paths per point','Probability','')
a=d[d.theta==.1];ax.scatter(a.risk,a.scenario,label='Tie error');ax.scatter(1-d[d.theta>1].power,a.scenario,label='Separated failure',marker='x');ax.axvline(.05,ls=':',color='k');ax.legend();save()

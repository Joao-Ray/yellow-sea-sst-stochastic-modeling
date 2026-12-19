"""Phase 26 | data figures for JOUC."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Rectangle
from matplotlib.ticker import MultipleLocator
from matplotlib.lines import Line2D
from audit_panel_alignment import require_matplotlib_panel_alignment
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'figures'
OUT.mkdir(exist_ok=True)
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Liberation Sans','DejaVu Sans'],
    'font.size':8.5,'axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,
    'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'xtick.major.width':.65,
    'ytick.major.width':.65,'xtick.major.size':3,'ytick.major.size':3,'pdf.fonttype':42,
    'svg.fonttype':'none','legend.frameon':False,'savefig.facecolor':'white','axes.labelcolor':'#152936',
    'text.color':'#152936','xtick.color':'#263e4b','ytick.color':'#263e4b'})
SEASONS=['DJF','MAM','JJA','SON']
SC=dict(zip(SEASONS,['#195689','#148780','#c55326','#70568e']))
SN=dict(zip(SEASONS,['Winter (DJF)','Spring (MAM)','Summer (JJA)','Autumn (SON)']))
MODELS={'AP':'#505960','AR7':'#225B93','ridge':'#008579','tree':'#c55326','EOFAR':'#755294','OU':'#468fb1'}
ML={'AP':'AP','AR7':'AR7','ridge':'Ridge','tree':'Trees','EOFAR':'EOF–AR','OU':'OU'}
MARK={'AP':'o','AR7':'s','ridge':'^','tree':'D','EOFAR':'^','OU':'s'}
REG=['Bohai','North','South','Basin']
RL=['Bohai','Northern Yellow','Southern Yellow','Entire basin']
read=lambda n:pd.read_csv(ROOT/'results'/f'{n}.csv')

def start(left=.14,right=.97,bottom=.20,top=.84):
    f,a=plt.subplots(figsize=(158/25.4,81.157/25.4))
    f.subplots_adjust(left=left,right=right,bottom=bottom,top=top)
    return f,a
def grid(a,axis='y'):
    a.set_axisbelow(True);a.tick_params(direction='out');a.grid(axis=axis,color='#d4dee4',lw=.5)
def legend(a,ncol=4):
    a.legend(loc='lower left',bbox_to_anchor=(0,1.025),borderaxespad=0,ncol=ncol,
             columnspacing=1.35,handlelength=1.6,handletextpad=.45)
def save(f,n,exclude=()):
    name=OUT/f'Fig{n}'
    import os
    if str(n) not in os.getenv("PLOTS","1 2 3 4 5 6 7 8 9 10 11 12").split():plt.close(f);return
    f.canvas.draw()
    require_matplotlib_panel_alignment(f,json_out=str(ROOT.parent/'QA'/f'Fig{n}.alignment.json'),exclude_axes=list(exclude),strict=True)
    f.savefig(str(name)+'.pdf',dpi=1000)
    f.savefig(str(name)+'.svg',dpi=1000)
    f.savefig(str(name)+'.png',dpi=1000)
    f.savefig(str(name)+'.tif',dpi=1000,pil_kwargs={'compression':'tiff_lzw'})
    plt.close(f)

from matplotlib.colors import Normalize,TwoSlopeNorm,ListedColormap
from matplotlib.ticker import FuncFormatter
import os
mpl.rcParams.update({'axes.titlesize':8.5,'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlepad':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7})
def fig(h):return plt.figure(figsize=(158/25.4,h/25.4))
def label(a,k,t):a.set_title(k+'    '+t)
def panels(h,nr=2,nc=2,**opts):
 f=fig(h);kw=dict(left=.104,right=.97,bottom=.11,top=.923,hspace=.61,wspace=.36);kw.update(opts)
 gs=f.add_gridspec(nr,nc,**kw);return f,[f.add_subplot(i) for i in gs]
def zero(a):a.axhline(0,ls='--',lw=.7,c='#6a7782');grid(a)
def drawkey(a,loc='best',n=2):a.legend(loc=loc,ncol=n,columnspacing=.85,handlelength=1.3,handletextpad=.35)
def data(n):return pd.read_csv(ROOT.parent/'analysis'/f'{n}.csv')
C=['#13679c','#008476','#c35223','#604184'];N=['Bohai','North','South','Basin'];se=SEASONS
e=np.load(ROOT/'etopo_shelf.npz')
q=data('geography');f0=np.load(ROOT.parent/'analysis/fields.npz')
m,a=f0['memory'][20:],f0['skill'][20:,2]
from scipy.stats import rankdata
from matplotlib.colors import BoundaryNorm
from scipy.ndimage import gaussian_filter
inc=data('increment');s=inc.query("base=='H' and lead==7").set_index('region').loc[N]
u=data('uncertainty').query("scheme=='joint'");years=np.arange(2016,2026)
def mapplot(ax,value,cmap,norm):
 ax.set_facecolor('#eef5fa')
 pc=PatchCollection([Rectangle((x-.125,y-.125),.25,.25) for x,y in zip(q.lon,q.lat)],cmap=cmap,norm=norm,edgecolor='none',zorder=2)
 pc.set_array(np.array(value,dtype=float));ax.add_collection(pc)
 ax.set_rasterization_zorder(3.5)
 ax.contourf(e['x'],e['y'],e['z'],[0,5000],colors=['#e7e5de'],zorder=3)
 ax.contour(e['x'],e['y'],e['z'],[0],colors=['#797b77'],linewidths=.28,zorder=3.1)
 ax.set(xlim=(117,128),ylim=(32.85,41.45),xticks=[118,120,122,124,126],yticks=[34,36,38,40],xlabel='Longitude (°E)')
 return pc
def color(f,ax,im,nm):
 p=ax.get_position();ca=f.add_axes([p.x0,p.y0-.148,p.width,.023]);f.colorbar(im,cax=ca,orientation='horizontal',label=nm);return ca
f,(b,h)=panels(103,1,2,wspace=.2,bottom=.315,top=.90);b.set_ylabel('Latitude (°N)')
im=mapplot(b,q.depth.where(q.depth>0),'Blues',Normalize(0,100))
b.contour(e['x'],e['y'],gaussian_filter(e['z'],2),[-20],colors=['#8c5622'],linewidths=.45,zorder=3.3)
ca=color(f,b,im,'Depth (m)')
mapplot(h,q.region,ListedColormap(C[:3]),Normalize(0,2))
for x,y,nm in [(119.65,38.8,'Bohai'),(123.2,38.7,'North'),(123.5,35.3,'South')]:h.text(x,y,nm,c='white',ha='center',weight='bold',zorder=5)
h.scatter([124.7381],[37.4231],s=71,marker='*',color='#fff295',edgecolor='#232723',lw=.5,zorder=5)
h.text(.5,-.30,'Star   S-ORS mooring',ha='center',transform=h.transAxes)
label(b,'a','Shelf bathymetry');label(h,'b','Analysis regions');save(f,1,[ca])
f,(b,h)=panels(105,1,2,wspace=.21,bottom=.31,top=.91);b.set_ylabel('Latitude (°N)')
cb=[]
for ax,k,v,tit,cmap,nm in [(b,'a',np.median(m,axis=0),'Historical memory','viridis','Days'),(h,'b',np.median(a,axis=0),'Seven-day persistence','Blues','Anomaly correlation')]:
 im=mapplot(ax,v,cmap,Normalize(v.min(),v.max()));cb.append(color(f,ax,im,nm));label(ax,k,tit)
save(f,2,cb)
dc=data('decomposition')
f=fig(141)
gs=f.add_gridspec(2,1,left=.113,right=.967,bottom=.098,top=.925,hspace=.52,height_ratios=[1,1.15])
b,h=[f.add_subplot(g) for g in gs]
for i,nm in enumerate(N):
 ids=(q.region==i).values if i<3 else np.ones(len(q),bool)
 v=np.array([np.corrcoef(rankdata(x[ids]),rankdata(y[ids]))[0,1] for x,y in zip(m,a)])
 if i==3:assert np.allclose(dc.total,v)
 b.plot(years,v,marker='os^D'[i],color=C[i],ms=4,lw=1.2,label=f'{nm} ({sum(v>0)}/10)')
b.set(ylabel='Spatial ρ',ylim=(-.69,1.34),yticks=[-.5,0,.5,1])
drawkey(b,'upper center',4)
label(b,'a','Annual memory–skill association')
neg=np.zeros(10);pos=neg.copy()
for i,nm in enumerate(['Bohai','North','South','between']):
 v=dc[nm].values
 h.bar(years,v,bottom=np.where(v>0,pos,neg),width=.62,facecolor=C[i] if i<3 else '#b6a6d4',edgecolor='white' if i<3 else '#604184',lw=.5,label=nm.capitalize())
 pos+=np.maximum(v,0);neg+=np.minimum(v,0)
h.plot(years,dc.total,'ko',ms=4,mec='white',mew=.45,label='Total')
h.set(ylabel='Contribution to basin ρ',ylim=(-.41,.81),yticks=[-.4,-.2,0,.2,.4,.6],xlabel='Verification year')
drawkey(h,'upper center',5)
label(h,'b','Contributions calculated with basin ranks')
for ax in [b,h]:
 ax.set(xticks=years,xlim=(2015.45,2025.55));zero(ax)
save(f,3)
def forest(ax,k):
 tt=u[u.base==k].set_index('region').loc[N];z=inc[(inc.base==k)&(inc.lead==7)].set_index('region').loc[N]
 ax.axvline(0,lw=.75,c='#647886',ls='--')
 for i,row in enumerate(tt.itertuples()):
  ax.hlines(i,row.lo,row.hi,color=C[i],lw=1.4);ax.scatter(z.gain.iloc[i],i,c=C[i],marker='os^D'[i],s=23,zorder=4)
 ax.set(yticks=range(4),yticklabels=N,ylim=(3.5,-.5),xlabel='Rank RMSE reduction (%)')
f,(b,h)=panels(84,1,2,left=.12,bottom=.20,top=.87,wspace=.37)
forest(b,'H');label(b,'a','Adding memory to history')
score=data('annual_scores').query('lead==7').pivot(index=['year','region'],columns='model',values='rmse')
yr=(100*(1-score.HM/score.H)).unstack()[N]
for i,n in enumerate(N):h.scatter(np.arange(10)+(i-1.5)*.18,yr[n],color=C[i],marker='os^D'[i],s=13)
zero(h);h.set(xticks=[0,3,6,9],xticklabels=[2016,2019,2022,2025],xlabel='Verification year',ylabel='Reduction (%)')
label(h,'b','Annual changes');save(f,4)
f,axs=panels(91,1,2,left=.124,wspace=.33,bottom=.22,top=.88)
for ax,col,k,nm in zip(axs,['memory_rho','gain'],'ab',['Memory–skill association','Increment over history']):
 v=inc.query('base=="H"').pivot(index='region',columns='lead',values=col).loc[N].values
 lim=.55 if k=='a' else 7
 ax.imshow(v,aspect='auto',interpolation='nearest',cmap='RdBu',vmin=-lim,vmax=lim)
 for i in range(4):
  for j in range(5):
   val=v[i,j];ax.text(j,i,f'{val:.2f}' if abs(val)>.005 else '≈0',ha='center',va='center',fontsize=7.2,c='white' if abs(val)>.61*lim else '#193441')
 ax.set(xticks=range(5),xticklabels=[1,3,7,15,30],yticks=range(4),yticklabels=N,xlabel='Forecast lead (days)');label(ax,k,nm)
save(f,5)
cf=data('confounding')
f,(b,h,j,l)=panels(135,wspace=.42,hspace=.62,left=.12)
for i,n in enumerate(N[:3]):
 z=cf[cf.region==n].set_index('test');p=q[(q.region==i)&(q.depth>0)]
 b.scatter(p.km,p.depth,alpha=.55,s=6,color=C[i],label=n,edgecolors='none')
 for ax,test,unit in [(h,'depth','Depth cutoff (m)'),(j,'shore','Distance cutoff (km)')]:
  v=z.loc[['positive']+[test+str(r) for r in range(5,31,5)]]
  ax.plot(range(0,31,5),v['median'],c=C[i],lw=1.3,marker='os^'[i],ms=3.7);ax.set(xlabel=unit,ylabel='Median ρ',ylim=(-.44,.4))
 v=z.loc[['shallow_match5','deep_match5']]
 l.plot([0,1],v['median'],color=C[i],marker='os^'[i],ms=4.5,lw=1.3)
b.set(xlabel='Distance to land (km)',ylabel='Depth (m)',ylim=(0,125));drawkey(b,'upper center',3)
l.set(xticks=[0,1],xticklabels=['≤20 m','>20 m'],ylabel='Median ρ',xlim=(-.3,1.3),ylim=(-.6,.73),xlabel='Matched depth group')
for ax in [h,j,l]:zero(ax)
for ax,k,tit in zip([b,h,j,l],'abcd',['Depth and distance','Exclude shallow cells','Exclude coastal cells','Match distance within 5 km']):label(ax,k,tit)
save(f,6)
f=fig(133)
gs=f.add_gridspec(2,2,left=.133,right=.972,bottom=.112,top=.925,hspace=.68,wspace=.46,height_ratios=[1,1.17])
b,h=[f.add_subplot(gs[0,i]) for i in range(2)];j=f.add_subplot(gs[1,:])
forest(b,'L');forest(h,'HL');label(b,'a','Same-lag correlation');label(h,'b','History and correlation')
for ax in (b,h):ax.set_xlim(-6.2,4.8)
rr=data('robustness')
v=rr.query("baseline=='H'").pivot(index='region',columns='training',values='gain').loc[N,['frozen','fixed2006','fixed2010','expanding','last10','last5']].values
j.imshow(v,aspect='auto',cmap='RdBu',vmin=-6,vmax=6,interpolation='none')
for row,col in np.ndindex(v.shape):
 val=v[row,col];j.text(col,row,f'{val:.2f}' if abs(val)>=.005 else '≈0',ha='center',va='center',fontsize=8,c='white' if abs(val)>3.4 else '#193441')
j.set(xticks=range(6),xticklabels=['2001–14','2006–14','2010–14','Expanding','Rolling 10 yr','Rolling 5 yr'],yticks=range(4),yticklabels=N)
label(j,'c','Rank RMSE reduction (%) over history by coefficient fitting period')
save(f,7)
f,(b,h,j,l)=panels(148,wspace=.44,left=.127,hspace=.58,bottom=.107,top=.924)
obs=data('sampled_acc').query("source=='AMSR2' and dates>=30 and months>=3")
common=data('shared').query("source=='AMSR2'")
b.set_facecolor('#eef5fa');b.set_rasterization_zorder(3.5)
b.contourf(e['x'],e['y'],e['z'],[0,5000],colors=['#e7e5de'],zorder=1)
b.contour(e['x'],e['y'],e['z'],[0],colors=['#797b77'],linewidths=.28,zorder=2)
for cells,cl,mark,sz,tag in [(obs.cell.to_numpy(),C[0],'s',5,'Satellite'),(common.cell.unique(),C[2],'o',18,'Shared')]:
 b.scatter(q.lon[cells],q.lat[cells],s=sz,c=cl,marker=mark,lw=.35,edgecolor='white' if mark=='o' else 'none',zorder=4 if mark=='o' else 3,label=tag)
b.set(xlim=(117,128),ylim=(32.85,41.45),xticks=[118,120,122,124,126],yticks=[34,36,38,40],xlabel='Longitude (°E)',ylabel='Latitude (°N)')
b.legend(loc='lower left',fontsize=6.6,handletextpad=.2,frameon=True,facecolor='white',framealpha=.94,borderpad=.25)
err=data('matched_errors').query("weight=='pair' and subset=='all'").set_index('source')
tm=data('time_checks').query('hours==1').set_index('source')
dates=pd.to_datetime(common.date);months=[1,4,7,10]
for k,nm in enumerate(['North','South','Bohai']):
 ids=(q.region.values[common.cell]==N.index(nm))
 vals=[sum((dates.dt.month==mo)&ids) for mo in months]
 if not sum(vals):continue
 h.bar(np.arange(4)+(.32*k-.16),vals,width=.31,color=C[N.index(nm)],label=nm)
h.set(xticks=range(4),xticklabels=['Jan','Apr','Jul','Oct'],ylabel='Shared cell–dates',ylim=(0,max(common.groupby(dates.dt.month).size())*1.03))
drawkey(h,'upper center',3)
weights=data('coverage_checks')
for i,src in enumerate(['AMSR2','iQuam']):
 mat=weights[weights.source==src].set_index(['minimum','weight'])
 v=[mat.loc[(1,'pair'),'gain'],tm.loc[src,'gain'],mat.loc[(1,'date'),'gain'],mat.loc[(1,'cell'),'gain'],mat.loc[(5,'cell'),'gain']]
 j.bar(np.arange(5)+(.32*i-.16),v,width=.31,color=C[i*2],label=src)
j.set(xticks=range(5),xticklabels=['Pair','1 h','Date','Cell','Cell*'],ylim=(-13,36),ylabel='EOF–AR gain (%)',xlabel='Weighting or time restriction')
zero(j);drawkey(j,'upper center')
ranks=data('sampled_rank').query("source=='AMSR2' and cutoff==30 and reference=='obs'").set_index('region').loc[N]
for i,met in enumerate(['H','HM','HL','HLM']):
 l.scatter(np.arange(4)+(i-1.5)*.18,ranks[met],c=C[i],s=19,marker='os^D'[i],label=met,zorder=4)
l.set(xticks=range(4),xticklabels=[f'{nm}\n({n})' for nm,n in zip(N,ranks.cells)],ylabel='Spatial ρ',xlim=(-.56,3.56),ylim=(-1,1.34),yticks=[-1,-.5,0,.5,1])
zero(l);drawkey(l,'upper center',4)
for ax,k,tit in zip([b,h,j,l],'abcd',['Observation coverage','Shared samples in 2024','Sensitivity to sampling','Satellite skill ranks']):label(ax,k,tit)
save(f,8)

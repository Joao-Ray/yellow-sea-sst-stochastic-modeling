from pathlib import Path
import numpy as np, matplotlib.pyplot as plt,sys
from matplotlib.colors import ListedColormap
from matplotlib import rcParams
rcParams.update({'font.size':8,'axes.titlesize':9,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','axes.labelcolor':'#183449','text.color':'#183449','axes.titlelocation':'left','axes.titlepad':9})
blue,orange,teal,grey='#225D91','#B54716','#007D70','#708597'
def layout(titles):
    n=len(titles)
    f,a=plt.subplots(n//2,2,figsize=(7.1,2.72*n/2),layout='constrained')
    for i,(ax,title) in enumerate(zip(a.flat,titles)):
        ax.set_title('abcdef'[i]+'   '+title,loc='left')
        ax.tick_params(length=3)
    return a.flat
def save(n):
    f=plt.gcf()
    f.canvas.draw()
    code=Path('../../.agents/skills/nature-figure/scripts')
    if code.exists():
        sys.path.insert(0,str(code))
        from audit_panel_alignment import require_matplotlib_panel_alignment
        require_matplotlib_panel_alignment(f)
    for ext in ['pdf','svg','png','tiff']:
        f.savefig(f'figures/F{n}.{ext}',dpi=300,**({'pil_kwargs':{'compression':'tiff_lzw'}} if ext=='tiff' else {}))
    plt.close()
def load(p):
    return np.genfromtxt(p,delimiter=',',names=True,dtype=None,encoding='utf8')
x,y=layout(['Seasonal column  /  schematic','Measurements and decision'])
for ax in (x,y):
    ax.set(xlim=(0,1),ylim=(0,1))
    ax.axis('off')
for lo,hi,col,label in [(.59,.86,'#FCE1C8','Mixed layer    S'),(.46,.59,'#DFECE8','Seasonal thermocline'),(.06,.46,'#C3DDED','Cold bottom water    D')]:
    x.axhspan(lo,hi,xmax=.79,facecolor=col,edgecolor='none')
    x.text(.05,(lo+hi)/2,label,va='center')
x.text(.04,.92,'Surface heat flux ↓')
x.annotate('',(.83,.73),(.83,.27),arrowprops={'arrowstyle':'<->','color':blue})
x.text(.87,.50,'Exchange',rotation=90,va='center')
for i,t in enumerate(['Deploy early deep sensor E at time 0','Read late deep D or surface O at T','Shared offset affects the two depths','Reference C or synchronous pair J','Estimate surface loss difference','Call F, call A or abstain']):
    y.text(.04,.92-i*.166,t,va='center',color=[blue,blue,orange,teal,grey,blue][i])
    if i<5:y.axhline(.84-i*.166,color='#D4DFE3',lw=.8)
save(1)
x,y=layout(['Single package  /  risk regions','Which package suffices?'])
R=np.linspace(0,.05,301)
x.fill_between(R,0,2*R,facecolor='#CCD1D6',edgecolor='none')
x.fill_between(R,2*R,.30+2*R,facecolor='#FAD8BA',edgecolor='none')
x.fill_between(R,.30+2*R,.5,facecolor='#B6DEDA',edgecolor='none')
for z,t in [(.43,'Feasible'),(.19,'Power below 0.80'),(.026,'Overlap')]:x.text(.038 if z<.03 else .025,.035 if z<.03 else z,t,ha='center')
x.set(xlabel='Fibre radius (°C)',ylabel='Winner gap (°C²)',xlim=(0,.05),ylim=(0,.5))
t=load('transitions.csv')
s=t[t['c']==1];u=s['u']
g=np.linspace(.29,.41,301)[:,None]
d=(g>=.30+2*s['RE']).astype(int)+2*(g>=.30+2*s['RC'])
np.savez_compressed('regions.npz',u=u,g=g,code=d)
y.pcolormesh(u,g.ravel(),d,cmap=ListedColormap(['#CCD1D6','#B6DEDA','#FAD8BA','#C5D9F0']),shading='nearest',rasterized=True)
for xx,yy,lab in [(.45,.395,'Either'),(.50,.307,'Neither'),(.69,.341,'Early only'),(.035,.310,'C')]:y.text(xx,yy,lab,ha='center')
y.set(xlabel='Known retention',ylabel='Winner gap (°C²)')
save(2)
x,y=layout(['Gaussian benchmark  /  95% power','One purchase  /  80% power'])
for i,v in enumerate([71.6472,43.5414,30.34434518]):
    x.plot([23.7715,v],[i,i],color=[grey,blue,teal][i],lw=4,marker='|')
    x.text(v+1,i,f'{v:.2f}',va='center')
x.set(yticks=[0,1,2],yticklabels=['P11','P14','P15'],xlabel='Worst separated expected cost',xlim=(18,87),ylim=(2.6,-.6))
x.axvline(23.7715,color=grey,ls=':')
for key,label,col in [('qE','Early',blue),('qC','Calibration',orange)]:y.plot(u,s[key],color=col,label=label)
y.set(xlabel='Known retention',ylabel='Minimum expected cost')
y.legend(frameon=False)
save(3)
a,b,c,d=layout(['Worst-case recovery','Hard-cap power at unit price','Minimum expected cost','Saturation removes both reversals'])
for ax,key,yl in zip([a,b,c,d],['R','power','q','sat'],['Radius difference (°C)','Power difference','Cost difference','Cost difference']):
    for j,col,ls in [(1,blue,'-'),(.8,orange,'--'),(.4,teal,':')]:
        w=t[t['c']==j]
        ax.plot(u,w[key+'E']-w[key+'C'],ls,color=col,label=f'c = {j}')
    ax.axhline(0,lw=.6,color=grey,zorder=0)
    ax.set(xlabel='Retention upper bound u',ylabel=yl)
a.legend(frameon=False,fontsize=7)
d.text(.5,.025,'Gap 0.50  /  both cost 0.775',ha='center')
save(4)
x,y=layout(['A paid pilot selects the depth','Worst separated cost'])
x.axis('off')
for xx,yy,lab in [(.5,.9,'Buy pilot  /  0.20'),(.24,.56,'Retention 0.96'),(.76,.56,'Retention 0.02'),(.24,.22,'Read surface'),(.76,.22,'Read bottom')]:
    x.text(xx,yy,lab,ha='center',va='center',transform=x.transAxes)
    if yy<.9:x.annotate('',(xx,yy+.06),(.5 if yy>.5 else xx,yy+.28),xycoords='axes fraction',arrowprops={'arrowstyle':'->','color':teal})
r=load('routing.csv')
for i,lab in enumerate(['80%','95%']):y.barh(np.arange(6)+i*.35,r['cost'][i*6:i*6+6],.32,color=[blue,orange][i],label=lab)
y.set(yticks=np.arange(6)+.175,yticklabels=['Full','One order','Random set','Random stop','Adaptive','Oracle'],xlabel='Design price',xlim=(0,2.55))
y.legend(frameon=False,fontsize=7,loc='upper right')
save(5)
a,b,c,d,screen,k=layout(['Shelf profiles  /  two floats','KMA 6990659  /  cycle 033','August section  /  35° N','Sampled endpoints  /  35.5° N','Interface screen  /  35.5° N','Shelf Argo  /  17 records'])
r=load('rawargo.csv')
for j,col,m in zip(['6990597','6990659'],[blue,orange],['o','^']):
    z=r[[j in k and str(ctx)=='True' for k,ctx in zip(r[r.dtype.names[0]],r['context'])]]
    a.scatter(z['lon'],z['lat'],s=14,label=j,color=col,marker=m)
a.plot([120,125.5],[35.5]*2,color=grey,label='Section')
a.set(xlabel='Longitude (°E)',ylabel='Latitude (°N)')
a.legend(frameon=False,fontsize=7)
r=load(next(Path('..').glob('phase_14*/observed.csv')))
b.plot(r['TEMP'],r['PRES'],color=blue);b.invert_yaxis()
b.set(xlabel='Temperature (°C)',ylabel='Pressure (dbar)')
e=b.twiny();e.spines['top'].set_visible(True);e.plot(r['PSAL'],r['PRES'],color=orange,ls='--');e.set_xlabel('Practical salinity',color=orange)
r=load(next(Path('..').glob('phase_13*/section.csv')))
r=r[r['lat']==35]
for key,col,label in [('aug',orange,'Surface (°C)'),('deep',blue,'40 m (°C)'),('mld',teal,'MLD (m)')]:c.plot(r['lon'],r[key],color=col,label=label)
c.set(xlabel='Longitude (°E)',ylabel='GLORYS value',xticks=[122,122.5,123,123.5,124])
c.legend(frameon=False,fontsize=7)
r=load('physical.csv')
for date,col in [('2024-02',blue),('2024-08',orange)]:
    z=r[r['date']==date];d.scatter(z['lon'],z['top_minus_last_C'],c=col,s=9,label=date,marker='o' if date.endswith('02') else '^')
d.set(xlabel='Longitude (°E)',ylabel='Top minus last (°C)')
d.legend(frameon=False,fontsize=7)
for i,date in enumerate(['2024-02','2024-08']):
    z=r[r['date']==date]
    for v,col,m in [(0,grey,'o'),(1,orange,'x')]:
        zz=z[z['exclude_Z45']==v]
        screen.scatter(zz['lon'],np.full(len(zz),i),s=14,color=col,marker=m,label=['Open','Excluded'][v] if i else None)
screen.set(yticks=[0,1],yticklabels=['Feb','Aug'],ylim=(-.6,1.5),xlabel='Longitude (°E)')
screen.legend(frameon=False,loc='center',ncol=2)
r=load('rawargo.csv')
z=r[r['context']==True]
assert len(z)==17
n=[sum(z['n']==0),sum(z['exclude_Z45']==0),sum(z['exclude_Z45']==1)]
assert n==[3,9,5],n
k.barh(['No QC levels','Open','Excluded'],n,color=[grey,blue,orange])
k.set(xlabel='Number of profiles')
save(6)

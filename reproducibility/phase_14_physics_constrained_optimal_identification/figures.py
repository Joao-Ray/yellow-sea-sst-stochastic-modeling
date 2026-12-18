"""Phase 14. Layout adapted from Phase 13. Python Nature Skills required."""
import numpy as np,pandas as pd,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
try: from audit_panel_alignment import require_matplotlib_panel_alignment
except ImportError: raise
Path('fig').mkdir(exist_ok=True)
mpl.rcParams.update({'font.family':'Liberation Sans','svg.hashsalt':'p14','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.55,'pdf.fonttype':42,'svg.fonttype':'none','lines.linewidth':1.5,'axes.labelcolor':'#17344a','xtick.major.size':2,'ytick.major.size':2})
blue,red,green,grey='#215786','#c44e27','#007d70','#647783'
def start(t,u):
    global f,a,b
    f,(a,b)=plt.subplots(1,2,figsize=(7.05,2.66))
    f.subplots_adjust(left=.104,right=.97,bottom=.21,top=.83,wspace=.51)
    for k,ax,title in zip('ab',[a,b],[t,u]):
        ax.set_title(title,loc='left',fontsize=9,pad=10)
        ax.text(-.22,1.08,k,weight='bold',fontsize=11,transform=ax.transAxes)
def finish(n):
    f.canvas.draw()
    if require_matplotlib_panel_alignment:require_matplotlib_panel_alignment(f)
    f.savefig(f'fig/F{n}.pdf',metadata={'CreationDate':None})
    f.savefig(f'fig/F{n}.svg',metadata={'Date':None})
    f.savefig(f'fig/F{n}.png',dpi=600)
    f.savefig(f'fig/F{n}.tiff',dpi=600,pil_kwargs={'compression':'tiff_lzw'})
    plt.close(f)
from scipy.stats import norm
x=np.linspace(0,1,201)
def labels(ax,y,xlabel='Retention, r'):
    ax.set(xlabel=xlabel,ylabel=y)
    ax.legend(frameon=False,fontsize=7)
start('Heat exchange in a closed column','Shared offset and the loss contrast')
a.plot(x,.5+.5*x,color=red,label='Surface')
a.plot(x,.5-.5*x,color=blue,label='Deep')
labels(a,'Temperature anomaly (°C)')
b.axhspan(-.1,.1,color='#e7edf2')
b.plot(x,.5+.5*x,color=red,label='True score')
b.plot(x,.5-.5*x+.3,'--',color=blue,label='Deep + offset as proxy')
b.plot(x,.5-.5*x,':',color=green,label='Calibrated deep proxy')
labels(b,'Implied score (°C²)')
finish(1)
start('Endpoint identifiability','One persistent residual per deployment')
a.plot(x,x/2,color=blue)
a.fill_between(x,x/2,.55,color='#fae4da')
a.fill_between(x,0,x/2,color='#d6e9ed')
a.text(.12,.41,'Indistinguishable',color='#92371a')
a.text(.52,.10,'Separated means',color='#184d61')
a.set(xlabel='Physical loading',ylabel='Residual bound (°C²)',ylim=(0,.55))
for n,c in [(4,grey),(20,blue),(200,green)]:
    b.plot(x,norm.cdf(1/np.sqrt(x*x+1/n)-norm.isf(.05)),label=f'{n} reads',color=c)
b.axhline(.8,color=red,ls=':')
labels(b,'One-sided power ceiling','Persistent standard deviation')
finish(2)
p=pd.read_csv('price.csv')
start('Expected expenditure at 80% power','Information allocation')
a.plot(x,p.upper,color=red,label='Sequential upper')
a.plot(x,p.lower,color=blue,label='All-policy lower')
labels(a,'Price units')
b.plot(x,np.maximum(0,p.k-.1)**2/2,color=green,label='Early + late deep')
b.axhline(.128,color=blue,ls='--',label='Surface + reference')
labels(b,'Information per price (nats)')
finish(3)
s=pd.read_csv('switch.csv')
start('Uncertainty changes the early gain','Preference with a persistent residual')
for ax,names in [(a,['thickness','exchange','pulse']),(b,['response','residual','failure'])]:
    ax.axhline(0,color=grey,lw=.7)
    for name,c,style in zip(names,[blue,red,green],['-','--',':']):
        v=s[s.step==name]
        ax.plot(v.U,v.advantage,color=c,ls=style,label=name.capitalize())
    labels(ax,'Early advantage (°C)','Upper retention, u')
finish(4)
start('Which late reading separates scores?','Cost certificates at 80% power')
for y,c,t in [([1/3,0],blue,'Regime A'),([0,1],red,'Regime B')]:
    a.bar(np.arange(2)+(-.17 if c==blue else .17),y,width=.34,color=c,label=t)
a.set_xticks([0,1],['Deep','Calibration'])
a.set_ylabel('Absolute slope against score')
a.legend(frameon=False)
b.bar([0,1],[.93,1.05],color=[green,grey],width=.56)
b.set_xticks([0,1],['Adaptive upper','Fixed lower'])
b.set(ylabel='Expected price',ylim=(0,1.3))
for i,z in enumerate([.93,1.05]):b.text(i,z+.03,f'{z:.2f}',ha='center')
finish(5)
start('GLORYS12 at 35.5° N, 123.5° E','Argo 6990659 outside the study box')
m=pd.read_csv('model.csv')
for month,c in [('2024-02',blue),('2024-08',red)]:
    w=m[(m.month==month)&(m.lon==123.5)]
    a.plot(w.practical_salinity,w.potential_temp_deg_c,'.-',label=month,color=c)
labels(a,'Potential temperature (°C)','Practical salinity')
o=pd.read_csv('observed.csv')
b.plot(o.PSAL,o.TEMP,'.-',color=green,label='29 Aug 2024')
labels(b,'Adjusted temperature (°C)','Adjusted practical salinity')
finish(6)

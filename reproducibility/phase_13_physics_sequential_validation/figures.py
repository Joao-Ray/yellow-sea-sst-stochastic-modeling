"""Run in release directory. Optional audit module from pinned Nature Skills."""
import numpy as np,pandas as pd,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
try: from audit_panel_alignment import require_matplotlib_panel_alignment
except ImportError: require_matplotlib_panel_alignment=None
Path('fig').mkdir(exist_ok=True)
mpl.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.55,'pdf.fonttype':42,'svg.fonttype':'none','lines.linewidth':1.5,'axes.labelcolor':'#17344a','xtick.major.size':2,'ytick.major.size':2})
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
    for ext in ['pdf','svg','png']:f.savefig('fig/F%d.%s'%(n,ext),dpi=360)
    plt.close(f)
s=pd.read_csv('section.csv')
x=pd.read_csv('exchange.csv')
v=pd.read_csv('frontier.csv')
start('August vertical contrast','Historical platform support')
z=s.aug-s.deep
im=a.scatter(s.lon,s.lat,c=z,cmap='viridis',s=12,marker='s',lw=0)
a.set(xlabel='Longitude (°E)',ylabel='Latitude (°N)',xlim=(121.9,124.1),ylim=(34.9,37.1))
cb=f.colorbar(im,cax=a.inset_axes([1.04,.09,.035,.82]))
cb.ax.set_title('°C',fontsize=7)
p=pd.read_csv('platform_support.csv').query("partition=='held'")
b.bar(p.platform,p.candidates,color=blue,width=.65)
b.set(ylabel='Matched platform-days',xlabel='Previously examined platforms',ylim=(0,185))
for i,j in enumerate(p.candidates): b.text(i,j+4,str(j),ha='center')
finish(1)
start('Two purchases','Value of a second reading')
r=np.linspace(0,1,101)
for (i,j),d in x.groupby(['early','reference']):
    if i+j==1:a.plot(d.r,d.radius,color=blue if i else red,label='Earlier deep' if i else 'Reference')
for e,c in zip([.05,.1,.2],[green,blue,grey]):
    b.plot(r,2*r*np.maximum(0,2-2*e/np.maximum(1-r,1e-9)),color=c,label=f'e = {e:g} °C')
b.axhline(.5,color=red,ls='--',label='Reference')
for ax,y in zip([a,b],['Surface radius (°C)','Radius reduction (°C)']):
    ax.set(xlabel='Contrast retention r',ylabel=y,ylim=(0,None));ax.legend(frameon=False,fontsize=7,loc='upper left')
finish(2)
start('Critical bias bound','Minimum guaranteed price')
gain=2*r*np.maximum(0,2-.2/np.maximum(1-r,1e-9))
pd.DataFrame({'r':r,'threshold':gain+.1}).to_csv('threshold.csv',index=False)
a.fill_between(r,.1+gain,3,color='#f4dacb',label='Reference')
a.fill_between(r,.1,.1+gain,color='#c8dfef',label='Earlier deep')
a.plot(r,.1+gain,color=blue)
a.axhline(.6,color=grey,ls=':')
a.set(ylabel='Bias bound B (°C)',xlabel='Contrast retention r',ylim=(.1,3),xlim=(0,1))
a.legend(frameon=False,loc='upper right',fontsize=7)
for u,c in zip([.75,1.5,3],[green,blue,red]):
    y=x[x.radius<=u+1e-9].groupby('r').price.min().reindex(np.unique(x.r)).fillna(4)
    b.step(r,y,where='mid',color=c,label=f'{u:g} °C')
b.set(xlabel='Contrast retention r',ylabel='Price (units)',yticks=[1,2,3,4],yticklabels=['1','2','3','None'],ylim=(.7,4.3))
b.legend(loc='upper left',frameon=False,fontsize=7)
finish(3)
start('Seasonal surface temperatures','Fronts and depth contrast')
a.scatter(s.feb,s.aug,s=6,alpha=.6,color=blue,lw=0)
a.set(xlabel='February surface (°C)',ylabel='August surface (°C)')
b.scatter(s.front*100,z,s=6,color=green,alpha=.65,lw=0)
b.set(xlabel='Surface gradient (°C per 100 km)',ylabel='Surface minus deep (°C)')
finish(4)
start('Model frontier · field test pending','Cost at 12% minimum power')
for limit,c in zip([.01,.025,.05,.1],[grey,green,blue,red]):
    y=pd.read_csv('sensitivity.csv').query("rule=='DP' and feasible==True and limit==@limit")
    a.plot(y.goal*100,y.cost,'o-',ms=3,color=c,label=f'{limit*100:g}%' if len(y) else '1% infeasible')
a.set(xlabel='Required power (%)',ylabel='Expected price (units)',xlim=(0,22),ylim=(0,None))
a.legend(frameon=False,fontsize=7,title='Error cap',title_fontsize=7)
d=v.query('cap==4 and goal==0.12')
b.barh(range(8),d.cost,color=[grey,blue,blue,grey,grey,grey,red,green],height=.65)
b.set(yticks=range(8),yticklabels=['Random','Fixed','Linear c','Greedy c','Bayes','Info','Margin','DP'],xlabel='Expected price (units)',xlim=(0,.64))
finish(5)
start('Days failing the expanded bound','Change in score width')
g=pd.read_csv('physical_feasibility.csv').query("radius=='max_plus_point25' and season=='all'")
for year,k,c in [(2024,-.18,blue),(2025,.18,green)]:
    d=g[g.year==year]
    a.bar(np.arange(3)+k,100*d.violating_days/d.days,.34,color=c,label=str(year))
a.set(xticks=range(3),xticklabels=['Yellow–Bohai','Kuroshio','Med.'],ylabel='Days with any violation (%)',ylim=(0,100))
a.legend(frameon=False,ncol=2,fontsize=7)
d=pd.read_csv('movement.csv')
b.axvline(0,c=grey,lw=.8)
for i,k in d.iterrows():
    if k.n>7:b.plot([k.low,k.high],[i,i],color=blue,lw=2)
    b.scatter(k['mean'],i,color=red if k.n<8 else blue,s=20)
b.set(yticks=range(4),yticklabels=['North Feb','North Aug','Yellow Feb','Yellow Aug'],xlabel='Directed minus random (°C²)',ylim=(-.5,3.5))
finish(6)

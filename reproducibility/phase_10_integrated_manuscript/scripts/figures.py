"""Draw all seven plates from archived score tables and native field coordinates."""
import os,sys
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
if 'NATURE_SCRIPTS' in os.environ:
    sys.path.insert(0,os.environ['NATURE_SCRIPTS'])
    from audit_panel_alignment import require_matplotlib_panel_alignment
mpl.rcParams.update({'font.size':6.5,'axes.titlesize':7,'axes.linewidth':.5,'pdf.fonttype':42,'svg.fonttype':'none','xtick.major.width':.5,'ytick.major.width':.5,'xtick.major.size':2,'ytick.major.size':2,'axes.spines.right':False,'axes.spines.top':False})
blue,orange,green,gray='#126799','#bc520c','#087967','#727983'
def grid(titles):
    global fig,axes
    fig,ax=plt.subplots(1,3,figsize=(183/25.4,68/25.4))
    fig.subplots_adjust(left=.085,right=.976,bottom=.26,top=.84,wspace=.46)
    axes=ax
    for i,(a,t) in enumerate(zip(axes,titles)):
        a.set_title(t,pad=7)
        a.text(-.23,1.09,'abc'[i],weight='bold',size=8,transform=a.transAxes)
    return axes
def save(number):
    if 'NATURE_SCRIPTS' in os.environ:
        require_matplotlib_panel_alignment(fig,json_out=f'logs/align{number}.json',strict=True,tolerance_pt=1.5,gutter_tolerance_pt=1.5)
    for ext in ('pdf','svg','png'):
        fig.savefig(f'figures/F{number}.{ext}',dpi=600)
    plt.close(fig)
def field(a,x,y,z,cmap,limits):
    if z.ndim==2:
        art=a.pcolormesh(x,y,z,shading='nearest',cmap=cmap,vmin=limits[0],vmax=limits[1],rasterized=True)
    else:
        art=a.scatter(x,y,c=z,s=11 if len(z)<100 else 4,marker='s',linewidth=0,cmap=cmap,vmin=limits[0],vmax=limits[1])
    cax=a.inset_axes([.05,-.31,.90,.05])
    fig.colorbar(art,cax=cax,orientation='horizontal',ticks=np.linspace(*limits,3))
    a.set_ylabel("Latitude (°N)")
    a.text(1,-.12,"°E",transform=a.transAxes,fontsize=6)
    a.xaxis.set_major_locator(mpl.ticker.MaxNLocator(3))
    a.yaxis.set_major_locator(mpl.ticker.MaxNLocator(4))
z=np.load('source_data/Shelf_08.npz')
X,Y=z['X'],z['Y']
def water(a,t):
    field(a,X,Y,z['T'][t],'viridis',(23,31))
    sl=np.s_[::7,::4]
    if np.isfinite(z['V'][t]).any():
        a.quiver(X[sl],Y[sl],z['U'][t][sl],z['V'][t][sl],scale=3.5,width=.006,color='white')
a,b,c=grid(['SST and current (°C)','Surface gradient (°C/km)','Forecast gap (°C)'])
water(a,14)
dy,dx=np.gradient(z['T'][14])
field(b,X,Y,np.hypot(dx/7.2,dy/4.448),'magma',(0,.16))
field(c,z['x'],z['y'],z['gap'][14],'RdBu_r',(-5,5))
save(1)
r=pd.read_csv('../phase_09_optimal_observation/phase_09c/MINIMUM_COST_RESULTS.csv')
a,b,c=grid(['Exact disclosure threshold','Price of a certificate','Bias-free recovery bound'])
a.scatter(abs(r.target),r.exact_count,s=3,c=blue)
a.axhline(325,ls='--',lw=.7,c=orange);a.set(xlabel='Absolute contrast (°C²)',ylabel='Oracle observations')
b.scatter(r.exact_count,r.exact_price,s=3,c=green)
b.plot([325,650],[325,650],c=gray,ls='--',lw=.7)
b.set(xlabel='Unit-price count',ylabel='Heterogeneous price')
g=np.linspace(.1,1,100)
for t,col in ((.1,blue),(.25,orange)):
    c.plot(g,t/g,c=col,label=f'Noise {t:g}')
c.legend(frameon=False);c.set(xlabel='Projected sensitivity',ylabel='Worst error (unit target)')
save(2)
u=np.load('source_data/Yellow.npz')
axes=grid(['First EOF loading','Score coefficient (°C)','Sparse reconstruction error (°C)'])
for a,v,rng in zip(axes,[u['U'][:,0],u['q'],u['pred']-u['field']],[.08,.015,3]):
    field(a,u['x'],u['y'],v,'RdBu_r',(-rng,rng))
i=u['sites'];axes[2].scatter(u['x'][i],u['y'][i],s=10,facecolors='none',edgecolors='k',linewidth=.6)
save(3)
axes=grid(['1 August (°C)','15 August (°C)','31 August (°C)'])
for a,t in zip(axes,[0,14,30]):
    water(a,t)
    for j,col in enumerate(['#141414','#fc812c']):
        i=z['path'][:t+1,j]
        a.plot(z['x'][i],z['y'][i],'-o',ms=1.5,c=col,lw=.9)
        a.plot(z['x'][i[-1]],z['y'][i[-1]],'o',ms=4,mec='white',mew=.6,c=col)
save(4)
s=pd.read_csv('results/catalogue.csv')
axes=grid(['Correct decisions (%)','False decisions (%)','Mean price'])
for a,key in zip(axes,['correct','wrong','cost']):
    for i,(method,v) in enumerate(s.groupby('method',sort=False)):
        p=v[key].to_numpy()*(1 if key=='cost' else 100)
        a.plot(p,[i-.12,i+.12],lw=.6,c=gray)
        a.scatter(p,[i-.12,i+.12],s=18,color=[blue,orange])
    a.set_yticks(range(4),['Original','Fixed','Adaptive','Sign'])
    a.set_ylim(3.6,-.6)
    a.set_xlabel('Blue 0 °C    Orange +1.5 °C')
save(5)
s=pd.read_csv('results/risk.csv')
axes=grid(['Wrong (%)','Correct (%)','State retained (%)'])
for a,key in zip(axes,['wrong','correct','retained']):
    v=s.pivot(index='scenario',columns='method',values=key).loc[s.scenario.unique(),['legacy','paired_fixed','paired_adaptive']]*100
    im=a.imshow(v,cmap='magma' if key=='wrong' else 'viridis',aspect='auto',vmin=0,vmax=100,interpolation='nearest')
    a.set_yticks(range(len(v)),v.index,fontsize=5.6)
    a.set_xticks(range(3),['Raw','Fixed','Adaptive'],fontsize=6)
    fig.colorbar(im,cax=a.inset_axes([.05,-.31,.9,.05]),orientation='horizontal',ticks=[0,50,100])
save(6)
s=pd.read_csv('results/sparse.csv')
axes=grid(['Yellow Sea sites','North Sea sites','Contrast coverage (%)'])
for a,area in zip(axes,['Shelf','NorthSeaWide']):
    v=np.load('source_data/'+area+'.npz')
    field(a,v['x'],v['y'],v['q'],'RdBu_r',(-.04,.04))
    i=v['sites'];a.scatter(v['x'][i],v['y'][i],s=21,facecolors='none',edgecolors='black',lw=.6)
for name,col in [('Shelf',blue),('NorthSeaWide',orange)]:
    v=s[s.area==name]
    axes[2].scatter(100*v.coverage,np.arange(len(v)),s=12,color=col)
axes[2].axvline(95,ls='--',lw=.6,c=gray)
axes[2].set_yticks(range(8),['LS','GLS','Ridge','Bayes','Huber','GP','Greedy','Paired'])
axes[2].set_xlabel('Blue shelf    Orange North Sea')
save(7)

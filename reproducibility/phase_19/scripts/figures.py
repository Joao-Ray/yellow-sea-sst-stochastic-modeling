"""Python figure source. All paths relative to release."""
import csv
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'font.size':7.3,'axes.titlesize':8.2,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'axes.edgecolor':'#627481','text.color':'#152f41','axes.labelcolor':'#152f41','xtick.color':'#354d5d','ytick.color':'#354d5d','pdf.fonttype':42,'svg.fonttype':'none','legend.frameon':False,'legend.fontsize':6.5,'lines.linewidth':1.45,'svg.hashsalt':'p19'})
blue,red,green,gray='#2365a2','#bc452a','#087969','#617685'
def rows(path):
    return np.genfromtxt(path,delimiter=',',names=True,dtype=None if 'paths' in path else float,encoding='utf8')
def panel(titles):
    global fig,axs
    fig,axs=plt.subplots(1,3,figsize=(7.15,2.38),layout='constrained')
    fig.get_layout_engine().set(w_pad=.065,h_pad=.06,wspace=.02)
    for a,l,t in zip(axs,'abc',titles):
        a.set_title(l+'   '+t,loc='left',pad=9)
        a.grid(axis='y',color='#e2e9ed',lw=.55)
        a.set_axisbelow(True)
        a.tick_params(length=2.6)
    return axs
def export(i):
    fig.canvas.draw()
    rr=fig.canvas.get_renderer()
    boxes=[a.get_tightbbox(rr) for a in axs]
    assert all(b.x0>=0 and b.y0>=0 and b.x1<=fig.bbox.width and b.y1<=fig.bbox.height for b in boxes)
    assert all(x.x1<y.x0 for x,y in zip(boxes,boxes[1:]))
    print(i,'adjacent panel clearances in pt',*[round((y.x0-x.x1)*72/fig.dpi,1) for x,y in zip(boxes,boxes[1:])])
    for ext in ['pdf','svg','png','tiff']:
        opts={'pil_kwargs':{'compression':'tiff_lzw'}} if ext=='tiff' else {}
        fig.savefig('figures/Fig%d.'%i+ext,dpi=600,**opts)
    plt.close(fig)
a,b,c=panel(['Vertical response','Bias location','Independent calibration'])
# The accompanying captions specify units and idealized physical assumptions.
x=np.linspace(0,5,101)
g=.25*(1-np.exp(-x))
np.savetxt('source_data/response.csv',np.c_[x,g,1-3*g],delimiter=',',header='decay,deep,surface',comments='')
a.plot(x,1-3*g,color=red,label='Surface')
a.plot(x,g,color=blue,label='Deep')
a.set(xlabel='Integrated decay',ylabel='Response to unit anomaly',ylim=(-.04,1.05))
a.legend(loc='upper right')
b.plot(g,g**2/.01,color=blue,label='Instrument offset')
b.plot(g[1:],np.ones(100)*100,color=red,label='Upstream bias')
b.set(xlabel='Deep response',ylabel='Limiting precision',ylim=(-6,110))
b.legend(loc='center left')
n=np.arange(1,501)
with open('source_data/recovery.csv','w') as f:
    w=csv.writer(f);w.writerow(['n','none','fixed10','repeated'])
    curves=[.04*n/(1+n/(1+m)) for m in (0,10,n)]
    w.writerows(zip(n,*curves))
for j,l,k in zip(curves,['None','Ten only','One per cycle'],[red,blue,green]):
    c.plot(n,j,color=k,label=l)
c.set(xlabel='Physical readings',ylabel='Precision',yscale='log')
c.set_ylim(.009,15)
c.legend(loc='upper right',bbox_to_anchor=(1,.455),labelspacing=.15,borderpad=.05)
export(1)
a,b,c=panel(['Repeated differences','Calls at a tie','Calibration reuse'])
d=rows('results/paths.csv')
d=d[(d['law']=='equicorr')&(d['theta']==.1)]
for ax,data in [(a,d),(b,d[:5])]:
    ax.errorbar(data['rho'].astype(float)*100,100*data['wrong'],yerr=196*data['se'],color=red,marker='o',ms=3,capsize=1.8,label='Original, simulated')
    ax.axhline(5,color=gray,ls=':',label='Risk limit')
    ax.set(xlabel='Joint correlation (%)',ylabel='Wrong calls (%)')
a.legend(loc='upper left')
b.scatter([.5],[5.2358],marker='^',s=22,color='#172940',zorder=5)
b.axhline(4.9856,color=green,ls='--',label='Switch bound')
b.axhspan(4.86083-1.96*.06208,4.86083+1.96*.06208,color=green,alpha=.14,label='Switch, simulated')
b.set_ylim(4.5,6.35)
b.legend(loc='upper left')
from scipy.special import ndtr
h=np.linspace(0,1,201)
tail=ndtr((-3.06-.4*48/35-.25-.16*65)/np.sqrt(.8*48/35+.5+.16*(130+65*64*h)))
np.savetxt('source_data/calibration_failure.csv',np.c_[h,tail],delimiter=',',header='correlation,lower',comments='')
c.plot(h,100*tail,color=red)
c.axhline(5,color=gray,ls=':')
c.scatter([.1],[100*tail[20]],color=red,s=13)
c.set(xlabel='Calibration correlation',ylabel='Switch error floor (%)',ylim=(0,32))
export(2)
a,b,c=panel(['Certified price range','Expiring pilot','Detecting persistence'])
d=rows('results/envelope.csv')
ix=np.arange(len(d))
a.vlines(ix,d['L'],d['U'],color='#99b3c4',lw=3)
a.scatter(ix,d['L'],s=14,c=blue,label='Lower')
a.scatter(ix,d['U'],s=14,c=green,label='Upper')
a.set(xticks=ix,xticklabels=['0','.1','.25','.5','1','2.5','5','10'],xlabel='Correlation ceiling (%)',ylabel='Separated cost',ylim=(22,38))
a.set_ylim(22,42); a.legend(loc='upper center',ncol=2,handlelength=.8,columnspacing=.9)
s=np.array([[.925,1],[1.01,1.1],[1.35,1.501],[1.85,2],[2,2]])
np.savetxt('source_data/regime.csv',s,delimiter=',',header='lower,upper',comments='')
for i,(lo,hi) in enumerate(s):
    b.plot([lo,hi],[i,i],color=green if i==1 else blue,lw=2.6,marker='o',ms=3)
b.set(yticks=range(5),yticklabels=['Oracle','Pilot','Random','Fixed','All'],xlabel='Two-layer cost',ylim=(4.5,-.5))
d=rows('results/spectral_span.csv')
for nn,k in zip([2,8,32],[red,blue,green]):
    z=d[d['n']==nn]
    c.loglog(z['T_over_tau'],z['necessary_deployments_05'],'o-',ms=3,color=k,label=str(nn)+' readings')
c.set(xlabel='Span / decay time',ylabel='Deployments needed at least')
c.legend(loc='upper right')
export(3)
a,b,c=panel(['Two CTD channels','Yellow Sea profiles','Tracer mismatch'])
d=rows('calibration/scan_contrast.csv')
a.plot(d['elapsed_s'],d['difference_mK'],color=blue,lw=.85)
a.axhline(0,color=gray,ls=':')
a.set(xlabel='Elapsed time (s)',ylabel='5186 minus 5188 (mK)')
d=rows('ocean_physics/casts.csv')
b.plot(d['lon'],d['lat'],color=gray,lw=.65)
ok=np.isfinite(d['T40'])
b.scatter(d['lon'][~ok],d['lat'][~ok],s=8,color='#adb9c2',label='Excluded')
b.scatter(d['lon'][ok],d['lat'][ok],s=9,color=green,label='Usable')
b.set(xlabel='Longitude (°E)',ylabel='Latitude (°N)')
b.legend(loc='best')
d=rows('ocean_physics/pairs.csv')
for D,k in zip([40,50,60],[blue,red,green]):
    z=np.sort(d['epsilon_min'][(d['bottom_dbar']==D)&np.isfinite(d['epsilon_min'])])
    c.step(np.r_[0,z],np.arange(len(z),-1,-1)/len(z),where='post',color=k,label=str(D)+' dbar')
c.axvline(1,color=gray,ls=':')
c.set(xlabel='Allowance multiplier',ylabel='Fraction exceeding',xlim=(0,None))
c.legend(loc='upper right')
export(4)
a,b,c=panel(['Randomized crossover','Two possible loadings','Independent blocks'])
for y,lab,k in [(1,'Mobile 1',blue),(0,'Mobile 2',red)]:
    yy=np.array([y,1-y,1-y,y,1])
    a.plot(range(1,6),yy,'o-',ms=4,color=k,label=lab)
a.set(xticks=range(1,6),yticks=[0,1],yticklabels=['B','A'],ylim=(-.15,1.52),xlabel='Recording day',ylabel='Site with local standard')
a.legend(loc='upper left',ncol=2,handlelength=1,columnspacing=.7)
g=np.linspace(.05,1,100)
b.plot(g,g**2,color=blue,label='Offset')
b.plot(g,np.ones(100),color=red,label='Upstream')
b.plot(g,g**2/(1+g**2),color=green,label='Both')
b.set(xlabel='Normalized gain',ylabel='Limiting precision',ylim=(0,1.1))
b.legend(loc='center left')
d=rows('validation/planning.csv')
for r,k in zip([.5,1,2],[red,blue,green]):
    z=d[d['tau_over_sigma']==r]
    c.semilogy(z['rho'],z['blocks'],'o-',color=k,ms=3,label=f'Ratio {r:g}')
c.set(xlabel='AR coefficient',ylabel='Blocks in planning model')
c.legend(loc='upper left')
export(5)

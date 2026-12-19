"""Phase 20. Replot archived values without changing the underlying experiment.
Figure 1b uses the stated covariance rR. Figure 2b marks analytic roots.
Figure 3b and 5b summarize the original discrete grids. Figure 6a retains gaps.
"""
import os, hashlib, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch,Rectangle
from matplotlib.colors import LinearSegmentedColormap
from scipy.stats import norm
from scipy.optimize import brentq
from audit_panel_alignment import require_matplotlib_panel_alignment
os.chdir(Path(__file__).resolve().parent)
for line in Path('source.sha256').read_text().splitlines():
    sha,name=line.split()
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
for directory in ('qa','figures'): Path(directory).mkdir(exist_ok=True)
ink='#172C3B'; muted='#506775'; pale='#DEEAEE'; gray='#78909C'
blue='#185B92'; teal='#007F78'; red='#BF482B'; gold='#DC9E38'; violet='#755997'
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],
    'font.size':7,'axes.labelsize':7,'xtick.labelsize':6.8,'ytick.labelsize':6.8,'legend.fontsize':6.9,
    'axes.spines.right':False,'axes.spines.top':False,'axes.linewidth':.6,
    'axes.edgecolor':muted,'axes.labelcolor':ink,'text.color':ink,'xtick.color':ink,'ytick.color':ink,
    'xtick.major.size':2.6,'ytick.major.size':2.6,'xtick.major.width':.55,'ytick.major.width':.55,
    'xtick.major.pad':3.6,'ytick.major.pad':3.6,'axes.labelpad':5,'pdf.fonttype':42,'svg.fonttype':'none',
    'legend.frameon':False,'lines.linewidth':1.35,'lines.solid_capstyle':'round','svg.hashsalt':'sst-20'})
def read(n): return pd.read_csv('source_data/'+n+'.csv')
def canvas(one,two):
    fig,axes=plt.subplots(1,2,figsize=(183/25.4,88/25.4))
    fig.subplots_adjust(left=.097,right=.955,top=.84,bottom=.231,wspace=.345)
    for ax,key,title in zip(axes,'ab',(one,two)):
        ax.text(-.169,1.13,key,transform=ax.transAxes,weight='bold',size=8,va='center')
        ax.text(0,1.13,title,transform=ax.transAxes,weight='bold',size=7,va='center')
        ax.set_axisbelow(True)
    return fig,*axes
def grid(ax): ax.grid(axis='y',color=pale,lw=.48)
def key(f,handles):
    f.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.012),ncol=len(handles),
             handlelength=2.5,columnspacing=1.95,handletextpad=.65,borderaxespad=.35)
def handle(c,s,ls='-',m=None):
    return Line2D([],[],color=c,linestyle=ls,label=s,marker=m,markersize=3.6)
def save(fig,n):
    name='Fig'+str(n)
    fig.canvas.draw()
    require_matplotlib_panel_alignment(fig,json_out='qa/'+name+'.alignment.json',
        overlay_svg='qa/'+name+'.alignment.svg',strict=True,require_panel_labels=True)
    for ext in ('pdf','svg'):
        fig.savefig('figures/'+name+'.'+ext,dpi=600,facecolor='white')
    fig.savefig('figures/'+name+'.png',dpi=600,facecolor='white')
    fig.savefig('figures/'+name+'.tiff',dpi=600,facecolor='white',pil_kwargs={'compression':'tiff_lzw'})
    plt.close(fig)
    for script,extra in [('audit_pdf_text',[]),('audit_figure_collisions',['--json-out','qa/'+name+'.collisions.json','--overlay-pdf','qa/'+name+'.overlay.pdf'])]:
        res=subprocess.run([sys.executable,script+'.py','figures/'+name+'.pdf',*extra],text=True,capture_output=True)
        Path('qa/'+name+'.'+script+'.txt').write_text(res.stdout+res.stderr)
        print(name,script,res.returncode,(res.stdout+res.stderr)[:145],flush=True)
def tag(ax,x,y,s,c=ink,**kw):
    ax.text(x,y,s,ha='center',va='center',color=c,**kw)
def clean(ax):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
def target(ax):
    ax.axhline(95,ls=(0,(1.5,2.1)),lw=.85,color=ink,zorder=1)
def fig1():
    f,a,b=canvas('Persistent factors in the one-sign comparison','Residual correlation across distinct purchases')
    R=read('persistent_factor_correlation').set_index('stream').values
    assert np.allclose(R,R.T) and np.min(np.linalg.eigvalsh(R))>0
    cmap=LinearSegmentedColormap.from_list('signed',['#A4371D','#ECAC83','#F7F8F5','#8CBCD4','#124775'])
    a.set(xlim=(-.5,2.5),ylim=(2.5,-.5))
    for i in range(3):
        for j in range(3):
            v=R[i,j]
            a.add_patch(Rectangle((j-.5,i-.5),1,1,facecolor=cmap(float((v+1)/2)),edgecolor='white',lw=1.8))
            tag(a,j,i,f'{v:.2f}'.replace('-','−'), 'white' if v>.67 else ink,weight='bold' if i!=j else 'normal')
    a.set_xticks(range(3),['Ordinary (E)','Calibration (F)','Difference (D)'])
    a.set_yticks(range(3),['E','F','D'])
    a.set_ylabel('Persistent factor')
    clean(a)
    r=read('oracle_power').r.to_numpy()
    b.hlines([-.1,-.05,.05,.1],0,.15,color=pale,lw=.48,zorder=0)
    b.axhline(0,c=muted,lw=.62)
    for i,j,c,s,ls in [(0,2,blue,'E, D','-'),(0,1,red,'E, F','--'),(1,2,red,'F, D','-')]:
        y=r*R[i,j]
        b.plot(r,y,c=c,ls=ls)
        tag(b,.169,y[-1],s,c,weight='bold')
    b.set(xlim=(0,.184),ylim=(-.105,.124),xticks=[0,.05,.10,.15],yticks=[-.1,-.05,0,.05,.1],
          xlabel='Persistent residual fraction, r',ylabel='Correlation')
    f.text(.5,.044,'E  Ordinary reading      •      F  Calibration reading      •      D  Standardized joint difference',ha='center',color=muted)
    save(f,1)
def fig2():
    f,a,b=canvas('Power ceilings by dependence model','Joint factors near the 95% target')
    df=read('oracle_power')
    r,p1,p2,p3=df.values.T
    z=norm.ppf(.95)
    t1=.91/((2*z)**2-.36); t2=.5/((2*z)**2-.36)
    t3=brentq(lambda x:norm.cdf(z-np.sqrt(.36+.5/x))+norm.cdf(z-np.sqrt(1.44+.72/x))-.05,.001,1)
    assert np.isclose(t3,.0459045968) and np.isclose(p3[np.isclose(r,.05)][0],.933890)
    for ax in [a,b]:
        grid(ax); target(ax)
        ax.set_xlabel('Persistent residual fraction, r')
        ax.set_ylabel('Correct-call upper bound (%)')
    a.axvspan(.04,.055,fc='#EDF2F5',zorder=0)
    for y,c,ls in [(p1,muted,(0,(5,2.5))),(p2,blue,'-'),(p3,red,'-')]:
        a.plot(r,y*100,c=c,ls=ls)
        if y is not p1:
            zoom=(r>=.04-1e-9)&(r<=.055+1e-9)
            b.plot(r[zoom],y[zoom]*100,c=c,ls=ls)
    a.set(xlim=(0,.15),ylim=(54,101),xticks=np.arange(0,.151,.03),yticks=[55,65,75,85,95,100])
    b.set(xlim=(.04,.055),ylim=(91,98),xticks=[.04,.043,.046,.049,.052,.055],yticks=[91,92,93,94,95,96,97,98])
    for ax,t,c,dy in [(a,t1,muted,88.8),(b,t2,blue,97.2),(b,t3,red,92.6)]:
        ax.plot([t,t],[95,dy+(.4 if dy<95 and ax==b else -.4 if ax==b else 1.7)],c=c,lw=.7,ls='--')
        ax.scatter(t,95,s=19,fc=c,ec='white',lw=.62,zorder=5)
        tag(ax,t,dy,f'{t:.5f}',c,weight='bold')
    key(f,[handle(muted,'Independent factors','--'),handle(blue,'Joint factors, one sign'),handle(red,'Joint factors, shared tie'),handle(ink,'95% target',':')])
    save(f,2)
def fig3():
    f,a,b=canvas('Expected cost for separated states','Certified range on the tested grid')
    df=read('certified_schedules')
    assert len(df)==244
    methods=['fixed J','OC then J','fixed OC','J then OC']
    labels=['Fixed J','OC then J','Fixed OC','J then OC']
    colors=[teal,blue,red,violet]
    styles=['-','--','-',(0,(4,1.3,1,1.3))]
    assert (df.separated_expected_cost_upper[df.certificate.eq('feasible')]>0).all(), 'Cost must be strictly positive'
    grid(a); a.set_yscale('log')
    for i,(m,c,ls) in enumerate(zip(methods,colors,styles)):
        sel=df[df.method==m]; ok=sel.certificate.eq('feasible')
        assert ok.equals(sel.separated_expected_cost_upper.notna())
        x=sel.r[ok].values; y=sel.separated_expected_cost_upper[ok].values
        a.plot(x,y,c=c,ls=ls)
        a.scatter(x[-1],y[-1],s=12,fc=c,ec='white',lw=.4,zorder=4)
        b.plot([0,.06],[i,i],c=pale,lw=3.5,solid_capstyle='butt')
        b.plot([0,x[-1]],[i,i],c=c,lw=3.5,solid_capstyle='butt')
        b.scatter(x[-1],i,s=24,fc=c,ec='white',lw=.5,zorder=5)
        tag(b,x[-1]+.005,i-.287,f'{x[-1]:.3f}',c,weight='bold')
    a.set(xlim=(0,.04),xticks=np.arange(0,.041,.01),ylim=(48,22500),ylabel='Cost upper bound (design units)')
    a.set_yticks([50,100,300,1000,3000,10000],['50','100','300','1,000','3,000','10,000'])
    a.minorticks_off()
    b.set(xlim=(0,.06),ylim=(3.5,-.68),xticks=[0,.01,.02,.03,.04,.05,.06])
    b.set_yticks(range(4),labels); b.spines['left'].set_visible(False); b.tick_params(axis='y',length=0,pad=7)
    for ax in (a,b):ax.set_xlabel('Residual correlation cap, r')
    key(f,[handle(c,s,ls) for c,s,ls in zip(colors,labels,styles)]+[Patch(color=pale,label='Not certified')])
    save(f,3)
def fig4():
    f,a,b=canvas('Proposed probe rotation at each plateau','Sensitivity to probe depth mismatch')
    df=read('rotation_example')
    assert len(df)==5 and (df.first_left==df.second_right).all() and (df.first_right==df.second_left).all()
    a.set_xlim(-.32,3.32); a.set_ylim(5.56,.42)
    for _,row in df.iterrows():
        y=row.block
        for k,col in enumerate(['first_left','first_right','second_left','second_right']):
            v=row[col];x=[0,.87,2.13,3][k]
            c=blue if v=='A' else teal
            a.add_patch(Rectangle((x-.32,y-.346),.64,.692,fc=c,ec='none'))
            tag(a,x,y,v,'white',weight='bold')
        a.plot([1.37,1.63],[y,y],c=muted,lw=.85)
        a.plot([1.575,1.63,1.575],[y-.105,y,y+.105],c=muted,lw=.85)
    clean(a)
    a.set_yticks(range(1,6),['Reset '+str(i) for i in range(1,6)])
    a.set_xticks([0,.87,2.13,3],['Left','Right','Left','Right'])
    for x,lab in [(.435,'First reading'),(2.565,'After swap')]:
        tag(a,x,.21,lab,muted,clip_on=False)
    gd=read('gradient_sensitivity')
    assert np.allclose(gd.temperature_mismatch_C,gd.depth_mismatch_m*gd.assumed_gradient_C_per_m)
    b.hlines(np.arange(0,.51,.1),0,1,color=pale,lw=.48,zorder=0)
    for (g,group),col,dash in zip(gd.groupby('assumed_gradient_C_per_m'),[muted,teal,blue,violet,red],[':',(0,(4,1,1,1)),'--',(0,(6,2)),'-']):
        b.plot(group.depth_mismatch_m,group.temperature_mismatch_C,c=col,ls=dash)
        tag(b,1.107,g,f'{g:.2f}',col,weight='bold')
    b.set(xlim=(0,1.2),ylim=(-.018,.54),yticks=np.arange(0,.51,.1),xticks=np.arange(0,1.01,.2),xlabel='Depth mismatch (m)',ylabel='Temperature mismatch (°C)')
    tag(b,.27,.454,'Assumed gradient (°C/m)',muted)
    f.text(.5,.043,'Proposed design only      •      R1 supplies calibration data      •      R2 remains sealed for verification',ha='center',color=muted)
    save(f,4)
def fig5():
    f,a,b=canvas('Power ceiling at each purchase cap','First tested cap with a ceiling of at least 95%')
    df=read('finite_cap_oracle')
    grid(a);target(a)
    colors=[muted,blue,teal,red,violet]
    styles=[(0,(2,1.5)),(0,(5,2)),'-',(0,(5,1,1.2,1)),'-']
    marks=['o','s','D','^','v']
    assert len(df)==990
    for i,((r,d),c,ls,m) in enumerate(zip(df.groupby('r'),colors,styles,marks)):
        x=d.design_cost_cap.to_numpy();y=d.power_upper.to_numpy()*100
        a.plot(x,y,color=c,ls=ls,lw=1.1)
        stop=np.flatnonzero(y>=95)

        if len(stop):
            j=stop[0]
            assert x[j]==[18,24,73][i]
            a.scatter(x[j],y[j],marker=m,s=18,fc=c,ec='white',lw=.5,zorder=4)
            b.plot([3,x[j]],[i,i],color=c,lw=1.6)
            b.scatter(x[j],i,marker=m,s=28,fc=c,ec='white',lw=.55,zorder=3)
            tag(b,x[j]+14,i,str(x[j]),c,weight='bold')
        else:
            b.plot([3,200],[i,i],color=c,lw=1.05,ls='--')
            b.scatter(200,i,marker='>',s=22,fc=c,clip_on=False,zorder=4)
            tag(b,108,i-.277,'Below 95% through 200',c)
    a.set(ylim=(34,102),yticks=[40,50,60,70,80,90,95,100],ylabel='Correct-call upper bound (%)')
    b.set_ylim(4.49,-.52); b.set_yticks(range(5),[f'r = {r:.2f}' for r in sorted(df.r.unique())])
    b.spines['left'].set_visible(False);b.tick_params(axis='y',length=0,pad=5)
    for ax in [a,b]:
        ax.set(xlim=(0,201),xticks=[0,50,100,150,200],xlabel='Purchase cap (design units)')
    key(f,[handle(c,f'r = {r:.2f}',ls) for r,c,ls in zip(sorted(df.r.unique()),colors,styles)]+[handle(ink,'95% target',':')])
    save(f,5)
def fig6():
    f,a,b=canvas('Adjacent profiles of Argo float 6990659','Outcome counts by pressure and tolerance')
    df=read('retention_pairs');d=read('retention_summary')
    cats=['pass','T','S','TS','conflict']
    colors=['#177E77','#506F9E','#E9B655','#625079','#D44322']
    labels=['Common fit','T alone fails','S alone fails','Both fail','Conflict']

    ys=[0,1,2.45,3.45,4.9,5.9]
    assert len(df)==196 and (df.second_cycle-df.first_cycle==1).all()
    for k,row in d.iterrows():
        sub=df[(df.lower_edge_dbar==row.lower_edge_dbar)&(df.allowance_scale==row.allowance_scale)]
        assert len(sub)==row.n_pairs==sub.first_cycle.nunique()
        y=ys[k];left=0
        a.add_patch(Rectangle((2.5,y-.397),46,.794,fc='#E9EDEF',ec='none'))
        for cat,c in zip(cats,colors):
            v=sub[sub.category==cat]
            assert len(v)==row[cat]
            for cycle in v.first_cycle:
                a.add_patch(Rectangle((cycle-.5,y-.397),1,.794,fc=c,ec='white',lw=.34))
                if cat=='conflict':a.scatter(cycle,y,marker='o',s=5,fc='white',ec='none',zorder=4)
            if len(v):
                b.barh(y,len(v),left=left,height=.803,color=c,edgecolor='white',lw=.42)
                if cat=='pass':tag(b,len(v)/2,y,str(len(v)),'white',weight='bold')
                if cat=='conflict':tag(b,left+len(v)/2,y,str(len(v)),'white',weight='bold')
                left+=len(v)
        tag(b,left+3.4,y,'n = '+str(left),muted)
    a.set(xlim=(2.5,48.5),xticks=[3,10,20,27,33,39,43,48],xlabel='First cycle of each consecutive pair')
    b.set(xlim=(0,48),xticks=[0,10,20,30,40],xlabel='Adjacent pairs (count)')
    for ax in (a,b):
        ax.set_ylim(6.59,-.69)
        ax.set_yticks(ys,[str(int(r.lower_edge_dbar))+' dbar   '+str(int(r.allowance_scale))+'×' for _,r in d.iterrows()])
        ax.spines['left'].set_visible(False); ax.tick_params(axis='y',length=0,pad=5)
    key(f,[Patch(fc=c,label=lab) for c,lab in zip(colors+['#E9EDEF'],labels+['No eligible pair'])])
    save(f,6)
if __name__=='__main__':
    for draw in [fig1,fig2,fig3,fig4,fig5,fig6]:
        draw()

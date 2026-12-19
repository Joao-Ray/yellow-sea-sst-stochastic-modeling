"""Analytic Phase 20 calculations; no measured or simulated temperatures."""
from pathlib import Path
import math,csv
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from audit_panel_alignment import require_matplotlib_panel_alignment
root=Path(__file__).resolve().parent
data=root/'source_data'; figs=root/'figures'
data.mkdir(exist_ok=True); figs.mkdir(exist_ok=True)
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':7,'axes.spines.right':False,'axes.spines.top':False,'axes.linewidth':.7,'pdf.fonttype':42,'svg.fonttype':'none','legend.frameon':False})
blue='#23668b'; red='#ad4b42'; gray='#647279'; teal='#23887c'
a=1/np.sqrt(2); c=-.4*np.sqrt(2)
R=np.array([[1,a*c,a],[a*c,1,c],[a,c,1]])
d=np.array([.5,-.4,1/np.sqrt(2)])
z95=norm.ppf(.95)
critical=lambda x:x/((2*z95)**2-.36)
assert np.linalg.eigvalsh(R).min()>0
assert abs(d@np.linalg.solve(R,d)-.5)<1e-12
def write(name,headers,rows):
    with (data/name).open('w',newline='') as f:
        w=csv.writer(f); w.writerow(headers); w.writerows(rows)
def export(fig,n):
    fig.tight_layout(pad=1.2)
    require_matplotlib_panel_alignment(fig,json_out=str(figs/f'Fig{n}.alignment.json'),overlay_svg=str(figs/f'Fig{n}.alignment.svg'),strict=True)
    for ext in ['pdf','svg','png']:
        fig.savefig(figs/f'Fig{n}.{ext}',dpi=300)
    plt.close(fig)
def fig():
    return plt.subplots(figsize=(183/25.4,92/25.4))
write('persistent_factor_correlation.csv',['stream','E','F','D'],[[k,*v] for k,v in zip(['E','F','D'],R)])
f,ax=fig(); im=ax.imshow(R,vmin=-1,vmax=1,cmap='RdBu',aspect='equal')
ax.set(xticks=range(3),yticks=range(3),xticklabels=['Ordinary E','Calibration F','Joint difference D'],yticklabels=['Ordinary E','Calibration F','Joint difference D'])
for i in range(3):
    for j in range(3):
        ax.text(j,i,f'{R[i,j]:.2f}',ha='center',va='center',color='white' if abs(R[i,j])>.65 else 'black')
f.colorbar(im,ax=ax,label='Persistent factor correlation',shrink=.85)
export(f,1)
r=np.linspace(.005,.15,146)
q=lambda h:norm.cdf(np.sqrt(h)-z95)
p1=q(.36+.91/r);p2=q(.36+.5/r)
def shared_mass(r,p=.95):
    zp=norm.ppf(p)
    return norm.cdf(zp-np.sqrt(.36+.5/r))+norm.cdf(zp-np.sqrt(1.44+.72/r))
shared_r=brentq(lambda rr:shared_mass(rr)-.05,.001,1)
def shared_power(rr):
    return norm.cdf(brentq(lambda z: norm.cdf(z-np.sqrt(.36+.5/rr))+norm.cdf(z-np.sqrt(1.44+.72/rr))-.05,-12,100))
p3=np.array([shared_power(rr) for rr in r])
assert shared_mass(.045)<.05<shared_mass(.046)
print('shared tie critical r',shared_r,'at .05 smaller power ceiling',shared_power(.05),'null mass required at .046',shared_mass(.046))
write('oracle_power.csv',['r','independent_factors_power_upper','joint_factors_power_upper','shared_tie_min_power_upper'],zip(r,p1,p2,p3))
f,ax=fig();ax.plot(r,p1,c=blue,label='Independent factors');ax.plot(r,p2,c=red,ls='--',label='Joint factors, one sign');ax.plot(r,p3,c=red,label='Joint factors, shared tie')
ax.axhline(.95,c=gray,ls=':');ax.axvline(shared_r,c=red,ls=':',lw=.8);ax.axvline(critical(.91),c=blue,ls='--',lw=.8)
ax.set(xlabel='Persistent residual fraction r',ylabel='Upper bound on correct-call probability',ylim=(.5,1.005));ax.legend(loc='lower left');export(f,2)
def var(kind,n,r): return (4 if kind=='OC' else 2)*r+2*(1-r)/n
def margin(kind):return .8 if kind=='OC' else 1.
def cost(kind,n):return (2 if kind=='OC' else 2.5)*n
def needed(kind,r,alpha,beta):
    lim=(margin(kind)/(norm.ppf(1-alpha/2)+norm.ppf(1-beta)))**2
    den=lim-(4 if kind=='OC' else 2)*r
    return max(1,math.ceil(2*(1-r)/den)) if den>0 else None
def lower(kind,n,r,alpha):
    vmax=var(kind,n,r)
    gap=margin(kind)-np.sqrt(vmax)*norm.ppf(1-alpha/2)
    # A negative gap reverses variance monotonicity. Use a marginal
    # lower variance cap then, or zero power if degeneracy possible.
    diagonal=2/n
    total_abs=(4 if kind=='OC' else 2)
    vmin=max(0,diagonal-r*(total_abs-diagonal))
    v=vmax if gap>=0 else vmin
    if v==0: return float(gap>0)
    return norm.cdf(gap/np.sqrt(v))
rows=[]
# Balanced fixed and fresh two-stage schedules. Early sample count fixed at 6.
# All methods target 5% global wrong / 95% separated correct.
for rr in np.linspace(0,.06,61):
    for k in ['OC','J']:
        n=needed(k,rr,.05,.05)
        rows.append([rr,'fixed '+k,n or '',0,cost(k,n) if n else '',cost(k,n) if n else '',lower(k,n,rr,.05) if n else '',.05 if n else '',.05 if n else '','feasible' if n else 'not certified'])
    for early,last in [('OC','J'),('J','OC')]:
        n=needed(last,rr,.04,.04)
        earlyp=lower(early,6,rr,.01)
        rows.append([rr,early+' then '+last,6,n or '',cost(early,6)+cost(last,n) if n else '',cost(early,6)+(1-earlyp)*cost(last,n) if n else '',lower(last,n,rr,.04)-.01 if n else '',.05 if n else '',.05 if n else '','feasible' if n else 'not certified'])
write('certified_schedules.csv',['r','method','early_or_fixed_n','terminal_n','path_cost_cap','separated_expected_cost_upper','correct_lower','wrong_upper','abstain_upper','certificate'],rows)
f,ax=fig()
for method,col,ls in [('fixed OC',blue,'-'),('fixed J',teal,'-'),('OC then J',blue,'--'),('J then OC',teal,'--')]:
    arow=[x for x in rows if x[1]==method]
    ax.plot([x[0] for x in arow],[float(x[5]) if x[5]!='' else np.nan for x in arow],label=method,c=col,ls=ls)
ax.set(xlabel='Common correlation cap r',ylabel='Separated expected cost upper bound\n(design units)',yscale='log');ax.legend(fontsize=7);export(f,3)
# Fig4: planned allocation, not an experimental result
schedule=[['A','B'],['B','A'],['A','B'],['B','A'],['A','B']]
write('rotation_example.csv',['block','first_left','first_right','second_left','second_right'],[[i+1,*x,*x[::-1]] for i,x in enumerate(schedule)])
f,ax=fig()
for i,x in enumerate(schedule):
    for j,inst in enumerate(x+x[::-1]):
        ax.scatter(j,i,s=470,marker='s',color=blue if inst=='A' else teal)
        ax.text(j,i,inst,ha='center',va='center',c='white',weight='bold')
ax.set(xlim=(-.6,3.6),ylim=(4.7,-.7),xticks=range(4),xticklabels=['Left','Right','Left','Right'],yticks=range(5),yticklabels=[f'Reset {i}' for i in range(1,6)],title='Illustrative rotation — R1 calibration, R2 sealed verification')
ax.spines[['left','bottom']].set_visible(False);ax.tick_params(length=0)
ax.text(.5,-.13,'Position 1',transform=ax.get_xaxis_transform(),ha='center')
ax.text(2.5,-.13,'Position 2',transform=ax.get_xaxis_transform(),ha='center')
export(f,4)
# Fig5: full tape finite-cap oracle (a generous comparison experiment)
rows=[]
for rr in [.0,.01,.03,.05,.1]:
    for B in np.arange(3,201):
        cnt=np.array([B,B,int(B/2.5)])
        V=rr*R+(1-rr)*np.diag(1/cnt)
        h=.36+d@np.linalg.solve(V,d)
        qb=q(h); rows.append([rr,B,qb,B*max(0,.95-qb)])
write('finite_cap_oracle.csv',['r','design_cost_cap','power_upper','expected_cost_lower_at_cap'],rows)
f,ax=fig()
for rr,col in zip([0,.01,.03,.05,.1],[gray,blue,teal,red,'#785397']):
    ar=[x for x in rows if x[0]==rr]
    ax.plot([x[1] for x in ar],[x[2] for x in ar],label=f'r = {rr:g}',c=col)
ax.axhline(.95,c='black',ls=':',lw=.8);ax.set(xlabel='Hard cap (design units)',ylabel='Oracle upper bound on correct calls',ylim=(0,1.005));ax.legend(loc='lower right',fontsize=7);export(f,5)
# Fig6: real-data retrospective proxy screen, not independent validation.
# The ancestor cast contrasts are verified against its frozen SHA256 manifest.
import argparse,hashlib
from collections import Counter
parser=argparse.ArgumentParser()
parser.add_argument('--casts',type=Path,default=root.parent/'phase_19/ocean_physics/casts.csv')
args=parser.parse_args()
assert hashlib.sha256(args.casts.read_bytes()).hexdigest()=='02dbe96a8b43ff0d7ca31af482e4536be0ff4e34f90e6765aef5cfe42e2f420b'
casts=list(csv.DictReader(args.casts.open()))
cats=['pass','T','S','TS','conflict']
summary=[]; pairrows=[]
for D in (40,50,60):
    for scale in (1,2):
        counts=Counter()
        for u,v in zip(casts,casts[1:]):
            lo,hi=0.,1.; bad=[]
            for name,limit in [('T',scale),('S',.1*scale)]:
                key=name+str(D)
                if not u[key] or not v[key]:break
                x,y=float(u[key]),float(v[key])
                if x==0:l,h=(0,1) if abs(y)<=limit else (1,0)
                else:l,h=sorted(((y-limit)/x,(y+limit)/x))
                lo,hi=max(lo,l),min(hi,h)
                if max(0,l)>min(1,h):bad.append(name)
            else:
                cat=''.join(bad) or ('conflict' if lo>hi else 'pass')
                counts[cat]+=1;pairrows.append([D,scale,u['cycle'],v['cycle'],cat,lo,hi])
        summary.append([D,scale,sum(counts.values()),*[counts[k] for k in cats]])
assert summary[:2]==[[40,1,41,22,9,2,5,3],[40,2,41,34,2,3,2,0]]
write('retention_summary.csv',['lower_edge_dbar','allowance_scale','n_pairs',*cats],summary)
write('retention_pairs.csv',['lower_edge_dbar','allowance_scale','first_cycle','second_cycle','category','common_lower','common_upper'],pairrows)
f,ax=fig(); x=np.arange(len(summary));bottom=np.zeros(len(x))
for j,(lab,col) in enumerate(zip(['Common fit','T fails alone','S fails alone','Both fail alone','Shared r conflict'],[teal,blue,'#d9aa52',gray,red])):
    vals=np.array([v[3+j] for v in summary]);ax.bar(x,vals,bottom=bottom,color=col,width=.72,label=lab);bottom+=vals
ax.set(xticks=x,xticklabels=[f'{D} dbar / {s}×' for D,s,*_ in summary],ylabel='Adjacent cast pairs (count)',title='Retrospective float 6990659 — total discrepancy scenarios')
ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.15),fontsize=6);export(f,6)
# Additional pure sensitivity table; no measurements.
write('gradient_sensitivity.csv',['assumed_gradient_C_per_m','depth_mismatch_m','temperature_mismatch_C'],[(g,x,g*x) for g in [.01,.05,.1,.25,.5] for x in np.linspace(0,1,101)])
print('critical joint, independent',critical(.5),critical(.91))
print('power at r=.05 joint, r=.1 independent',q(.36+.5/.05),q(.36+.91/.1))
for method in ['fixed OC','fixed J','OC then J','J then OC']:
    print('r=0, .01, .03',method,[x for x in list(csv.reader((data/'certified_schedules.csv').open()))[1:] if x[1]==method and float(x[0]) in [0,.01,.03]])

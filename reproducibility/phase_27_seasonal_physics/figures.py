"""Recreate bilingual-ready source figures using Python and a local CJK font."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager,colors
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':[font_manager.FontProperties(fname=font).get_name(),'DejaVu Sans'],
    'font.size':8,'axes.titlesize':9,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,
    'axes.labelcolor':'#223644','axes.edgecolor':'#73838a','xtick.color':'#334653','ytick.color':'#334653',
    'pdf.fonttype':3,'svg.fonttype':'none','axes.unicode_minus':False})
navy,orange,grey='#136778','#bd542c','#6e7881'
def save(f,n):
    f.savefig(n+'.pdf',bbox_inches='tight',pad_inches=.06)
    f.savefig(n+'.png',dpi=360,bbox_inches='tight',pad_inches=.06)
    plt.close(f)

s=pd.read_csv('summary.csv')
fig,ax=plt.subplots(1,2,figsize=(6.4,3.25),width_ratios=[1,1.65],layout='constrained')
for j,(region,title) in enumerate(zip(['Bohai','North','South','Basin'],['渤海','北黄海','南黄海','全海域'])):
    y=np.arange(4)+j*4.75
    d=s[(s.region==region)&(s.season!='ANN')]
    for i,k in enumerate(['H','HL']):
        b=d[d.base==k]
        v=b.gain.to_numpy()
        c=[navy,orange][i]
        ax[1].errorbar(v,y+.15*(2*i-1),xerr=[v-b.lo,b.hi-v],fmt=['o','s'][i],color=c,lw=.95,ms=3,
                        label=['历史技巧','历史技巧与七天相关'][i] if j==0 else None)
        if not i:
            ax[0].scatter(b.median_days,y,color=navy,s=16)
            ax[0].text(-10,y.mean(),title,ha='right',va='center')
    if j<3:
        for a in ax:a.axhline(y[-1]+.875,lw=.55,color='#d4dce0')
for a in ax:
    a.set_ylim(18,-1)
    a.set_yticks(np.concatenate([np.arange(4)+4.75*i for i in range(4)]),list('冬春夏秋')*4)
    a.grid(axis='x',color='#e9edef',lw=.5)
    a.set_axisbelow(True)
    a.tick_params(length=2)
ax[0].set(xlim=(0,52),xlabel='记忆时间中位数（天）')
ax[1].axvline(0,lw=.8,color=grey)
ax[1].set_xlabel('加入记忆后的排名误差降幅（%）')
ax[0].set_title('a   季节记忆',loc='left')
ax[1].set_title('b   两种基线下的增益',loc='left')
ax[1].legend(loc='lower right',frameon=False,fontsize=7,handlelength=1)
save(fig,'Fig1')
u=pd.read_csv('winter_link.csv')
p=pd.read_csv('spring.csv').query('base=="H" and cap==90 and skill_pairs=="target"')
fig,ax=plt.subplots(1,2,figsize=(6.35,2.45),layout='constrained',width_ratios=[1.25,1])
for i,(key,label,c) in enumerate([('target','按结束日选样',navy),('inside','两日均在春季',orange)]):
    v=u[u['mode']==key]
    ax[0].plot(v.year,v.rho_skill,marker=['o','s'][i],ms=3,color=c,lw=1.05,label=label)
    w=p[p.memory_pairs==key]
    ax[1].scatter(w.gain,np.arange(5)+.1*(i*2-1),c=c,marker=['o','s'][i],s=16)
ax[0].set(ylim=(-.86,.82),xticks=[2016,2019,2022,2025],ylabel='空间秩相关系数',xlabel='验证年')
ax[0].axhline(0,c=grey,lw=.65)
ax[0].legend(frameon=False,ncol=2,fontsize=7,loc='upper left',columnspacing=.8,handlelength=1)
ax[1].axvline(0,c=grey,lw=.65)
ax[1].set(yticks=np.arange(5),yticklabels=['2001—2014','2006—2014','逐年扩展','滚动十年','滚动五年'],ylim=(4.55,-.55),xlim=(-2.25,3.6),xlabel='排名误差降幅（%）')
for a,t in zip(ax,['a   渤海春季记忆与七天技巧','b   训练窗口敏感性']):a.set_title(t,loc='left')
save(fig,'Fig2')
d=pd.read_csv('panel.csv.gz').query('season=="JJA"').groupby('cell').median(numeric_only=True)
g=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv')
fig,ax=plt.subplots(1,3,figsize=(6.5,3.1),layout='constrained')
for j,(field,title,unit,cmap) in enumerate([('mld','a   混合层厚度','m','viridis'),('delta9','b   上层温差','°C','magma'),('t40','c   40 m 温度','°C','coolwarm')]):
    a=ax[j]
    a.scatter(g.lon,g.lat,c='#e1e5e8',marker='s',s=8,lw=0)
    vals=d[field]
    lo,hi=np.floor(vals.min()),np.ceil(vals.max())
    if field=='t40':norm=colors.TwoSlopeNorm(10,vmin=lo,vmax=hi)
    else:norm=colors.Normalize(lo,hi)
    m=a.scatter(g.lon,g.lat,c=vals,cmap=cmap,norm=norm,s=8,marker='s',lw=0)
    a.set(aspect=1.23,xticks=[119,122,125],yticks=[34,37,40],xlabel='经度（°E）')
    a.set_title(title,loc='left')
    if not j:a.set_ylabel('纬度（°N）')
    cb=fig.colorbar(m,ax=a,orientation='horizontal',pad=.07,aspect=24)
    cb.set_label(unit)
    if j==2:cb.set_ticks([lo,10,hi])
save(fig,'Fig3')
d=pd.read_csv('spring_map.csv')
fig,ax=plt.subplots(1,3,figsize=(6.5,2.35),layout='constrained')
for j,(field,title,unit,cmap) in enumerate([('diff','a   记忆差值','天','RdBu_r'),('delta9','b   春季上层温差','°C','magma'),('mld_change','c   混合层厚度变化','m','viridis')]):
    a=ax[j]
    a.scatter(d.lon,d.lat,c='#e1e5e8',marker='s',s=34,lw=0)
    vals=d[field]
    lo,hi=np.floor(vals.min()),np.ceil(vals.max())
    norm=colors.TwoSlopeNorm(0,vmin=-40,vmax=40) if not j else colors.Normalize(lo,hi)
    m=a.scatter(d.lon,d.lat,c=vals,cmap=cmap,norm=norm,s=34,marker='s',lw=0)
    a.set(aspect=1.28,xticks=[118,119,120,121],yticks=[38,39,40],xlabel='经度（°E）',ylim=(37.4,40.6),xlim=(117.35,121.4))
    a.set_title(title,loc='left')
    if not j:a.set_ylabel('纬度（°N）')
    cb=fig.colorbar(m,ax=a,orientation='horizontal',pad=.08,aspect=24)
    cb.set_label(unit)
save(fig,'FigSpring')

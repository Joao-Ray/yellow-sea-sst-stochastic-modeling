"""Main figures. Data sources are the released CSVs. No model estimation."""
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd
import numpy as np
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':[font_manager.FontProperties(fname=font).get_name(),'DejaVu Sans'],
    'font.size':8,'axes.titlesize':9,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,
    'axes.labelcolor':'#203947','axes.edgecolor':'#7b8c96','xtick.color':'#35495a','ytick.color':'#35495a',
    'pdf.fonttype':3,'axes.unicode_minus':False})
colors=['#4d5667','#057775','#b45224']
labels=['历史基线','跨季记忆','季内记忆']
def save(fig,n):
    for ext in ['pdf','png']:
        fig.savefig(f'Fig{n}.'+ext,dpi=360,bbox_inches='tight',pad_inches=.06,metadata={'Creator':'Phase 28'})
    plt.close(fig)
def pair():
    return plt.subplots(1,2,figsize=(6.35,2.45),layout='constrained')
scores=pd.read_csv('scores.csv')
d=pd.read_csv('predictions.csv')
fig,ax=pair()
for a,metric,title in zip(ax,['gain','rho'],['a   百分位误差降幅（%）','b   预测与验证的空间秩相关']):
    for i,k in enumerate('HTI'):
        u=scores[scores.model==k]
        if not i and metric=='gain':continue
        a.plot(u.year,u[metric],color=colors[i],lw=.98,marker='os^'[i],ms=3.3,label=labels[i])
    a.axvspan(2025.5,2026.45,color='#eaedef',zorder=-2)
    a.axhline(0,c='#96a0ac',lw=.6,zorder=-1)
    a.set(xticks=np.arange(2016,2027,2),xlabel='春季年份',xlim=(2015.6,2026.45))
    a.set_title(title,loc='left')
ax[0].legend(frameon=False,loc='lower right',handlelength=1.3)
ax[1].legend(frameon=False,ncol=3,loc='lower center',columnspacing=.7,handlelength=1,fontsize=7)
ax[1].set_ylim(-.95,.86)
save(fig,1)
fig,ax=pair()
v=d[d.year==2026]
for i,k in enumerate('HTI'):
    ax[0].scatter(v.Y,v[k],s=8,marker='os^'[i],color=colors[i],alpha=.75,label=labels[i],lw=0)
ax[0].plot([-.1,.1],[-.1,.1],c='#9a9a9a',ls='--',lw=.8)
ax[0].set(xlabel='验证百分位（中心化）',ylabel='预测百分位（中心化）',ylim=(-.125,.13))
ax[0].set_title('a   2026年渤海99个格点',loc='left')
ax[0].legend(loc='lower right',fontsize=7,frameon=False,markerscale=1.25,handletextpad=.3)
r=pd.read_csv('ranking.csv').query('year==2026')
for i,k in enumerate('HTI'):
    x=[scores.query('year==2026 and model==@k').rmse.item(),r[r.model==k].reranked_rmse.item()]
    ax[1].plot([0,1],x,marker='os^'[i],color=colors[i],lw=1.1)
ax[1].set(xlim=(-.2,1.2),xticks=[0,1],xticklabels=['原始预测','重新排序后'],ylabel='百分位均方根误差')
ax[1].set_title('b   统一秩尺度前后',loc='left')
save(fig,2)
fig,ax=pair()
a=pd.read_csv('daily.csv',parse_dates=['date'])
a['day']=(a.date.dt.month*100+a.date.dt.day)
w=a.assign(y=a.date.dt.year).pivot(index='day',columns='y',values='energy_MJ')
x=np.arange(len(w))
ax[0].fill_between(x,w.min(1),w.max(1),color='#d4e9e6')
ax[0].plot(x,w.median(1),c=colors[1],lw=1.3)
ax[0].axhline(0,lw=.6,c=colors[0])
ax[0].set(xticks=[0,29,60,90,120],xticklabels=['2月1日','3月1日','4月1日','5月1日','5月31日'],ylabel='累计净热输入（MJ/m²）')
ax[0].set_title('a   逐日积分的中位数与年际范围',loc='left')
b=pd.read_csv('energy.csv')
ax[1].scatter(b.net,b.delta,s=23,c=colors[2],lw=0)
ax[1].set(xlabel='2—5月累计净热输入（MJ/m²）',ylabel='5月与2月上层温差之差（℃）')
ax[1].set_title('b   十年热输入与温差变化',loc='left')
save(fig,3)
fig,ax=pair()
r=pd.read_csv('reference_scores.csv').query('pixels==5 and days==30')
s=r.query('source=="multi" and reference=="external"')
for i,k in enumerate('HTI'):
    ax[0].plot(s.year,s[k],color=colors[i],lw=1,marker='os^'[i],ms=3.2,label=labels[i])
ax[0].set(xticks=np.arange(2016,2027,2),xlabel='春季年份',ylim=(-.73,.82),ylabel='空间秩相关')
ax[0].axhline(0,c='#9cabb2',lw=.6)
ax[0].legend(loc='lower center',ncol=3,frameon=False,fontsize=7,columnspacing=.7,handlelength=1)
ax[0].set_title('a   多传感器卫星验证',loc='left')
z=r.query('source=="multi" and year==2026').set_index('reference')
for i,k in enumerate('HTI'):
    ax[1].scatter(np.arange(3)+(i-1)*.16,z.loc[['external','matched','skill'],k],s=26,c=colors[i],marker='os^'[i])
ax[1].set(xticks=range(3),xticklabels=['卫星','同日网格','整季网格'],ylabel='空间秩相关',xlim=(-.55,2.55))
ax[1].set_title('b   2026年相同18个格点对照',loc='left')
save(fig,4)

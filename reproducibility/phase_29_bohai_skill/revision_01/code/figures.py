"""Main figures. Data sources are the released CSVs. No model estimation."""
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd
import numpy as np
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
font=next(f.fname for name in ('Noto Sans CJK SC','Noto Sans CJK JP','Microsoft YaHei','PingFang SC','SimSun') for f in font_manager.fontManager.ttflist if f.name==name)
font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':[font_manager.FontProperties(fname=font).get_name(),'DejaVu Sans'],
    'font.size':8,'axes.titlesize':9,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,
    'axes.labelcolor':'#203947','axes.edgecolor':'#7b8c96','xtick.color':'#35495a','ytick.color':'#35495a',
    'pdf.fonttype':42,'axes.unicode_minus':False})
colors=['#4d5667','#057775','#b45224']
labels=['历史回归','跨季记忆','季内记忆']
def save(fig,n):
    for ext in ['pdf','png']:
        fig.savefig(f'Fig{n}.'+ext,dpi=450,bbox_inches='tight',pad_inches=.06,metadata={'Creator':'Phase 29'})
    from PIL import Image
    im=Image.open(f'Fig{n}.png').convert('RGB').quantize(128)
    im.save(f'Fig{n}.png',optimize=True,dpi=(450,450))
    plt.close(fig)
def pair():
    return plt.subplots(1,2,figsize=(6.35,2.45),layout='constrained')
scores=pd.read_csv('scores.csv')
d=pd.read_csv('predictions.csv')
fig,ax=pair()
u=pd.read_csv('pairs.csv')
for a,metric,title in zip(ax,['rmse','loss_pct'],['a   相对直接平均的误差变化','b   相对直接平均的错序率变化']):
    m=u.pivot(index='year',columns='model',values=metric)
    for i,k in enumerate('TI',1):
        z=100*(m[k]/m.D-1) if metric=='rmse' else m[k]-m.D
        a.plot(m.index,z,color=colors[i],lw=1,marker='os^'[i],ms=3.4,label=labels[i])
    a.axvspan(2025.5,2026.45,color='#eaedef',zorder=-2)
    a.axhline(0,c='#5a626b',lw=.7,zorder=-1)
    a.set(xticks=np.arange(2016,2027,2),xlabel='春季年份',xlim=(2015.6,2026.45),ylabel='均方根误差变化/%' if metric=='rmse' else '错序率差/百分点')
    a.set_title(title,loc='left')
ax[0].legend(frameon=False,loc='upper left',fontsize=7)
save(fig,2)
fig,ax=pair()
q=pd.read_csv('annual_metrics.csv').query("year==2026").set_index("model").loc[['D','D_prime','H','T','I']]
y=np.arange(5)
for a in ax:
    a.set(yticks=y,yticklabels=['D','D′','H','T','I'],ylim=(4.6,-.65))
    a.grid(axis='x',color='#dee4ea',lw=.45)
    a.tick_params(axis='y',length=0)
for j,(k,label) in enumerate([('sd','预测百分位标准差'),('loss_pct','格点对错序率/%')]):
    a=ax[j]
    for idx,value in enumerate(q[k]):
        color=['#243e60','#516d8f','#737b83','#007870','#b75223'][idx]
        a.barh(idx,value,height=.51,color=color,zorder=2)
        a.text(value+(.002 if j==0 else 1),idx,format(value,'.4f' if j==0 else '.2f'),va='center',fontsize=7)
    a.set_xlabel(label);a.set_xlim(0,q[k].max()*1.42)
    a.set_title(['a   预测值的空间离散程度','b   预报技巧的空间错序'][j],loc='left')
save(fig,3)
fig,ax=pair()
u=pd.read_csv('annual.csv')
for a,k,lab,title in zip(ax,['net','stress'],['累计净热输入/(MJ·m⁻²)','风应力指标/(N·m⁻²)'],['a   冬春热输入','b   冬春风应力指标']):
    a.scatter(u[k],u.density,c=colors[1 if k=='net' else 2],s=20,lw=0)
    a.set(xlabel=lab,ylabel='密度差增量/(kg·m⁻³)')
    a.set_title(title,loc='left')
    a.margins(.15,.15)
save(fig,4)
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
save(fig,5)

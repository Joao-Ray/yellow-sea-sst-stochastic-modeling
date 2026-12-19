from pathlib import Path
import os
import pandas as pd
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Liberation Sans','DejaVu Sans'],'font.size':8,'legend.fontsize':7.5,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'phase22','legend.frameon':False})
blue,teal,orange,gray='#205A91','#00766A','#BB4A22','#605C73'
def start():
 f,a=plt.subplots(figsize=(180/25.4,78/25.4))
 f.subplots_adjust(left=.115,right=.72,bottom=.21,top=.93)
 a.tick_params(length=3,width=.65)
 return f,a
def save(f,a,i):
 a.legend(loc='center left',bbox_to_anchor=(1.01,.5),handlelength=2.6)
 f.canvas.draw()
 for label in [a.xaxis.label,a.yaxis.label,a.get_legend(),*a.get_xticklabels(),*a.get_yticklabels()]:
  if label.get_visible() and label.get_text() if hasattr(label,'get_text') else True:
   b=label.get_window_extent()
   if label in a.get_xticklabels()+a.get_yticklabels() and not a.bbox.overlaps(b.padded(15)):continue
   assert f.bbox.contains(*b.p0) and f.bbox.contains(*b.p1)
 f.savefig(f'Fig{i}.pdf')
 f.savefig(f'Fig{i}.svg')
 f.savefig(f'Fig{i}.png',dpi=600)
 im=Image.open(f'Fig{i}.png')
 assert im.width>=4250 and abs(im.info['dpi'][0]-600)<1
 assert '<text' in Path(f'Fig{i}.svg').read_text()
 plt.close(f)
f,a=start()
x=np.linspace(0,1,201)
for (region,g),color in zip(pd.read_csv('physical.csv').groupby('area',sort=False),[blue,teal,orange]):
 for col,style in [('cell_slope','-'),('common_slope','--')]:
  y=(abs(g.D.to_numpy()[:,None])>.1+g[col].to_numpy()[:,None]*x).sum(0)
  a.step(x,y,where='post',color=color,linestyle=style,lw=1.2,label=region if style=='-' else None)
for style,label in [('-','Cellwise'),('--','Common')]:a.plot([],[],style,color=gray,label=label)
a.set(xlabel='Temperature allowance (°C)',ylabel='Days retaining a decision',xlim=(0,1),ylim=(0,340))
save(f,a,1)
f,a=start()
g=pd.read_csv('bounds.csv')
assert len(g)==7
g=g[g.r<=.03]
assert len(g)==5
for y,marker,col,label in [(g.old_k*2.5,'s',gray,'Earlier fixed design'),(g.upper,'o',teal,'Revised fixed design'),(g.cap_lower_le200,'^',orange,'Necessary budget')]:
 a.scatter(g.r,y,s=26,marker=marker,c=col,label=label)
a.set(xlabel='Residual correlation cap',ylabel='Hard budget (design units)',ylim=(0,310),xticks=g.r)
save(f,a,2)
f,a=start()
df=pd.read_csv('stress.csv')
names=['iid','weak','budget','law_miss','strong']
for j,(name,color) in enumerate(zip(['19 legacy','20 OC','21 J','22 J'],[gray,orange,blue,teal])):
 g=df[(df.method==name)&(df.theta==.1)&(df.budget==87.5)].set_index('case').loc[names]
 a.errorbar(np.arange(5)+(j-1.5)*.15,g.wrong*100,yerr=g.se_wrong*196,fmt='o',ms=3.2,color=color,capsize=2,lw=.9,label='Phase '+name)
a.axhline(5,ls=':',lw=.9,color='black',zorder=0)
a.set(xticks=range(5),xticklabels=['0','0.005','0.01','0.08','0.10'],xlabel='Simulated persistent variance fraction',ylabel='Wrong calls at the tie (%)',ylim=(-1,32),yticks=range(0,31,5))
assert (df[(df.case.isin(names))&(df.theta==.1)&(df.budget==87.5)].wrong.max()<.31)
save(f,a,3)

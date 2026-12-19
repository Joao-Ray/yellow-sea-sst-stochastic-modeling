from matplotlib import pyplot as plt,font_manager
import pandas as pd,numpy as np
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
plt.rcParams.update({'font.family':[font_manager.FontProperties(fname=font).get_name(),'DejaVu Sans'],'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False})
u=pd.read_csv('satellite18.csv')
fig,(a,b)=plt.subplots(1,2,figsize=(6.4,2.65),layout='constrained')
a.plot([-1,1],[-1,1],color='#9aa7ae',ls='--',lw=.7)
a.axhline(0,c='#ced7db',lw=.6);a.axvline(0,c='#ced7db',lw=.6)
a.scatter(u.matched,u.external,c='#067776',s=16)
for v in u.query('cell in [507,586]').itertuples():
 a.annotate(str(v.cell),(v.matched,v.external),xytext=(-18,2),textcoords='offset points',color='#97370c')
a.set(xlabel='同日格网 技巧',ylabel='卫星样本技巧',xlim=(-1,1),ylim=(-1,1))
a.set_title('a   相同日期的18个格点',loc='left')
for i,k in enumerate(['external','matched','skill']):
 x=u['H_T_without_'+k]
 b.scatter(x,np.full(len(x),i)+np.linspace(-.12,.12,len(x)),s=12,c=['#067776','#545e75','#ae4b25'][i])
b.axvline(0,c='#777777',lw=.7)
b.set(yticks=[0,1,2],yticklabels=['卫星','同日格网','全季格网'],ylim=(-.5,2.5),xlabel='空间秩相关之差（历史减跨季）')
b.set_title('b   每次删除一个格点',loc='left')
fig.savefig('FigS1.pdf')
fig.savefig('FigS1.png',dpi=400)

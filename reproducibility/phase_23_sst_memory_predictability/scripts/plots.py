import numpy as np,pandas as pd,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Liberation Sans','DejaVu Sans'],'font.size':9,'legend.fontsize':8,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'JOUC23','legend.frameon':False})
colors=['#235C93','#008275','#C04E31','#68597E']
read=lambda n:pd.read_csv('results/'+n+'.csv')
def start():
 f,a=plt.subplots(figsize=(183/25.4,3.7));f.subplots_adjust(left=.14,right=.94,bottom=.19,top=.93);return f,a
def save(n,legend=True):
 if legend:a.legend(ncol=2,loc='best')
 f.canvas.draw()
 name=f'figures/Fig{n}'
 f.savefig(name+'.pdf');f.savefig(name+'.svg');f.savefig(name+'.png',dpi=600)
 f.savefig(name+'.tif',dpi=600,pil_kwargs={'compression':'tiff_lzw'})
 assert Image.open(name+'.tif').info['dpi'][0]>=599 and '<text' in open(name+'.svg').read()
 plt.close(f)
e=np.load('../phase_10a_figure_reconstruction/source_data/etopo_shelf.npz')
for n,s,col,cmap,label in [(1,'All','depth','Blues','Median depth (m)'),(4,'JJA','memory','viridis','Summer memory (days)')]:
 f,a=start();g=read('grid');g=g[g.season==s]
 a.contourf(e['x'],e['y'],e['z'],levels=[0,5000],colors=['#e4e3dd'])
 a.contour(e['x'],e['y'][e['y']>=32.8],e['z'][e['y']>=32.8],levels=[0],colors=['#737876'],linewidths=.35)
 v=g[col].where(g[col]>0);pts=a.scatter(g.lon,g.lat,c=v,cmap=cmap,s=15,marker='s',linewidth=0)
 a.set(xlim=(117,128),ylim=(32.8,41.6),xlabel='Longitude (°E)',ylabel='Latitude (°N)',aspect=1.24)
 f.colorbar(pts,ax=a,label=label,pad=.04)
 save(n,False)
m=read('memory');ac=read('acf')
f,a=start()
for j,(s,c) in enumerate(zip(['DJF','MAM','JJA','SON'],colors)):
 r=m[m.season==s];a.bar(np.arange(4)+(j-1.5)*.18,r.sd,width=.17,color=c,label=s)
a.set(xticks=range(4),xticklabels=['Bohai','Northern Yellow','Southern Yellow','Entire basin'],ylabel='Anomaly standard deviation (°C)',ylim=(0,1.55*m.sd.max()))
save(2)
f,a=start()
for s,c in zip(['DJF','MAM','JJA','SON'],colors):
 g=ac[(ac.region=='Basin')&(ac.season==s)];a.plot(g.lag,g.detrend,label=s,color=c)
a.axhline(1/np.e,c='.3',ls=':',lw=1);a.text(162,.393,'1/e')
a.set(xlabel='Lag from start day (days)',ylabel='Anomaly correlation',xlim=(0,180))
save(3)
f,a=start()
for k,c in zip(['AP','AR7','ridge','tree'],colors):
 g=read('skills').query("region=='Basin' and season=='All' and model==@k");a.plot(g.h,g.RMSE,'o-',ms=3,color=c,label={'EOFAR':'EOF–AR','tree':'Trees','ridge':'Ridge'}.get(k,k))
a.set(xlabel='Forecast lead (days)',ylabel='Basin-mean RMSE (°C)',xticks=g.h)
save(5)
f,a=start()
for (k,g),c,lab in zip(read('link').groupby('metric'),colors,['Persistence ACC','EOF–AR gain']):
 a.plot(g.year,g.rho,'o-',ms=4,c=c,label=lab)
a.axhline(0,c='.5',lw=.7);a.set(xticks=g.year,ylim=(-.45,.8),xlabel='Verification year',ylabel='Spatial rank correlation with memory')
save(6)
f,a=start()
for j,(s,c) in enumerate(zip(['DJF','MAM','JJA','SON'],colors)):
 g=m[m.season==s];a.scatter(np.arange(4)+(j-1.5)*.12,g.heat_r,c=c,s=27,label=s)
a.set(xticks=range(4),xticklabels=['Bohai','Northern Yellow','Southern Yellow','Entire basin'],ylim=(-.05,.62),ylabel='Heat flux–temperature change correlation')
save(7)
f,a=start()
for j,k in enumerate(['AP','OU','EOFAR','tree']):
 g=read('external').query('h==30 and model==@k');a.scatter(np.arange(4)+(j-1.5)*.13,g.rmse,color=colors[j],label={'EOFAR':'EOF–AR','tree':'Trees','ridge':'Ridge'}.get(k,k))
a.set(xticks=range(4),xticklabels=['AMSR2\nascending','AMSR2\ndescending','iQuam\nday','iQuam\nnight'],ylabel='30-day RMSE (°C)',ylim=(0,g.rmse.max()*1.5))
save(8)

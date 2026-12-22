from pathlib import Path
import os,numpy as np,pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.patches import Rectangle
from scipy.ndimage import map_coordinates
from PIL import Image
os.chdir(Path(__file__).parent)
for name in ['Arial','Arial Bold']:
 path=Path('/System/Library/Fonts/Supplemental/'+name+'.ttf')
 if path.exists():fm.fontManager.addfont(path)
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','DejaVu Sans'],'pdf.fonttype':42,'svg.fonttype':'none','font.size':8,'axes.linewidth':.55,'axes.edgecolor':'#475867','text.color':'#172B3C','axes.labelcolor':'#172B3C','xtick.color':'#344854','ytick.color':'#344854','xtick.labelsize':7,'ytick.labelsize':7,'xtick.major.width':.55,'ytick.major.width':.55,'xtick.major.size':2.6,'ytick.major.size':2.6})
g=pd.read_csv('cells.csv');ref=pd.read_csv('archived_grid.csv')
assert len(g)==651 and not g.duplicated(['lon','lat']).any()
assert (((g[['lon','lat']]*8)%2)==1).all().all()
g=g.merge(ref,on=['lon','lat'],suffixes=('','_archive'),how='outer',validate='1:1')
g['region_rule']=np.where((g.lat>=37.5)&(g.lon<121.15-.2*(g.lat-38.5)),0,np.where(g.lat>=37,1,2))
assert len(g)==651 and (g.region==g.region_archive).all() and (g.region==g.region_rule).all()
assert g.region.value_counts().sort_index().tolist()==[99,196,356]
e=np.load('etopo_shelf.npz');x,y,z=[e[k] for k in 'xyz']
assert np.isfinite(z).all()
g['depth_check']=[-np.median(z[round((b-31.125)*60)+1:round((b-31.125)*60)+15,round((a-117.125)*60)+1:round((a-117.125)*60)+15]) for a,b in zip(g.lon,g.lat)]
assert (g.depth_check==g.depth).all() and (g.depth==g.depth_archive).all()
g.to_csv('mask_check.csv',index=False)
f=plt.figure(figsize=(158/25.4,96.64333/25.4));f.patch.set_facecolor('white')
extent=[117,128,32.85,41.45]
axes=[f.add_axes([u,.305,.413,.604]) for u in [.079,.575]]
cmap=LinearSegmentedColormap.from_list('shelf',list(zip([0,.1,.2,.35,.5,.65,.8,1],['#e7f7f6','#c4e8e6','#99d3d7','#67b5c8','#3d94b5','#246f9f','#184c84','#0f2d5b'])),N=1024)
for k,ax in enumerate(axes):
 ax.set_facecolor('#eef4f7')
 if not k:
  xx=(np.arange(2478)+.5)*660/2478;yy=627-(np.arange(2217)+.5)*516/2217
  h=map_coordinates(z,np.array(np.meshgrid(yy,xx,indexing='ij')),order=1)
  im=ax.imshow(-h,extent=extent,origin='upper',cmap=cmap,norm=Normalize(0,100),aspect='auto',interpolation='none')
 else:
  # Exact same-region backing paths prevent PDF viewer hairlines.
  from matplotlib.path import Path as MPath
  from matplotlib.patches import PathPatch
  for j,color in enumerate(['#254C80','#138477','#E3AE51']):
   corners=g.loc[g.region==j,['lon','lat']].to_numpy()[:,None,:]+np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*.125
   ax.add_patch(PathPatch(MPath.make_compound_path_from_polys(corners),facecolor=color,edgecolor='none',zorder=.9))
  for i,r in g.iterrows():
   t=Rectangle((r.lon-.125,r.lat-.125),.25,.25,facecolor=['#254C80','#138477','#E3AE51'][int(r.region)],edgecolor='none',antialiased=False)
   t.set_gid('cell_'+str(i)+'_region_'+str(int(r.region)));ax.add_patch(t)
  assert len(ax.patches)==654
 ax.contourf(x,y,z,levels=[0,3000],colors=['#EAE8E1'],antialiased=False,zorder=3)
 ax.contour(x,y,z,levels=[0],colors=['#647575'],linewidths=.28,zorder=4)
 ax.set(xlim=extent[:2],ylim=extent[2:],xticks=[118,120,122,124,126],yticks=[34,36,38,40],xlabel='Longitude (°E)')
 ax.tick_params(labelleft=not k,pad=2.5)
 if not k:ax.set_ylabel('Latitude (°N)',labelpad=2)
 ax.text(0,1.04,'ab'[k],transform=ax.transAxes,weight='bold',fontsize=10)
 ax.text(.08,1.04,['Shelf bathymetry','OISST analysis regions'][k],transform=ax.transAxes,weight='bold',fontsize=9)
b=axes[1]
for X,Y,label,col in [(119.6,38.92,'Bohai','white'),(123.5,38.55,'North','white'),(123.2,34.82,'South','#202E40')]:
 b.text(X,Y,label,color=col,fontsize=8.4,ha='center',va='center',weight='bold',zorder=6)
# Displayed HM10 dash edges, in original image pixels. Not model sampling metadata.
edges=[4144,4205,4232,4293,4320,4382,4409,4470,4497,4558,4585,4647,4674,4735,4762,4823,4850,4912,4939,5000,5027,5088,5115,5177,5204,5265,5292,5353]
for pair in np.array(edges).reshape(-1,2):b.plot(117+(pair-3475.5)*11/2448.5,[35.5,35.5],color='#172B3C',lw=1.05,solid_capstyle='butt',zorder=5)
c=f.add_axes([.092,.134,.385,.029]);cb=f.colorbar(im,cax=c,orientation='horizontal',ticks=np.arange(0,101,20));cb.set_ticklabels(['0','20','40','60','80','≥100']);cb.set_label('ETOPO1 depth (m)',labelpad=2)
for k,(label,num,color) in enumerate(zip(['Bohai','North','South'],[99,196,356],['#254C80','#138477','#E3AE51'])):
 u=.577+k*.14
 f.add_artist(Rectangle((u,.139),.013,.022,transform=f.transFigure,facecolor=color))
 f.text(u+.018,.15,f'{label} ({num})',va='center',fontsize=7)
f.add_artist(mpl.lines.Line2D([.608,.657],[.071,.071],lw=1,ls='--',color='#172B3C',transform=f.transFigure))
f.text(.672,.071,'GLORYS section at 35.5° N',va='center',fontsize=7.6)
for ext in ['pdf','svg','png']:f.savefig('Fig1.'+ext,dpi=965)
a=Image.open('Fig1.png').convert('RGB');a.save('Fig1.tif',compression='tiff_lzw',dpi=(965,965));print(a.size);a.thumbnail((1280,820));a.save('preview.png')

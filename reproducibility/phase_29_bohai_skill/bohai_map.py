"""渤海春季四联图。运行 python bohai_map.py；直接读取前期归档输入。"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt, font_manager as fm, colors, ticker
from matplotlib.patches import Rectangle
from matplotlib.collections import PatchCollection
from matplotlib.lines import Line2D
import cartopy.crs as ccrs
from cartopy.mpl.ticker import LongitudeFormatter, LatitudeFormatter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'Fig1'
P28 = ROOT.parent / 'phase_28_bohai_validation'
INK = '#183344'
OCEAN = '#f7fbfc'
LAND = '#e5e3da'
COAST = '#737b78'
CRS = ccrs.PlateCarree()
# 全部面板同范围；东南侧留出空间给海洋节点。海岸线取自地形零等值线。
WEST,EAST,SOUTH,NORTH = 117.15,122.60,36.85,40.90

def style():
    names = {f.name for f in fm.fontManager.ttflist}
    fonts = ['Noto Sans CJK SC','Source Han Sans SC','Microsoft YaHei','PingFang SC',
             'SimSun','Noto Sans CJK JP','Noto Serif CJK SC','Noto Serif CJK JP']
    face = next((f for f in fonts if f in names),None)
    if not face:
        raise RuntimeError('请先安装思源黑体或 Noto Sans CJK，再重新启动 Python。')
    mpl.rcParams.update({'font.family':[face,'DejaVu Sans'],'font.size':7.3,
        'pdf.fonttype':42,'ps.fonttype':42,'axes.linewidth':.55,
        'axes.edgecolor':INK,'text.color':INK,'axes.labelcolor':INK,
        'xtick.color':INK,'ytick.color':INK,'axes.unicode_minus':True,
        'savefig.facecolor':'white','path.simplify':False})

def load_data():
    v=pd.read_csv(P28/'predictions.csv').query('2016<=year<=2025').copy()
    cols=['lon','lat','skill','Y','M_target','M_inside']
    assert len(v)==990 and np.isfinite(v[cols]).all().all()
    assert not v.duplicated(['year','cell']).any()
    assert v.groupby('cell').size().eq(10).all()
    assert v.groupby('cell')[['lon','lat']].nunique().eq(1).all().all()
    # 每个春季先独立排秩；并列取平均秩。将归档中心化百分位还原至百分数尺度。
    v['pct']=100*(v.groupby('year').skill.rank(method='average')-.5)/99
    np.testing.assert_allclose(v.pct,100*(v.Y+.5),atol=1e-9)
    v['delta']=v.M_target-v.M_inside
    g=v.groupby('cell')[['lon','lat','pct','delta']].mean()
    assert len(g)==99 and not g.duplicated(['lon','lat']).any()
    np.testing.assert_allclose(g.loc[[507,586],['lon','lat']],[[120.375,38.625],[120.375,39.375]])
    n=pd.read_csv(P28/'nodes.csv')
    # 先按原高斯网格分别取最近经、纬度，随后应用海陆掩膜，禁止将陆点重新分配。
    dist=sum((g[k].to_numpy()[:,None]-n[k].to_numpy())**2 for k in ('lon','lat'))
    idx=dist.argmin(1)
    np.testing.assert_array_equal(np.bincount(idx,minlength=len(n)),n.cells)
    for k in ('lon','lat','land'):
        g['node_'+k]=n[k].to_numpy()[idx]
    n=n.query('land==0').sort_values('cells',ascending=False)
    assert list(n.cells)==[59,2,1] and g.node_land.sum()==37
    g.to_csv(ROOT/'Fig1_values.csv',float_format='%.8f')
    with np.load(ROOT.parent/'phase_26_sst_validation/source/etopo_shelf.npz') as e:
        x,y,z=e['x'],e['y'],e['z']
    ix=(x>=WEST-.05)&(x<=EAST+.05)
    iy=(y>=SOUTH-.05)&(y<=NORTH+.05)
    return g,n,(x[ix],y[iy],z[np.ix_(iy,ix)])

def base(ax,terrain):
    x,y,z=terrain
    ax.set_xlim(WEST,EAST);ax.set_ylim(SOUTH,NORTH)
    ax.set_aspect(1/np.cos(np.deg2rad(39)))
    ax.set_facecolor(OCEAN)
    ax.contourf(x,y,z,levels=[0,4000],colors=[LAND],zorder=1)
    ax.contour(x,y,z,levels=[0],colors=[COAST],linewidths=.38,zorder=2)
    ax.set_xticks(np.arange(118,123));ax.set_yticks(np.arange(37,41))
    ax.xaxis.set_major_formatter(LongitudeFormatter(number_format='.0f'))
    ax.yaxis.set_major_formatter(LatitudeFormatter(number_format='.0f'))
    ax.xaxis.tick_top()
    ax.tick_params(length=2,pad=1.6,width=.48,labelsize=6.8)
    ax.spines['geo'].set_zorder(15)
    ax.grid(color='#738d99',lw=.32,alpha=.38,ls=(0,(2,3)),zorder=2.2)

def scale(fig,ax,m,ticks,label):
    p=ax.get_position()
    cax=fig.add_axes([p.x0+.01,p.y0-.028,p.width-.02,.012])
    cb=fig.colorbar(m,cax=cax,orientation='horizontal',ticks=ticks)
    cb.ax.tick_params(length=1.7,pad=1.2,labelsize=6.4,width=.42)
    cb.outline.set_linewidth(.38)
    cb.set_label(label,labelpad=1.6,fontsize=7.3)
    if cb.solids is not None:
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor('face')

def main():
    style()
    g,n,terrain=load_data()
    fig=plt.figure(figsize=(169/25.4,202/25.4))
    axes=[]
    for i,title in enumerate(['研究格点与海底地形','再分析海洋节点与格点权重',
                               '7 天持续性预报技巧','跨季与季内记忆之差']):
        left=[.063,.556][i%2];bottom=[.582,.080][i//2]
        ax=fig.add_axes([left,bottom,.427,.346],projection=CRS)
        base(ax,terrain)
        pos=ax.get_position()
        fig.text(pos.x0,pos.y1+.031,chr(97+i),fontsize=9.7,fontweight='bold',va='bottom')
        fig.text(pos.x0+.027,pos.y1+.031,title,fontsize=8.4,va='bottom')
        axes.append(ax)
    a,b,c,d=axes
    x,y,z=terrain
    lev=[0,5,10,15,20,25,30,40,50,60,80]
    bath=colors.LinearSegmentedColormap.from_list('bathy',['#eff9fb','#9fd6e2','#4396b8','#154874'])
    depth=np.ma.masked_where(z>=0,-z)
    m=a.contourf(x,y,depth,levels=lev,cmap=bath,extend='max',zorder=.5)
    a.contour(x,y,depth,levels=[10,20,30,50],colors='#396586',linewidths=.32,zorder=.7)
    a.scatter(g.lon,g.lat,s=7,facecolor=INK,edgecolor='white',linewidth=.35,zorder=4)
    for j,dy in [(507,-.29),(586,.30)]:
        r=g.loc[j];red='#ad3019'
        a.scatter(r.lon,r.lat,s=31,facecolor=red,edgecolor='white',lw=.8,zorder=5)
        a.annotate(str(j),(r.lon,r.lat),xytext=(121.47,r.lat+dy),ha='center',va='center',
           color=red,fontsize=7.4,fontweight='bold',bbox=dict(fc='white',ec='none',pad=1.1),
           arrowprops=dict(arrowstyle='-',color=red,lw=.9,shrinkB=3),zorder=6)
    scale(fig,a,m,[0,10,20,30,50,80],'水深 / m')
    # 虚线表示相邻高斯节点间的中分界线，并非海陆边界。
    for u in [119.0625,120.9375]:
        b.axvline(u,c='#655d54',lw=.75,ls=(0,(4,3)),zorder=3)
    for w in [(37.1422+39.047)/2,(39.047+40.9517)/2]:
        b.axhline(w,c='#655d54',lw=.75,ls=(0,(4,3)),zorder=3)
    for land,col in [(1,'#999b9a'),(0,'#287d87')]:
        q=g[g.node_land==land]
        b.scatter(q.lon,q.lat,s=8,c=col,marker='s',ec='white',lw=.25,zorder=4)
    orange='#b44515'
    for r in n.itertuples():
        b.scatter(r.lon,r.lat,marker='D',s=38,c=orange,ec='white',lw=.7,zorder=6)
        b.annotate(str(r.cells),(r.lon,r.lat),xytext=(6,4),textcoords='offset points',
                   color=orange,weight='bold',fontsize=8,bbox=dict(fc='white',ec='none',pad=.8),zorder=7)
    h=[Line2D([],[],marker=t,ms=4.8,ls='',color=col,label=label) for t,col,label in
       [('D',orange,'海洋节点'),('s','#287d87','计入（62）'),('s','#999b9a','排除（37）')]]
    b.legend(handles=h,loc='upper center',bbox_to_anchor=(.5,-.026),frameon=False,ncol=3,
             handletextpad=.2,columnspacing=.7,fontsize=6.7,borderaxespad=0)
    b.text(.5,-.139,'虚线为约 1.9° 网格的最近邻分界',transform=b.transAxes,ha='center',fontsize=7)
    # 原生0.25°格块逐个绘制，保持格点边界，不进行平滑、外推或空间插值。
    specs=[(c,'pct',colors.LinearSegmentedColormap.from_list('skill',
              ['#fff5c8','#b1dfbf','#49b2ab','#2375a0','#243665']),
              colors.Normalize(20,80),np.arange(20,81,10),'十年平均技巧百分位 / %'),
           (d,'delta',colors.LinearSegmentedColormap.from_list('memory',
              [(0,'#154780'),(1/6,'#5ba7c6'),(1/3,'#f6f5ef'),(2/3,'#e99e50'),(1,'#a32520')],N=256),
              colors.Normalize(-20,40),
              [-20,-10,0,10,20,30,40],'十年平均记忆差（跨季减季内） / d')]
    for ax,k,cmap,norm,ticks,label in specs:
        assert g[k].between(norm.vmin,norm.vmax).all()
        patches=[Rectangle((r.lon-.125,r.lat-.125),.25,.25) for r in g.itertuples()]
        pc=PatchCollection(patches,cmap=cmap,norm=norm,edgecolor='white',linewidth=.28,zorder=3)
        pc.set_array(g[k].to_numpy());ax.add_collection(pc)
        scale(fig,ax,pc,ticks,label)
    # 字形转换为路径，避免跨平台CJK字体替换。其余地图要素同样保持矢量。
    import io, cairosvg
    svg=io.BytesIO()
    with mpl.rc_context({'svg.fonttype':'path'}):
        fig.savefig(svg,format='svg')
    cairosvg.svg2pdf(bytestring=svg.getvalue(),write_to=str(OUT.with_suffix('.pdf')))
    fig.savefig(OUT.with_suffix('.png'),dpi=600)
    plt.close(fig)

if __name__=='__main__':
    main()

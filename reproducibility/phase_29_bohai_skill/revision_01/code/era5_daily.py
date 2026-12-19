"""方案 A，逐日 UTC 平均率，非累积量。输入定义及海岸处理见 README.md。"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import xarray as xr
from scipy.stats import spearmanr

ROOT=Path(__file__).resolve().parent
Q=['msnswrf','msnlwrf','msshf','mslhf']
W=['metss','mntss']
YEARS=range(2016,2026)

def need(test,msg):
    if not test:
        raise ValueError(msg)

def process(src,out):
    out.mkdir(parents=True,exist_ok=True)
    pts=pd.read_csv(ROOT/'predictions.csv')[['cell','lat','lon']].drop_duplicates().sort_values('cell')
    need(len(pts)==pts.cell.nunique()==99,'格点清单异常')
    dates=pd.date_range('2016-01-01','2025-12-31')
    dates=dates[dates.month.isin([2,3,4,5])]
    with xr.open_dataset(src) as raw:
        ds=raw.rename({k:v for k,v in [('valid_time','time'),('latitude','lat'),('longitude','lon')] if k in raw.dims})
        t=pd.DatetimeIndex(ds.time.values)
        need(t.is_unique and t.equals(t.normalize()),'日期应为每日唯一的 UTC 日标签 00:00')
        missing=dates.difference(t)
        pd.Series(missing,name='missing_UTC_day').to_csv(out/'missing_days.csv',index=False)
        need(not len(missing),'缺日，见 missing_days.csv')
        ds=ds.sel(time=dates)
        ix=[]
        for key in ['lat','lon']:
            x=ds[key].values
            mask=np.where((x>=pts[key].min()-.26)&(x<=pts[key].max()+.26))[0]
            ds=ds.isel({key:mask}).sortby(key)
            x=ds[key].values
            need(len(x)>1 and np.allclose(np.diff(x),.25),'必须为规则 0.25° 网格')
            j=np.searchsorted(x,pts[key])
            need(np.all((j>0)&(j<len(x))) and np.allclose(x[j]-pts[key],.125),'要求 OISST 位于 ERA5 四节点中心')
            ix.append(j)
        i,j=ix
        r,c=np.stack([i-1,i-1,i,i]),np.stack([j-1,j,j-1,j])
        land=ds.lsm.transpose('lat','lon').values[r,c]
        need(np.all((land>=0)&(land<=1)),'海陆掩膜异常')
        sea=land<.5
        count=sea.sum(axis=0)
        keep=count>0
        pts['n_ocean']=count
        pts['area_weight']=np.where(keep,np.cos(np.deg2rad(pts.lat)),0.)
        pts.to_csv(out/'coverage.csv',index=False)
        need(keep.any(),'无有效海洋节点')
        wt=pts.area_weight.values[keep]
        def match(k):
            z=ds[k].transpose('time','lat','lon')
            unit=z.attrs.get('units','').lower().replace(' ','').replace('**','').replace('^','')
            u='w' if k in Q else 'n'
            need(unit in [u+'m-2',u+'/m2'] or (k in W and unit=='pa'),k+' 单位不符，禁止直接输入累积量')
            a=z.values[:,r,c].astype(float)
            bad=(~np.isfinite(a))&sea
            if bad.any():
                d,h,g=np.where(bad)
                pd.DataFrame(dict(day=dates[d],cell=pts.cell.values[g],corner=h)).to_csv(out/('missing_'+k+'.csv'),index=False)
                raise ValueError(k+' 海洋节点缺测，停止计算')
            return np.where(sea,a,0.).sum(axis=1)[:,keep]/count[keep]
        flux=sum(match(k) for k in Q)
        stress=np.hypot(*[match(k) for k in W])
    daily=pd.DataFrame({'Q_Wm2':np.average(flux,1,wt),'tau_Pa':np.average(stress,1,wt)},index=dates)
    daily.to_csv(out/'daily.csv',index_label='day')
    by=daily.groupby(dates.year)
    ann=pd.DataFrame({'Q_MJm2':by.Q_Wm2.sum()*.0864,'tau_Pa':by.tau_Pa.mean()})
    gl=pd.read_csv(ROOT/'annual.csv',usecols=['year','temp','density']).set_index('year')
    ann=ann.join(gl,validate='one_to_one')
    need(list(ann.index)==list(YEARS) and np.isfinite(ann.values).all(),'年份或 GLORYS 增量不全')
    ann.to_csv(out/'annual_era5.csv',index_label='year')
    rows=[]
    for x in ['Q_MJm2','tau_Pa']:
        for y in ['temp','density']:
            for yr in [None,*YEARS]:
                v=ann if yr is None else ann.drop(yr)
                rho=spearmanr(v[x],v[y]).statistic if v[x].nunique()>1 and v[y].nunique()>1 else np.nan
                rows.append([x,y,yr or 'all',len(v),rho])
    tab=pd.DataFrame(rows,columns=['forcing','increment','omitted','n','rho'])
    tab.to_csv(out/'ranks.csv',index=False,na_rep='undefined')
    tab[tab.omitted!='all'].groupby(['forcing','increment']).rho.agg(['count','min','max']).to_csv(out/'loo.csv')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(7.2,3),layout='constrained',sharey=True)
    for ax,k,title in zip(axes,['Q_MJm2','tau_Pa'],['(a) Net heat input (MJ m⁻²)','(b) Wind stress (Pa)']):
        ax.scatter(ann[k],ann.density,color='#126579',s=20)
        for year,v in ann.iterrows():
            ax.annotate(str(year)[2:],(v[k],v.density),xytext=(4,3),textcoords='offset points',fontsize=8)
        ax.set_xlabel(title)
        ax.margins(.14)
    axes[0].set_ylabel('Density contrast change (kg m⁻³)')
    for ext in ['pdf','png']:
        fig.savefig(out/('Fig4_ERA5.'+ext),dpi=450)
    plt.close(fig)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('src',type=Path)
    ap.add_argument('--out',type=Path,default=Path('era5_results'))
    args=ap.parse_args()
    process(args.src,args.out)

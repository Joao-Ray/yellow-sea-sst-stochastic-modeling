"""运行 python check_507_586.py [raw_match.csv]。已质控的2026年春季日匹配记录，无插补。"""
from pathlib import Path
import sys
import pandas as pd

root = Path(__file__).resolve().parent
src = Path(sys.argv[1]) if len(sys.argv)>1 else root/'raw_match.csv'
d = pd.read_csv(src, parse_dates=['date'])
d = d[d.cell.isin([507,586]) & d.date.between('2026-03-01','2026-05-31')].copy()
if d.duplicated(['cell','date']).any() or d[['sst','oisst','pixels']].isna().any().any():
    raise ValueError('重复格点日或缺测，须回查原始匹配')
if d.pixels.lt(5).any() or d.groupby('cell').size().to_dict() != {507:30,586:32}:
    raise ValueError('有效日或像元数与归档不符')
d = d.sort_values(['cell','date'])
# 采用归档温差，允许输入的两列温度在导出时有舍入差。
delta = d.sst - d.oisst
if 'difference' in d and not (d.difference-delta).abs().le(1e-5).all():
    raise ValueError('温差与卫星减同日 OISST 不符')
d['delta_C'] = d.get('difference',delta)
d['month'] = d.date.dt.month
d['period'] = pd.cut(d.date.dt.day,[0,10,20,31],labels=['early','middle','late'])
by = ['cell','month']
n = d.groupby(by+['period'],observed=False).size().unstack()
stats = d.groupby(by).delta_C.agg(['size','mean','min','max']).join(n)
if len(stats)!=6:
    raise ValueError('三个月覆盖不完整')
stats.to_csv(root/'monthly.csv',float_format='%.8f')
d.to_csv(root/'daily.csv',index=False)
print(stats)
print('春季卫星减同日 OISST 均值（℃）',d.groupby('cell').delta_C.mean())

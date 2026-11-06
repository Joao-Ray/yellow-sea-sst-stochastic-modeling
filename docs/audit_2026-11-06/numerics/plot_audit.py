from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path('docs/audit_2026-11-06/numerics');r=pd.read_csv(P/'scores.csv');s=pd.read_csv(P/'spatial_scores.csv');ci=pd.read_csv(P/'spatial_paired_intervals.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
fig,axes=plt.subplots(1,3,figsize=(14.2,5.0),gridspec_kw={'width_ratios':[1,1,1.55]});horizons=[1,7,30]
groups=[('Regional anomaly + SST/heat/wind',r[r.representation.eq('seasonal_anomaly')&r.group.eq('sst_heat_wind')],'#ca5b36'),('Regional other tested models',r[~(r.representation.eq('seasonal_anomaly')&r.group.eq('sst_heat_wind'))],'#7c8a91'),('Source EOF grid model',s,'#247598')]
for name,q,col in groups:
 agg=q.groupby('horizon_days').agg(point=('abs_delta_q1','max'),rmse=('delta_rmse',lambda z:abs(z).max())).reindex(horizons)
 axes[0].plot(range(3),agg.point,marker='o',color=col,lw=1.6,label=name);axes[1].plot(range(3),agg.rmse*1000,marker='o',color=col,lw=1.6,label=name)
for i in [0,1]:axes[i].set_xticks(range(3),horizons);axes[i].set_xlabel('Forecast horizon (days)');axes[i].grid(axis='y',alpha=.2);axes[i].set_ylim(bottom=0)
axes[0].set_ylabel('Maximum absolute prediction difference (°C)');axes[0].set_title('a  Individual predictions',loc='left',weight='bold');axes[1].set_ylabel(r'Maximum absolute RMSE difference ($10^{-3}$ °C)');axes[1].set_title('b  Aggregate scoring',loc='left',weight='bold')
variants=['same_environment_repeat','equivalent_seasonal_sum','single_intercept_nextafter_positive','single_intercept_nextafter_negative','all_intercepts_nextafter_positive','all_intercepts_nextafter_negative'];labels=['Same-environment repeat','Equivalent seasonal sum','First intercept +1 ULP','First intercept -1 ULP','All intercepts +1 ULP','All intercepts -1 ULP']
f=s[s.horizon_days.eq(30)&s.target.eq('AMSR2_descending')&s.period.eq('2023-2025')];fc=ci[ci.horizon_days.eq(30)&ci.target.eq('AMSR2_descending')&ci.period.eq('2023-2025')]
for block,offset,col,marker in [(30,-.12,'#aab6be','o'),(60,.12,'#247598','s')]:
 for j,variant in enumerate(variants):
  row=fc[fc.variant.eq(variant)&fc.block_days.eq(block)].iloc[0];point=float(f[f.variant.eq(variant)].skill.iloc[0])*100;lo=row.variant_skill_lower*100;hi=row.variant_skill_upper*100
  axes[2].errorbar(point,j+offset,xerr=np.array([[point-lo],[hi-point]]),fmt=marker,color=col,markersize=3.2,capsize=2,lw=1,label=f'{block}-day blocks' if j==0 else None)
axes[2].set_yticks(range(6),labels);axes[2].invert_yaxis();axes[2].axvline(float(f.current_skill.iloc[0])*100,color='#ca5b36',lw=1,ls=':',label='Current reference');axes[2].set_xlabel('RMSE reduction vs baseline (%)');axes[2].set_title('c  Primary night-time 30-day comparison',loc='left',weight='bold');axes[2].grid(axis='x',alpha=.2);axes[2].legend(loc='upper left',bbox_to_anchor=(0,-.17),fontsize=8,ncol=2,frameon=False)
handles,labels0=axes[0].get_legend_handles_labels();fig.legend(handles,labels0,loc='lower left',bbox_to_anchor=(.04,.015),fontsize=8,ncol=2,frameon=False)
fig.subplots_adjust(left=.07,right=.99,top=.84,bottom=.29,wspace=.63)
fig.suptitle('2026-11-06 numerical audit: finite probes, not universal error bounds',fontsize=12,weight='bold')
fig.savefig(P/'sensitivity_summary.png',dpi=200);fig.savefig(P/'sensitivity_summary.svg');plt.close(fig)
(P/'sensitivity_summary_caption.md').write_text('Panels a–b report maxima across the explicitly tested variants, contexts and periods at each lead. Maxima in different panels need not come from the same scoring row. Regional predictions are regional means; EOF predictions are individual fixed-grid cell forecasts. Panel c retains 2023–2025 nighttime AMSR2 date/cell support and shows pointwise paired calendar-block intervals (1,999 draws); these are descriptive, not multiplicity-adjusted tests. The unchanged reference is 7.6172% RMSE reduction. Source files: scores.csv, spatial_scores.csv, spatial_paired_intervals.csv. All configured rows, including deterioration and the close ranking change, remain available.\n')

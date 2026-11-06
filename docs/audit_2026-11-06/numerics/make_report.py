from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
P=Path('docs/audit_2026-11-06/numerics')
r=json.loads((P/'summary.json').read_text());s=json.loads((P/'spatial_summary.json').read_text());v=json.loads((P/'verification.json').read_text())
reg=pd.read_csv(P/'scores.csv',float_precision='round_trip');sp=pd.read_csv(P/'spatial_scores.csv',float_precision='round_trip')
for frame,name in [(reg,'regional_effect_scale_comparison.csv'),(sp,'spatial_effect_scale_comparison.csv')]:
 frame['baseline_current_rmse_gap']=frame.baseline_rmse-frame.current_rmse
 frame['abs_delta_rmse_over_abs_gap']=np.divide(abs(frame.delta_rmse),abs(frame.baseline_current_rmse_gap),out=np.full(len(frame),np.nan),where=frame.baseline_current_rmse_gap.ne(0))
 frame['gap_zero_undefined']=frame.baseline_current_rmse_gap.eq(0)
 frame.to_csv(P/name,index=False)
focus=sp[sp.horizon_days.eq(30)&sp.target.eq('AMSR2_descending')&sp.period.eq('2023-2025')];largest=focus.loc[focus.delta_rmse.abs().idxmax()]
ci=pd.read_csv(P/'spatial_paired_intervals.csv');fci=ci[ci.horizon_days.eq(30)&ci.target.eq('AMSR2_descending')&ci.period.eq('2023-2025')]
rr=pd.read_csv(P/'rankings.csv');sr=pd.read_csv(P/'spatial_rankings.csv');ar=pd.read_csv(P/'archive_comparison.csv');tr=json.loads((P/'spatial_training_target_trace.json').read_text())['rows']
varlabels={'current_refit':'当前实现重训','same_environment_repeat':'同环境重复','equivalent_seasonal_sum':'等价季节求和','single_intercept_nextafter_positive':'首网格截距+1ULP','single_intercept_nextafter_negative':'首网格截距-1ULP','all_intercepts_nextafter_positive':'全部网格截距各+1ULP','all_intercepts_nextafter_negative':'全部网格截距各-1ULP'}
def mdtable(frame):
 cols=list(frame.columns);out=['| '+' | '.join(cols)+' |','| '+' | '.join(['---']*len(cols))+' |']
 for row in frame.itertuples(index=False,name=None):out.append('| '+' | '.join(str(x) for x in row)+' |')
 return '\n'.join(out)
rows=[]
for name,q in sp.groupby('variant',sort=False):rows.append({'预设实现':varlabels[name],'最大单网格差/℃':f'{q.max_abs_float32_prediction_difference.max():.8g}','最大绝对RMSE差/℃':f'{q.delta_rmse.abs().max():.8g}'})
hrows=[]
for h,q in sp.groupby('horizon_days'):hrows.append({'提前量/日':h,'最大单网格差/℃':f'{q.max_abs_float32_prediction_difference.max():.8g}','最大绝对RMSE差/℃':f'{q.delta_rmse.abs().max():.8g}'})
report=f'''# 树模型数值差异核查报告

核查日期：2026-11-06。仅报告实际运行。所有旧预测、旧模型和锁定输入均保持原校验值。下列大数组与逐预测证据在完整本地目录中保存；公开审阅包可能只含协议、脚本和汇总结果，见 [本地/公开材料说明](LOCAL_EVIDENCE_NOTE.md)，不能把仓库访问等同于全部实证数据已经公开。

## 结论与证据状态

- **当前证据已确认：**本次新完成 180 次区域树拟合、360 组评分，以及 21 次源海区 EOF 空间树拟合、126 组评分；另完成 6 次保留原档预处理状态的诊断性重训（9 组比较），完整保留 792 行日期配对的块重采样区间。独立汇总校验通过，见 [verification.json](verification.json)。
- **当前证据已确认：**同环境重复时，区域模型 36 对树数组完全相同，区域预测最大末位差为 {reg.loc[reg.variant.eq('same_environment_repeat'),'abs_delta_q1'].max():.3g} ℃。EOF 的三个重复拟合树数组相同，存储的 float32 预测与基准及原档逐格相同。另有三次独立读取与气候态/特征生成重复，66 个阶段记录全部一致，见 [preprocessing_repeats.json](preprocessing_repeats.json)。
- **当前证据已确认：**源海区 EOF 树对预设的局部季节参数和等价求和变化存在敏感性：最大单格预测变化 {s['max_abs_grid_prediction_difference']:.8g} ℃；最大绝对汇总 RMSE 变化 {s['max_abs_rmse_difference']:.8g} ℃。两个最大值对应不同评分组，不相互替代。单次预测稳定性、汇总分数稳定性和论文结论稳定性须分别判断。
- **仅有用户提供的历史描述，原始证据尚未核验：**“两海区、三个时长、18 组，约 0.115 ℃ 和 0.0033 ℃”。在现有仓库、相邻工作目录的研究脚本/报告/日志中未定位对应方案、参数与结果表。这不是反证，也不能将本次新 18 类区域异常模型配置或新空间结果冒充旧测试的重现。需原日志/配置路径后逐组对接。
- **历史记录已定位，但不作为本次结果替身：**`paper/anomaly_transfer/results/reconstruction_audit.json` 记录 2026-10-16 全部科学 CSV 的当时重建比较。新结果单独存放于本目录。

## 预设方案、范围与复现入口

[区域方案](protocol.json)及其 SHA-256 在评分前保存；[空间追加方案](spatial_protocol.json)另行预先保存。二者都是已知既有论文结果后的回顾性核查，未对新科学结论做前瞻预注册。最初只运行一次可行性模型及气候态系数比较，未用其评分选择方案；环境清单阶段曾因 uv 环境没有 pip 失败，未开始评分，错误保留于 [setup_failure.log](setup_failure.log)，随后改用安装包元数据读取。

区域范围为 2 种表征 × 3 个特征组 × 3 个提前量 × 2 个本地拟合海区 × 5 个实现 = 180 次拟合；加上源模型直接迁移至目的区的预测，并分别报告 2023–2025 与可用的 2026 SST-only 时段，共 360 组评分。使用存档的源区选参，没有重新选优。区域评分基线为固定的本地季节异常持续性（local_anomaly_persistence），其当前未扰动气候态在所有变体间保持不变；这不是目的区外部实验所用的网格 AR(1) 对照。异常模型将各区 SST 季节截距单独向正/负无穷移动一个 float64 可表示步长；其他系数及归一化尺度不变。等价实现只改变季节矩阵乘法的求和顺序。raw 模型保留相同五种实现作为负对照。

EOF 范围为 3 个提前量 × 7 个实现 = 21 次拟合。保留锁定的 EOF 基、权重、训练期、源区选择的超参数、200 棵树、随机种子和原 `n_jobs=2`。另对第一固定网格（不是根据误差选择）截距及所有网格截距各自实施 ±1ULP；等价求和用逐谐波累加替代矩阵乘法。OISST 全网格、AMSR2 两轨各报告两个时段，全部 126 行评分均保留，空间基线为原档 grid_anomaly_persistence。

按仓库根目录执行，使用项目环境；数据须依项目取得并验证原缓存校验值。命令仅写本审计目录，不能从空白机器直接跳过数据获取：

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
.venv/bin/python docs/audit_2026-11-06/numerics/run_audit.py
.venv/bin/python docs/audit_2026-11-06/numerics/run_spatial_audit.py
.venv/bin/python docs/audit_2026-11-06/numerics/repeat_preprocessing.py
.venv/bin/python docs/audit_2026-11-06/numerics/trace_spatial_targets.py
.venv/bin/python docs/audit_2026-11-06/numerics/verify_results.py
.venv/bin/python docs/audit_2026-11-06/numerics/make_report.py
```

本次区域运行约 {r['elapsed_seconds']/60:.1f} 分钟，空间运行约 {s['elapsed_seconds']/60:.1f} 分钟，实际耗时依机器、缓存和并行负载变化。没有更换随机种子、舍入预处理结果或调整线程来消除现象。线程环境设置是本次控制条件；不构成历史根因修复。

环境为 Python 3.11.16、NumPy 2.1.3、pandas 2.2.3、scikit-learn 1.7.2，macOS arm64。NumPy 构建报告使用 Accelerate，但其确切 BLAS/LAPACK 版本未报告，历史后端细节仍缺失。`threadpoolctl` 仅识别 OpenMP 池；不能把环境变量等同于已独立测量所有后端线程数。完整资料见 [environment.json](environment.json)、[installed_packages.txt](installed_packages.txt)、[numpy_config.txt](numpy_config.txt)。本地 Git HEAD 是旧基点，实际使用源文件 SHA-256 另行记录；不能仅以 HEAD 标识当前工作树。

## 差异追踪与根因边界

原始 OISST 子集校验记录位于 [spatial_input_chain.json](spatial_input_chain.json)，区域聚合输入与精确气候态参数位于 [input_chain.json](input_chain.json)。同一 CSV 用 pandas 默认解析与 `round_trip` 解析有 1,707 个数值末位不同，最大 3.55e-15 ℃；正式基准一直使用 `round_trip`。这一对照不能证明历史差异来自 CSV 解析。另一个复现核查从原始 OISST 网格重算两个区域各 6,087 日聚合值，与 round-trip CSV 逐项一致，见 `../reproduction/raw_to_regional_checks.csv`。

当前重新拟合的区域 SST 季节系数与旧模型档案存在约 2.13e-14 / 7.99e-15 的末位差。三次本次重算完全一致，因此本次未发现该环节的运行间波动；原档运行时为何生成不同末位尚未确定。不能由“能人为触发差异”推导“已找出原始差异来源”。

空间实验的第一受控变化是季节场求和或指定截距。随后模态分数和双精度目标增量变化，所有 21 个实现/时长的训练特征经 float32 转换后与基准完全一致。非重复数值变体的标准化训练目标最大变化为 {max(x['standardized_training_target_max_difference'] for x in tr):.3g}。树拓扑仍可改变：部分变体有 162–200 棵树改变。这把**本次人为扰动**的训练差异定位到目标及其标准化路径，不能归因于随机种子变化、数据重排或 float32 输入变更。完整树层级比较、首个差异节点、数组哈希及训练目标数组分别在 [spatial_trace.json](spatial_trace.json)、[spatial_training_target_trace.json](spatial_training_target_trace.json) 与 [spatial_training_target_arrays.npz](spatial_training_target_arrays.npz)。未重演某次分裂选择的全部候选杂质值，因此不将某一种底层舍入机制写成唯一已确认原因。

scikit-learn 1.7.2 官方 `fit` / `predict` 文档及本地实现确认 X 转换为 float32，见 [官方方法来源](official_method_source.md)。这也是同时记录 float64/float32 特征和 double 目标的依据。

## 单次预测、汇总误差和季节分布

空间实验全部目标/时段的最大值如下；每行是指定变体的样本内极值，不是普遍误差上界：

{mdtable(pd.DataFrame(rows))}

按提前量汇总，同样仅限已测试范围：

{mdtable(pd.DataFrame(hrows))}

最大网格差发生于 2025-04-16，38.875°N、123.625°E，30 日预测，“全部网格截距各 -1ULP”变体，原值 7.3680916 ℃、变体 7.4280829 ℃。该变体在 2023–2025 全网格 30 日预测的绝对差中位数 0.0066223 ℃，95% 分位数 0.0212212 ℃，99% 分位数 0.0296688 ℃；并非只有某一天非零。分季节 95% 分位数为 DJF 0.018169、MAM 0.023897、JJA 0.021359、SON 0.020781 ℃，这里是事后描述，不能推断普遍春季不稳定。所有变体、季节、极端日期都可查 [spatial_seasonal_differences.csv](spatial_seasonal_differences.csv)、[spatial_extreme_dates.csv](spatial_extreme_dates.csv) 和完整网格差 [spatial_prediction_deltas.npz](spatial_prediction_deltas.npz)。

区域模型在本次有限扰动下最大单日区域均值预测差 {r['max_abs_daily_prediction_delta']:.3g} ℃，最大绝对 RMSE 差 {r['max_abs_rmse_delta']:.3g} ℃，排名变动 {r['ranking_changes']}，基线优势符号翻转 {r['baseline_skill_sign_changes']}。这不覆盖其他季节系数、其他精度、平台或所有可能预处理变化，更不能否定未找到记录的历史测试。实质差异集中在 seasonal_anomaly + sst_heat_wind 组，其余组的预测变化仅为本次浮点末位量级；即使某些树拓扑改变，也不必然产生可观测的预测变化。最大区域预测差发生于目的区本地 30 日预报、2025-08-21；最大 RMSE 差来自源模型迁移到目的区的 7 日预报。两者都超过用户提供的历史描述中的极值，但配置尚未逐项对接，不能据此比较版本优劣。完整区域差分分布见 [scores.csv](scores.csv)、[seasonal_differences.csv](seasonal_differences.csv) 和 [paired_predictions.csv.gz](paired_predictions.csv.gz)。

## 论文优势、排名与不确定性

主比较是**同一 2023–2025 夜轨、同一 30 日时长、同一日期/网格支持**：基准 RMSE 与当前 EOF 树 RMSE 相差 {largest.baseline_current_rmse_gap:.8g} ℃。该组所有数值变体的最大绝对 RMSE 变化为 {abs(largest.delta_rmse):.8g} ℃，占该优势 {largest.abs_delta_rmse_over_abs_gap*100:.5g}%；没有用其他时段的全局极值去除这一组优势。相对基线降幅从原 {focus.current_skill.iloc[0]*100:.5g}% 变化为 {focus.skill.min()*100:.5g}%–{focus.skill.max()*100:.5g}%。每个空间评分的对应比值均见 [spatial_effect_scale_comparison.csv](spatial_effect_scale_comparison.csv)；区域见 [regional_effect_scale_comparison.csv](regional_effect_scale_comparison.csv)。分母为零时明确标为未定义，未设稳定性判定阈值。

全部 126 个空间评分中，基线优势符号无翻转；一项接近的模型排名改变：2023–2025 午后轨、7 日、全部截距 -1ULP，使 EOF 树从第 3 变为第 2。空间排名在原有七个网格模型中比较，其他模型保持原档，同一支持上比较；不能据此声称全部模型排序严格稳定。区域排名在相同表征、拟合方式、海区、时长与时段内，比较所有可用树特征组和固定原档 ridge 特征组（2023–2025 通常六项，2026 仅 SST 两项），不将基线或其他表征混入该排名。区域排名无变化。区域全部评分中，数值 RMSE 改变量相对该行基线差距的最大比率为 28.28%，发生于源区本地、7 日、异常 SST+heat+wind 模型：其当前 RMSE 比基线高 0.0087132 ℃，负向一步扰动又增加 0.0024639 ℃。这是接近基线的劣势而非已确认的模型优势。当前与扰动后的 30/60 日 skill 区间均跨越零，因此该小差距不能被解释为已确定的总体排序。该数值变体相对当前模型的 RMSE 差逐项区间却可不含零，说明“数值扰动小于整个方法抽样不确定性”不等于“数值扰动不可检测”。全部区间均保留，不筛选有利结果。见 [rankings.csv](rankings.csv)；空间排名见 [spatial_rankings.csv](spatial_rankings.csv)。

空间/区域不确定性都按实际配对日期重采样。空间每日损失先用实际支持的面积权重计算，重采样时保持整日空间场，不把 651 网格当作独立样本；AMSR2 未评分日期保留在日历中作为缺测。使用 30/60 日循环块、1,999 次抽样，报告固定变体相对基准的 RMSE 差区间及相对基线 skill 区间。此处是近似平稳损失假设下的**逐项描述区间**，不作新增多重显著性声明，也不把这些区间解释为所有参数扰动的概率范围。

主 nighttime h30 比较的变体 skill 95% 区间，跨全部变体和两种块长，下端最小为 {fci.variant_skill_lower.min()*100:.3f}%，上端最大为 {fci.variant_skill_upper.max()*100:.3f}%；每项下端均为正。数值变体相对当前模型的 RMSE 差区间均包含零。相比约 7.6% 的主比较，0.04 个百分点左右的变体跨度与其抽样区间宽度具有不同意义。主优势在这些局部测试下保留；这不解决浮标/OISST观测依赖、实时可获得性或跨海区推广问题。完整区间见 [spatial_paired_intervals.csv](spatial_paired_intervals.csv) 和 [paired_block_intervals.csv](paired_block_intervals.csv)。

## 复现验收与剩余工作

新区域树基准逐序列对照 72 个海区/模式/提前量/特征/时段组合，63 组在预先使用的 1e-10 ℃ 容差内。另 9 组均为 seasonal_anomaly + sst_heat_wind 树模型（3 个时长 × 源区本地/目的区本地/源区迁移），与原档预测最大差 {ar.max_abs_prediction_difference.max():.8g} ℃，最大绝对汇总 RMSE 差 0.00220347 ℃，这些包含重新估计气候态的流程仍未通过逐预测容差。SST-only 和 heat-only 不代表这 9 组已重现，见 [archive_comparison.csv](archive_comparison.csv)。这记录了**既有聚合输入、既有超参数下逐组树重训与预测复核的通过项和失败项**，不能代替重新下载、全部选参或所有模型端到端验证。EOF 当前基准三套逐格预测与原档完全一致，见 [spatial_archive_comparison.csv](spatial_archive_comparison.csv)。审核矩阵由总报告统一列出。

事后追加诊断另存 [方案](archive_climate_retrain_plan.json)、[结果](archive_climate_retrain.csv)、[日志](archive_climate_retrain.log)：保留原档气候态系数及归一化尺度，重新训练 6 个 SST+heat+wind 树模型后，9 个异常组合全部恢复原预测（最大差 3.55e-15 ℃），树的 feature/threshold/children/value 数组亦完全相同。该结果把当前重训差异限定到重新估计气候态/归一化状态的分支；它没有说明历史末位差异为何发生，不能唯一指认某个季节系数或底层后端，也不能把“使用原档预处理状态可重现”写成“从原始数据重新估计全部状态也已逐项重现”。正式存档与失败项未被这个诊断覆盖。

仍需：(1) 找到历史 18 组原配置/日志，核参数具体含义、环境与原始预测；(2) 若要查明旧区域气候态末位根因，取得原运行后端和完整运行清单做受控环境对比；(3) 跨平台、重新拟合 EOF 基、其他系数/更广扰动和浮标匹配流程的数值敏感性尚未完成，不能外推；(4) 由领域教师审定实际预报场景中 0.01–0.06 ℃ 局部变化的应用意义。本次没有提出未经验证的舍入补丁，没有改写原模型优势或删除不利结果。

## 审查图

![Numerical sensitivity summary](sensitivity_summary.png)

三幅图分别显示单次预测极值、汇总 RMSE 改变量、主比较的日期块区间。各面板极值可能属于不同评分行；区域均值和网格点预测的空间尺度不同。详见 [图注](sensitivity_summary_caption.md)。

## 审查材料索引

- 预设方案与精确参数：[protocol.json](protocol.json)、[spatial_protocol.json](spatial_protocol.json)、[input_chain.json](input_chain.json)、[spatial_exact_perturbations.json](spatial_exact_perturbations.json)。
- 全部评分/配对结果：[scores.csv](scores.csv)、[paired_predictions.csv.gz](paired_predictions.csv.gz)、[spatial_scores.csv](spatial_scores.csv)、[spatial_daily_losses.csv.gz](spatial_daily_losses.csv.gz)。
- 树结构/数据链：[trace.json](trace.json)、[tree_array_hashes.json](tree_array_hashes.json)、[spatial_trace.json](spatial_trace.json)、[spatial_training_target_arrays.npz](spatial_training_target_arrays.npz)。
- 可执行脚本：[run_audit.py](run_audit.py)、[run_spatial_audit.py](run_spatial_audit.py)、[verify_results.py](verify_results.py)；原运行输出 [run.log](run.log)、[spatial_run.log](spatial_run.log)。
- 独立汇总核验：[verification.json](verification.json)；最终文件完整性清单 `final_checksums.json` 在全部报告写完后生成。首轮运行中的 `interim_manifest.json` 是中途写出的快照，运行日志当时尚在输出，不以该快照验证最终日志。
'''
(P/'REPORT_zh.md').write_text(report)
print('wrote numerical report')

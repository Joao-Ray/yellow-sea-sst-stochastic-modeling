# 独立交叉审查：数值敏感性、配对统计和复现状态

日期：2026-11-06。审查者未编写原数值实验；本次只读取既有实验材料，并另行执行分组重算、全部区间复算和六个模型重训。仅新增本文件，不覆盖实验、方案、预测、稿件或原评分。本次属于同一机器/环境的独立代码审查与复算，不是外部实验室认证、跨平台复现或新增独立海洋观测。

## 结论及已执行核查

主稿§3.9、§4.10及补充S17的当前数值、比较范围和统计限定与所查证据一致。未发现需要撤回这些数值的计算错误。限定仍需保留：历史18组来源未定位；现有实验不是普遍误差界；局部稳定的总体评分不等于逐次预测稳定；重训成功依赖预处理状态的版本。

| 核对对象 | 本次直接检查或重算 | 结果 |
|---|---|---|
| 区域拟合数 | `trace.json`每一模型/域/variant；2表征×3特征组×3时长×2拟合域×5实现 | 180 fits，全部保留 |
| 区域评分数 | `scores.csv`完整唯一键；每实现54组2023–25评分，加18组SST-only的2026评分 | 360 scores；每实现72组 |
| 当前重训与原档 | `archive_comparison.csv`全部72组，与复现矩阵逐键匹配 | 63组在1e-10℃内；9组超过容差，未隐藏 |
| 空间EOF树 | `spatial_trace.json`及`spatial_scores.csv` | 7实现×3时长=21 fits；再乘3目标×2时期=126 scores |
| 独立评分复算 | 从317,790条区域配对预测、78,813条空间日损失重算360+126组 | 486组的RMSE和ΔRMSE均与存表相同，最大差0 |
| 独立区间复算 | 独立“日期抽取次数向量”实现，复算576区域+216空间区间行 | 792组全部通过；最大端点差3.552713678800501e-15；全部存表端点有限 |
| 方案完整性 | 三份数值方案分别重算SHA256并比较侧录 | `protocol.json`、`spatial_protocol.json`、`archive_climate_retrain_plan.json`均一致 |
| 原档气候态条件重训 | 本审查者额外重训6模型，检查9组×1,096日期、所有200棵树的5种数组及scaler | 预测最大差3.552713678800501e-15℃；无超容差值；树数组和scaler完全相同 |
| 逐模型复现矩阵 | 读取更新后的1,764行及新增条件重训列 | 原9个失败仍保留，另9行条件通过，不以通过替换失败 |

180与21是原方案拟合数，不包含本审查者最后额外执行的六个核查拟合。72和9是**评分上下文数**，不是72或9个独立训练样本；source transfer复用源区模型。1,764是矩阵条目数，不是独立实验数。

## 最大差值的比较对象

| 数值 | 实际对象与条件 | 不能混写为 |
|---|---|---|
| 0.13125851718881165℃ | 区域异常树，目的区本地拟合，SST+heat+wind，30日，负一float64步长；2025-08-21；variant减current refit | 空间EOF树最大差、原档复现差、所有海区误差上界 |
| 0.0036255542142064057℃ | 区域异常树，同特征组，7日源到目的区迁移，2023–25 pooled RMSE；负一步变体减current refit | 上一条单日差对应的同一比较；主夜间AMSR2优势 |
| 0.0983331118575776℃ | 当前重新估计climate后的区域树对原档；7日迁移；9个失败评分组之一 | 人为一步扰动对current refit的差 |
| 0.05999135971069336℃ | 空间EOF树，30日，全部网格截距负一步，float32存储预测差；38.875°N/123.625°E，2025-04-16；全网格2023–25 | 区域均值差或所有126组的RMSE差 |
| 0.0013376556308357657℃ | 空间EOF树，同变体30日，全网格OISST，2026年1–8月 pooled RMSE差 | 主2023–25夜间AMSR2比较的RMSE变化 |

区域排名检查在相同表征、域/拟合方式、时长和时期内进行：三个树特征组与固定原档ridge参照共同排序。没有检验所有表征/所有历史模型的全球排名。空间排名把变体EOF树与其余六个固定原档模型比较；唯一变化是2023–25下午AMSR2七日从第3到第2。所有已测试基线skill正负号保持；这不能推广到未测试实现或近边界模型。

主2023–25夜间AMSR2三十日空间比较共有1,002个有效日期，保留完整1,096日日历中的缺测间隔。变体skill为7.6021676501%–7.6438416497%，current为7.6172304746%。12个非current变体/区间长度组合的下界均为正，最小下界4.0670149622%。这只是给定日历块近似、有限观测支持和指定数值变体下的pointwise区间；不证明统计独立，也不增加新的Holm校正显著性声明。

## 统计实现检查

区域代码先在同一日期配对`current`、`variant`、固定baseline与相同observed，再共同抽取日期。区域窗口均为完整连续日历，本审查逐组检查无重复日期且日间隔为一天。空间代码先计算同日所有有效网格的余弦纬度加权平方损失，再保留完整日历并把缺测日三列同时设为NaN。重采样按整日进行，未把格点、平台或同一日的多个观测当作独立重复。

本审查采用与生产实现不同的累积方式：生产脚本对重采样索引直接取损失；本审查把同样的起点抽样转为日期出现次数矩阵，然后矩阵乘法求加权损失均值。空间分母是每次抽样中的有效日期数，因此不会把缺测日算成零误差。三列共享同一次数向量和同一缺测掩膜。所有792行按相同随机种子20261106、1,999次、30/60日环形块复算；未更换种子来改善区间。

核心独立复算函数如下，`losses`列依次为current MSE、variant MSE、baseline MSE，空间序列须先补为完整日历：

```python
import numpy as np

def independently_recompute_bounds(losses, block_days):
    n = len(losses)
    rng = np.random.default_rng(20261106)
    starts = rng.integers(n, size=(1999, int(np.ceil(n / block_days))))
    positions = (starts[:, :, None] + np.arange(block_days)) % n
    positions = positions.reshape(1999, -1)[:, :n]
    counts = np.array([np.bincount(row, minlength=n) for row in positions], dtype=float)
    valid = np.isfinite(losses).all(axis=1)
    assert np.array_equal(np.isfinite(losses).any(axis=1), valid)
    means = (counts @ np.nan_to_num(losses)) / (counts @ valid)[:, None]
    rmse = np.sqrt(means)
    current_skill = 1 - rmse[:, 0] / rmse[:, 2]
    variant_skill = 1 - rmse[:, 1] / rmse[:, 2]
    return {
        name: np.quantile(values, [.025, .975])
        for name, values in {
            'delta_rmse': rmse[:, 1] - rmse[:, 0],
            'current_skill': current_skill,
            'variant_skill': variant_skill,
            'delta_skill': variant_skill - current_skill,
        }.items()
    }
```

区域完整分组键为period/domain/fitting/representation/family/group/horizon_days/variant；空间键为variant/horizon_days/target/period。分别读取`paired_predictions.csv.gz`和`spatial_daily_losses.csv.gz`，按日期排序。空间时期补齐2023-01-01至2025-12-31或2026-01-01至2026-08-31。以上函数的分位数与两份`paired_*intervals.csv`按相同键及block_days对应。未针对测试结果调整阈值或删行。

## 六个条件重训的独立复核

本审查另外调用项目明确的`inputs`、`design`、`fit_increment`和`decode`，使用原档`models.joblib`内的climates，不调用`fit_climate`。两个域、1/7/30日、seasonal_anomaly、sst_heat_wind共六次训练，均使用原档源区选定超参数和原随机状态。每个本地拟合预测本地；源模型还预测目的区，共九组。预测对应2023–25全部1,096日，独立断言索引完全一致、无重复和所有预测/原档值有限。并检查每个模型200棵树的feature、threshold、children_left/right、value数组及feature-scaler的mean/scale。

| lead | source-local最大差 | destination-local最大差 | source-transfer最大差 |
|---|---:|---:|---:|
| 1日 | 0 | 0 | 3.552713678800501e-15 |
| 7日 | 1.7763568394002505e-15 | 0 | 0 |
| 30日 | 3.552713678800501e-15 | 0 | 0 |

全部树数组及feature-scaler差为0，原模型文件SHA256在执行前后相同（505b2dde81b47fabc18be6ade48950939e1900e93d7e81872e19db985483bd12）。本次各组末位差出现位置与数值组第一次诊断略不同，但幅度始终处于3.55e-15℃内；没有把“容差内一致”写成逐次float64预测字节恒同。运行22.81秒，与原诊断同一机器和依赖环境。

这支持：**恢复原档气候态/归一化状态足以恢复当前训练分支的树结构和预测**。不能唯一认定某个SST截距、某个driver或底层BLAS造成历史差异，因为本次一并恢复整个ClimateScale状态；也未解释最初为何估计出不同末位。不能据此把“重新估计所有预处理后仍有9组失败”更改为完整复现通过。

更新后矩阵保留`tree_refit_status=unexplained difference`九行，同时新增`archived_preprocessing_tree_refit_status=pass: predictions within 1e-10 and tree arrays exact`九行及原始climate来源仍未解决的说明。两种状态对应不同计算路径，互不矛盾。

## 稿件与交付范围

新§3.9/4.10/S17区分了重复、等价计算、人为扰动、原档重建和条件重训；未把新描述性区间混入原确认性检验。S18和复现README区分评分聚合、预测序列、固定超参数重训、选择重跑以及干净环境的一次有限真实数据实验。来源确认重建复用了EOF/季节及上游区域状态，目的区39阵列重建复用了区域预测，未被称为所有上游全流程再生成。JSON的VAR谱半径末位差保留，因此未声称所有文件字节相同。

另指出一处旧方法措辞：§3.5的“No SST after an individual forecast origin...”应明确为“No analysis values indexed after...”以保持与最终OISST的居中处理窗口限制一致，已通知主稿编写者。该措辞不改变数值结果。

公开包应使用极端日期表的派生清理版：`extreme_dates.csv`包含observed/current_prediction/variant_prediction，`spatial_extreme_dates.csv`包含current_prediction/variant_prediction。保留域、时间、位置、变体及delta，排除这些具体观测/预测值；完整表和数组留本地，不覆盖原证据。报告/代码/配置/校验值及aggregate scores可以保留各自来源与权限说明。此检查不是对任意后续上传文件的自动许可。

仍未解决的科学问题包括输入产品实际发行信息集、OISST逐记录接受日志、真正独立观测子集、历史气候态末位来源及跨环境敏感性。它们不会被本次独立算术核对消除。

## 所读证据快照

下表仅标识本次审阅时点；后续稿件修订可以改变稿件hash，不能将此表解释为对未来版本的自动审定。

| 文件 | SHA256 |
|---|---|
| `paper/submission/manuscript_en.template.md` | `695bbe0e6f9f65a2ff0418335d3101edc23b40a48f3fce5ad1d92586e7fa5f9e` |
| `paper/submission/supplement_en.template.md` | `f26ed248b3be42f587f958258d8ca55fd0316741fed7097aacfbcd7baad45e30` |
| `docs/audit_2026-11-06/numerics/protocol.json` | `c80a9283c5a83314125155a652b2a23ae43aab237d58b88fe4c637a34abb300d` |
| `docs/audit_2026-11-06/numerics/spatial_protocol.json` | `45d259dc70ac43fbda8d8f5da41a33a6207c8c5c5c1829dd0c0c4707a6b39a6f` |
| `docs/audit_2026-11-06/numerics/summary.json` | `929524c14621b7515546acc92aa252db5938883c49af70e8f78dd1aac3d24bd7` |
| `docs/audit_2026-11-06/numerics/scores.csv` | `b03c821ed9bd625ed24576916082a2a8399ab6a306f6ef3b3e2c5e49276ffe0f` |
| `docs/audit_2026-11-06/numerics/archive_comparison.csv` | `808bc9a91c473f37cb81aa7668421a13f8b72eadeb073874f182f8f3a0c6d417` |
| `docs/audit_2026-11-06/numerics/trace.json` | `cf7e36e5dbd60dd956b1843eea6f7e1f1a8bd4d781cdfc0333315313f59a390f` |
| `docs/audit_2026-11-06/numerics/paired_predictions.csv.gz` | `6e355f5c0ed2cc46db840f949d2086f7a8f18e41f6cb535f25baa2bba9aa21be` |
| `docs/audit_2026-11-06/numerics/paired_block_intervals.csv` | `fae611acd9f5061664c0f3bdc1d7ddb6d06679711dcc7bc2df3858226474f26b` |
| `docs/audit_2026-11-06/numerics/spatial_summary.json` | `383516bea23fc69ae949e404d980afc7a66483c14c32869e96ed3d7fae6c2e45` |
| `docs/audit_2026-11-06/numerics/spatial_scores.csv` | `9885b7fcb4368dbdac3fffbd994bcb5b7320c77c5c90a6102ee565adf44a840d` |
| `docs/audit_2026-11-06/numerics/spatial_trace.json` | `bb7c89ac188102e3b76aae84a7a373b45c9c372bb71e3b752fd0d1e1a811e571` |
| `docs/audit_2026-11-06/numerics/spatial_training_target_trace.json` | `63b5cd7606a893bf27c644e1b81f99084b750676c586a471a5ac69587f5f029c` |
| `docs/audit_2026-11-06/numerics/spatial_daily_losses.csv.gz` | `8411cac3c8ec1df12bd6620ca543f376b9fd510deb51d36bf33d75d5678c18e7` |
| `docs/audit_2026-11-06/numerics/spatial_paired_intervals.csv` | `bebd4f1910c885a42c9090acb4a1a79082352068319422cdc22a4b07634d32f5` |
| `docs/audit_2026-11-06/numerics/archive_climate_retrain_plan.json` | `e3034b6cbf52434558a6f55747c583d6d68232fcb171c805933d0e60f4f567aa` |
| `docs/audit_2026-11-06/numerics/archive_climate_retrain.csv` | `db5b790ec6604bf10d2e536b2be910de5bf82a4996ab9a66fffa082d45dd826a` |
| `docs/audit_2026-11-06/numerics/archive_climate_retrain_summary.json` | `17688e25ab827d7635935501b67807e7d576678e3439e37bea2100dd36e234b9` |
| `docs/audit_2026-11-06/reproduction/reproduction_matrix.csv` | `4ece4038f2a2c2ecc4a3356836e00b6bc25b891bb3a1757b8e27a9d21bbbf50e` |
| `docs/audit_2026-11-06/reproduction/README.md` | `0e897ac3e28af3233d11df1d2c38e8e02fe92e5bf50290a8ccfa7c29d744bdce` |
| `docs/audit_2026-11-06/reproduction/REPRODUCE.md` | `2e3cb1c02810fa548125e9aaec47d6e81a3e5dd6e91ad071d2ee49bf56dc0cdc` |

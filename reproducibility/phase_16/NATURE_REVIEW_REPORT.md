# Internal simulated reviews
Six separate agent contexts evaluated work-in-progress snapshots. They did not certify the final revision or act for a journal. Overall recommendation is to withhold the field claim. Original reports follow.


# Simulated Nature editorial assessment | Phase 16, initial evidence snapshot

Internal simulation only. I would decline external review of the empirical discovery claim on the evidence available at this checkpoint.

The strongest question is whether better reconstruction can leave ranking decisions unchanged across ocean regimes. The Gaussian replay in run.log checks a benchmark. The archived profiles document water-column structure. Neither supplies the platform-withheld forecast errors required by FREEZE.md to link those results. No independent replication rate can be inferred from the number of casts.

Before confirmatory analysis, specify the regime threshold, action prices, comparator policies, and uncertainty criterion for a sign change. Demonstrate opposite cost orderings at matched risk and power on withheld platforms, with exchange bounded independently of temperature contrast. Report inconclusive regimes. Until then, frame the work as a conditional design study and distinguish mathematical feasibility from ocean validation.


# 模拟审稿 · 物理海洋学

审阅范围为 FREEZE.md 和 rawargo.csv 的 2019–2024 年历史记录。未独立复算原始仪器数据。建议保留为探索性研究，暂缓物理机制宣称。

- 历史 context 标记下有 16 条记录，14 条有有效层，其中 13 条来自 6990659。按原表，所有分层位置都排除 4.5 °C 上限的 5 条均来自该浮标。它们能质疑固定温差上限，不能估计跨平台发生率。历史标记与冻结矩形的筛选差异需逐条说明。
- 最深有效压力从 19.4 到 81.1 dbar 不等。端点差受采样深度影响。应固定共同深度区间做敏感性分析，报告浅层缺测和密度阈值未穿越的删失。10 月及 12 月两条无有效层的记录不能充当混合季对照。
- 冻结方案尚未锁定层化分类、潮相及配对时窗。应在新验证集开放前固定这些条件，分离风暴和季节效应。仅有温盐剖面无法把局地热含量变化分解为净热通量、水平输运、夹卷和湍混合。建议在同站同步获取流速、通量、重复剖面与微结构耗散，检验热收支残差允许的交换范围是否整体跨越策略阈值。


# Simulated review — probability and stochastic processes

Scope limited to Phase 15 bounds.md and bounds.py. No blocking error found in the Gaussian reduction. At positive separation the least favourable ordinary mean is 1.1, giving (48/35)(1.1−.7)=96/175. At negative separation it is −.9, giving the same signed score. The initialization in certify uses this corrected value. The wrong-sign exponential factor 3.4 has initial log moment at most (−4×3.4+3.4²)I < 0 and fresh increment log moment −.85×3.4+.25×3.4²=0. The opposite barrier can only shorten the survival-based price calculation. Convolution indices for both exits agree with the lattice convention.

Major limitation for field transfer. A common additive offset cancels in the simultaneous difference only under identical loading. Residual serial dependence can invalidate the conditional exponential moment even with Gaussian marginals. Require a conditional innovation model or withdraw the guarantee in that setting. The ratio bounds inefficiency against a converse and does not measure the true optimality gap. This was a source review, not an independent full implementation or review of subsequent policy changes.


# Internal simulated statistical review · exploratory freeze

**Major revision.** The 2019–2024 freeze defines geography and a direction-change question. It leaves the stratification cutoff, eligible forecast pairs, action prices and tie handling underspecified for a confirmatory test. Lock them on disjoint development data. Specify how the Gaussian benchmark’s uniform error and separated power constraints will be assessed in the field. A pooled success fraction cannot establish either guarantee.

Require simultaneous uncertainty intervals on both signed cost contrasts, lying strictly on opposite sides of zero, after checking feasibility of both policies. Include abstentions in denominators and report missing verification separately with best and worst case bounds. Control multiplicity across regions and policy comparisons. For repeated platforms crossing events, tabulate independent platform and event counts and use crossed clustering only with adequate replication. One float permits descriptive trajectories, not population inference. Missing eligible pairs imply undefined validation success.


# Simulated control and information theory review

The Gaussian conditional innovation calculation supports the mixture lower bound for known common covariance and world-independent feasible actions. Use a supremum over countably many edges. Maximizing an edge rate ignores the price of reaching that edge, so tightness needs a separate argument. The closed tie benchmark needs a declaration event controlled under a tie alternative, beyond the supplement's opposite-sign case.

At first inspection refine.py compared scores with 2.90 in decide while the certificate used 2.82. This blocks attributing the improved cost to that implementation until corrected. Test three ordinary observations of 2.77, which should stop immediately under the revised rule. The revised wrong-crossing contribution is bounded by exp(-3.4 × 2.82) < 0.0001. The shared-offset rectangular cover is valid by monotonicity in both signed truth and signed offset, using reflection for negative truth. No conclusion about optimal action routing follows from improving a fixed-order stopping rule.


# Simulated review · Reproducibility

Interim snapshot only. The Phase 15 integer run and refined bound have separate outputs. The Phase 14 replay in run.log stopped at a missing Phase 7 GLORYS section. Preserve this failure and label any isolated algebra checks separately from end-to-end replication.

At inspection, refine.py printed results without testing the risk ceilings. Add assertions on integer outputs, record the maximizing grid cell, reconcile the executable decision threshold with the recursion, and retain a clean-environment rerun with dependency versions and hashes. Link each raw profile used to its QC mask and source file. The presence of rawargo.csv alone cannot establish independent validation. I inspected code and logs only.

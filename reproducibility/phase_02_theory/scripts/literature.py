"""Curated assessments keyed to the frozen API responses. Search ranks may change."""

from pathlib import Path
import csv

B = Path(__file__).resolve().parents[1]
L = B / "logs"
idx = {
    x["id"]: x
    for name in ["search", "focused"]
    for x in csv.DictReader(open(L / (name + ".csv")))
}
abstracts = {
    x["id"]
    for x in csv.DictReader(open(L / "abstract_check.csv"))
    if int(x["abstract_words"])
}
full = {
    "60.0": "arXiv v1",
    "31.3": "arXiv v3",
    "61.1": "arXiv",
    "0.0": "journal",
    "10.1": "2005 precursor",
}
notes = """31.5|Proxy reliability|有偏代理组合|最大化恢复潜在排名的概率，含 Niño 3.4 SST|代理组合满足相应稳健性条件，细节待全文|本样本误差约束能否校准|极高|改研究共同预算可行性与拒判
60.0|Errors in variables|Bregman 损失差|条件预测能力检验的精确稳健性|给定信息集代理条件无偏，预测可测|质控掩膜与产品内前视|极高|不设该无偏条件，明确投影偏差
0.3|Forecast ranking|稳健损失族|噪声代理下保持波动预测的期望排序|条件无偏代理等|有限样本换号与异质支持|高|区分均值保持和样本排序
31.3|Forecast evaluation|矩和矩比代理|用精确代理提高检验功效|代理满足所需条件矩关系|共享观测导致的偏差|高|不能推断更精确的产品
50.0|Observation error|误差订正评分|真实目标与观测评分可能错位|需要误差模型或订正条件|未知误差律下的决策|高|约束集合代替指定误差律
0.0|Score distributions|隐状态与误差条件分布|研究加性乘性误差下分数分布|给定联合概率模型|跨产品共同误差不可辨|高|比较相对损失在球交内的范围
51.0|Proper scores|严格适当评分|分布预测激励与评分|目标分布明确|目标本身不确定|中|限制到固定点预测平方损失
43.2|Measurement error|小误差展开|分布受污染的近似|小误差与光滑性|极端误差和近零差距|中|利用严格线性避免局部展开
7.0|SST triple collocation|三方差分|估计各传感器误差尺度|共址及误差不相关等|QC 共同依赖|高|另用外部限制
52.0|SST validation|卫星和浮标三方验证|处理多源温度差|需物理匹配和传感器假设|移植到本海区的误差预算|高|按时间深度匹配约束
22.2|Extended TC|与未知目标相关系数|引入额外验证指标|线性与互不相关误差|共享同化路径|高|给反例而不反演
6.0|Extended collocation|误差交叉协方差|允许特定相关误差结构|额外产品与零约束保证方程充分|本资料无已知独立块|高|只估产品差场
20.1|Spatial scale|邻域 fractions skill|评价空间可用尺度|阈值事件与尺度选择|SST 连续温度对比|中|拆开权重改变与换产品
53.0|Space-time|非可分离正定核|构造时空协方差|平稳与核条件|选择性缺测外推|中|用非负混合保证 PSD
18.0|Spatial inference|固定域渐近|部分 Matérn 参数不能分别一致估计|固定域与相应维数及核|区域稀疏和季节漂移|中|留年与留区检验
54.0|Forecast comparison|配对损失差|比较预测准确性|差序列长程方差可估|多产品联合排名|高|联合抽取全部差值
14.0|HAC|加权自协方差|半正定一致长程方差估计|弱依赖及带宽条件|短样本覆盖不足|中|比率影响函数含缺日
13.0|Block bootstrap|连续块|保留局部序列依赖|平稳弱依赖和块长条件|年际漂移|高|按日同步抽取
12.0|Stationary bootstrap|几何块长|平稳序列随机块重采样|平稳过程|季节拼接|高|三种分块并列
10.1|Model confidence set|逐步排除模型|以集合表达最优模型不确定性|有效等预测能力检验|目标产品依赖|高|同时差值区间映射到名次
61.1|Rank confidence|Tukey 同时区间|并列时的真实名次集合|机构估计量的相应分布条件|预测损失强相关|极高|保留共同重采样
62.1|FWER|逐步多重检验|利用联合结构控制家族错误率|联合近似及单调化等|探索后新增检验|高|使用较简单的单步基准
59.0|Rank acceptability|随机多准则排序|各名次可接受度|给出准则与权重分布|不代表潜在真值后验|高|限于经验重抽样分布
15.0|Partial identification|端点区间推断|区分参数和识别集覆盖|端点估计满足相应渐近条件|本题接触边界非光滑|高|先联合覆盖矩再投影
16.2|DRO|矩不确定集|稳健优化与矩约束|给定可行分布类|实际误差矩未知|中|只给条件风险上界
41.0|Ball intersection|球交及线性约束下的二次优化|几何可行集上的优化|已给出球和约束|无实际 RMS 预算|高|将平局超平面距离与可观测量联结"""
with open(B / "LITERATURE_MATRIX.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        "ID Title Authors Year DOI Journal Evidence Area Method Addresses Assumptions Open_here Overlap Candidate_delta".split()
    )
    for line in notes.splitlines():
        k, *fields = line.split("|")
        r = idx[k]
        mode = full.get(
            k,
            (
                "abstract"
                if k in abstracts or r["abstract_available"] == "True"
                else "metadata"
            ),
        )
        if k == "0.3":
            mode = "working paper abstract 0.5"
        w.writerow(
            [
                k,
                r["title"],
                r["authors"] or "Hansen; Lunde; Nason",
                {"60.0": "2023", "61.1": "2022"}.get(k, r["year"]),
                r["DOI"],
                r["journal"].replace("&amp;", "&"),
                mode,
                *fields,
            ]
        )

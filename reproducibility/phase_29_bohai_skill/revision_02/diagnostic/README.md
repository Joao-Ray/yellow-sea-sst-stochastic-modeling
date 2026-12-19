# 507、586号格点日匹配排查
安装 pandas 后执行 python check_507_586.py。脚本默认读取同目录 raw_match.csv，来源为[Phase 29 已质控匹配表](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/b21c269a6b0fdba8fdad50e4160964a2a136045c/reproducibility/phase_29_bohai_skill/raw_match.csv)。不重做原始卫星像元质量控制。
daily.csv 为62个格点日。sst 为卫星格点日均温度，oisst 为同日分析场，delta_C 为前者减后者，单位℃。monthly.csv 的 size 为当月有效日数，mean、min、max 为匹配日温差的均值与极值。early、middle、late 为1～10日、11～20日、21日至月末的有效日数，未插补缺日。月均按有效日等权，春季均值按全部有效日等权。
这些原始温差不能直接用于重算异常相关。进一步检验反号需匹配同一背景场、7天前起报异常、卫星过境与质量信息以及独立的天气和锋面资料。未据此删点或修改主检验。

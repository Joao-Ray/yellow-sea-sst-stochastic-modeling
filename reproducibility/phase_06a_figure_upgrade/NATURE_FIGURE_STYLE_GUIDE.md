# 图件制作规范

访问日期以 Phase 6A 审查日为准。Nature 官方规定印刷宽度 89 或 183 mm，最大图高 170 mm，普通文字 5–7 pt，使用易读标准字体与可编辑文字。本文 12 张图统一取 183 mm，字体为 Arial Regular/Bold，小写粗体面板字母 8 pt。坐标、图例和单位文字 5.4–7 pt。图宽和字体都按输出原始 PDF 尺寸检查。[Preparing figures](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) · [Building and exporting panels](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)

- 6 张主图和 6 张扩展数据图用于本审阅版。主图负责科学问题、几何阈值、观测证据、统计代价及区域迁移，扩展数据保留力学剖面、机制的证据边界和负面结果。Nature 典型主文可含 5–6 个中等大小的展示项，扩展数据通常至多十项。[Nature Article formatting guide](https://www.nature.com/nature/for-authors/formatting-guide)
- 色标按变量量纲。位温和 SST 用顺序 `thermal`；水深用 `deep`；速度用 `speed`；有符号异常和误差用零中心 `balance`；覆盖分数使用顺序色标。点、线型和开放／实心记号承担关键分组，以便打印和色觉障碍读者识别。[cmocean](https://matplotlib.org/cmocean/) · [Wong, 2011](https://doi.org/10.1038/nmeth.1618)
- 黄渤海地图共用 Lambert conformal 投影、同一边界与度标签。Natural Earth 1:10m 陆地、ETOPO1 抽样深度、Copernicus GLORYS 和 OSTIA 栅格各有独立来源。相同物理变量和同一对比组使用同一尺度。区域定位图使用 Equal Earth 与简化海岸。陆地和海洋缺测使用不同底色。基于真实网格的等值线只表达已注明的阈值。
- 矢量 PDF 嵌入 Arial TrueType 字体，可编辑 SVG 保留文字对象，需要本地安装 Arial。只有网格影像层按 500 dpi 在最终尺寸渲染，统计标记、坐标、地理标注、比例尺与矢量海岸分别保留。500 dpi RGB PNG 是完整预览。格点层按原栅格和掩膜显示，无额外插值填充；输出分辨率不代表更高的观测分辨率。官方主图推荐可编辑 PDF，扩展数据提交格式另见官方表，存档 SVG/PNG 同时满足本项目复用需要。[Nature figure export](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)
- 从 PDF 文本位置检查字号、字体与越界，从栅格和图面同时检查面板裁切、重叠、透明缺测、打印可读性与交叉引用。此项目的印刷尺寸检查为 PDF 物理版面与屏幕软校样，未作实体打印或 CMYK 合同样。

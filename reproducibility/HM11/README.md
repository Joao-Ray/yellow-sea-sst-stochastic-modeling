# JOUC HM11 交接

从 Phase24_JOUC_HM11.docx 继续，PDF 为保留矢量图的对应版。相对 HM10，Word 仅改 word/media/image1.png。正文图 1–5、附录 A1–A3 对应初稿 1、6、4、3、8、2、5、7。25 页，页脚仅页码，引言五段。此目录仅发布本轮重绘的 Fig. 1，其他图在稿内。

## Fig. 1b 核验
在副本内用 python map.py 重绘，需 NumPy、pandas、SciPy、Matplotlib、Pillow，优先 Arial。输出同名图和 mask_check.csv。SVG 含 651 个可编辑 cell 对象。PNG/TIFF 6002 × 3671，158 × 96.64 mm 约 965 dpi。1a 为 ETOPO1 1′ 水深的双线性展示，非新增实测分辨率。两图使用同一零高程岸线。

HM8 的 cells.csv 与 etopo_shelf.npz 对照 phase_25_sst_increment/source/results/link_grid.csv 的唯一格点摘录 archived_grid.csv。651 个 0.25° OISST 湿格中心无重复，分区规则、归档区号和格内水深中位数均无差异。0 Bohai 99、1 North 196、2 South 356。同源一致性检查，未从原始 OISST 重新判湿。陆地遮罩仅影响显示，分区保留阶梯。35.5°N 为 Fig. 3a,b GLORYS 剖面，非分区线。虚线按 HM10 图上已显示的线段恢复，原始采样端点待查。

## Fig. 3d 核验
原 Fig. 4d 现为 Fig. 3d，见 §3.3。对本地归档 sors.csv 的 551 天按密度差 [0,0.10) 和 ≥0.50 kg m⁻³ 分组，计算 abs(shallow_c − deep_c) 中位数。弱组 63 天 0.224 °C，强组 215 天 0.564 °C。弱组 51 天来自 2020，剔除后分别 12 天 1.385 °C、209 天 0.564 °C，次序反转。逐年删除见 Fig3d_check.csv。未附逐日原始记录。HM10 数字断言把新增 Fig. 3d 的 3 当成数值变化，后续应单独校验图号。

## 待续
优先找回剖面采样坐标，再核验近岸遮罩、灰度印刷和缩印字号。Fig. 2、4 尚待完整曲线与原生网格源核对后再绘，保留色标及截断说明。S-ORS 年份敏感性及缺乏同年月充分配对仍限制混合机制归因。本轮未复算全部模型，未完成独立验证或正式投稿。

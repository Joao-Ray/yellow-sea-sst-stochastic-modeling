from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml.ns import qn
cn='黄渤海海表温度异常的记忆特征及其可预报性研究'
en='Memory Characteristics and Predictability of Sea Surface Temperature Anomalies in the Yellow and Bohai Seas'
def page(d,title,sections):
 if d.paragraphs:d.add_page_break()
 for t,k in [('JOUC    /    黄渤海研究     •     导师审阅稿',10),(title,19),*sections]:
  p=d.add_paragraph();p.paragraph_format.space_after=Pt(9);p.paragraph_format.line_spacing=1.25
  r=p.add_run(t);r.font.name='Calibri';r._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Sans CJK SC');r.font.size=Pt(k);r.bold=k>11;r.font.color.rgb=RGBColor.from_string('123B58' if k>11 else '00736E' if k==10 else '233D4C')
def make(name,pages):
 d=Document();s=d.sections[0];s.page_width=Cm(21);s.page_height=Cm(29.7);s.left_margin=s.right_margin=Cm(2.3);s.top_margin=s.bottom_margin=Cm(2)
 s.footer.paragraphs[0].text='黄渤海海温研究    /    Journal of Ocean University of China     ·     研究计划'
 for x in pages:page(d,*x)
 d.save('teacher_review/'+name+'.docx')
a=cn,[(en,14),('研究问题',13),('今天某片海域偏暖，几天后还会偏暖吗？如果偏暖持续得更久，模型是否更容易预报，还是简单延续今天的异常就已足够？',11),('中文摘要草案｜研究计划',13),('拟利用1982—2025年逐日海表温度资料，分析渤海、北黄海与南黄海的海温异常持续性。按季节估算异常记忆时间，用早期资料估计的记忆特征解释后续年份1至30天的预测表现。分别评价预测与实际变化是否同步，以及相对异常持续预报能减少多少误差。结合水深、表面热通量和海冰资料检验不同解释，并利用卫星和现场资料评估适用范围。',11),('English synopsis · proposed study',13),('How long do warm and cold anomalies persist in the Yellow and Bohai Seas? We will estimate memory from daily temperature anomalies and evaluate forecasts in subsequent years. A region where anomalies last longer may be easier to forecast but harder to improve upon using a more complex model. We will compare these two outcomes across seasons and examine their associations with water depth, surface heat flux and ice exposure.',11),('关键词    海表温度异常  /  记忆时间  /  随机过程  /  可预报性',10)]
b='研究设计与请老师审定的问题',[(h,k) for h,k in [('已有依据',13),('2017—2025年各年区域次日岭回归误差均低于异常持续基准。另一项夜间卫星格点检验中，2023—2025年三个夏季树模型的30天误差均高于EOF–AR。两项任务的区域平均方式和验证资料不同，不能合并。',11),('拟检验的贡献',13),('将“海温容易预报”和“模型能胜过简单办法”分开。用训练年份估计记忆，用后续年份检验，避免用同一批数据自证。即使机器学习没有额外优势，也可回答何时简易预报已经足够。',11),('资料与检验',13),('以 NOAA OISST 为主，配合海冰、ETOPO1、再分析热通量及已有卫星观测。按季节、海区和预报时效报告误差，比较去趋势前后及剔除冰影响后的结论。暖季层结机制要有独立剖面支持。',11),('请老师优先审定',13),('① 是否以“记忆与预测增益的区别”为主线？\n② 是否采用渤海、北黄海、南黄海三分区并另做水深分组？\n③ 若层结资料不够，是否将冷水团保留在讨论部分？',11),('修改意见    __________________________________________\n\n____________________________________________________',11)]]
c='论文结构  /  Proposed outline',[(s,12) for s in ['1    引言  /  Introduction','2    资料与方法  /  Data and methods','2.1  海区、海冰与资料质量  /  Study regions and quality control','2.2  异常与记忆  /  Anomalies and persistence','2.3  滚动预测与基准  /  Hindcasts and benchmarks','3    海温变率  /  Temperature variability','4    季节记忆  /  Seasonal memory','5    预报表现  /  Forecast skill','6    物理解释及限制  /  Physical interpretation and limitations','7    结论  /  Conclusions']]+[('主图依次呈现研究区、季节差异、记忆曲线、空间分布、预测时效、记忆与技能、物理关联和外部资料。证据不足的图不进入主文。',11)]
e='研究技术路线  /  Workflow',[(s,13 if i%2==0 else 11) for i,s in enumerate(['01   长期逐日海温与质量控制','海域边界、海冰、缺失日与产品版本核查','02   分离正常季节变化和长期趋势','分别处理区域均值与每个格点，保留真实日历间隔','03   测量海温异常的持续时间','比较四季和三个海区，检查单一衰减模型是否适用','04   在后续年份检验预测','从1天到30天，同时考察误差和异常变化的同步性','05   将记忆与预测表现联系起来','检查水深、海气热交换及层结是否支持物理解释','06   多源验证与论文审定','分开报告历史回放、卫星和现场证据。完成英文稿后送导师审核。']) ]
for n,p in [('PROPOSED_TITLE_AND_ABSTRACT',[a,b]),('RESEARCH_PROPOSAL_CN',[a,b,e]),('PAPER_OUTLINE_CN_EN',[c]),('TEACHER_REVIEW_SUMMARY_CN',[a,b]),('TECHNICAL_ROUTE',[e])]:make(n,p)

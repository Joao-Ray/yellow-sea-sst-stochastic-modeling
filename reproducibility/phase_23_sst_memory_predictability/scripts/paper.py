from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
import pandas as pd
p=Path('manuscript')
captions=['Sampling grid and ETOPO1 median depth. Five cells with nonpositive depth estimates are omitted from the depth shading.','Seasonal standard deviation of detrended regional temperature anomalies. Each bar uses a regional average before calculating variability.','Basin mean anomaly correlation by starting season. The dotted line marks 1/e. Pairs can cross seasons.','First 1/e crossing at each cell for summer starting dates. Estimates use 1982–2025 daily anomalies.','Basin mean forecast error over 3,653 target days. AP carries the origin anomaly forward. AR7 uses seven daily values.','Annual Spearman correlation across 651 cells between training memory and seven-day AP correlation or EOF–AR gain relative to AP.','Correlation of the daily surface heat flux anomaly with the next one-day temperature anomaly increment during 2015–2024.','Thirty-day errors using 31 ascending and 32 descending AMSR2 dates and 123 dates per iQuam class. The two sources sample different locations and dates.']
pairs=pd.read_csv('results/paired.csv')
extra='\n## S6. Paired seven-day errors\n\nYear  /  AP RMSE (°C)  /  AR7 RMSE (°C)  /  gain (%)\n\n'+'\n\n'.join(f'{r.date}     /     {r.AP:.3f}     /     {r.AR7:.3f}     /     {r.gain:.2f}' for r in pairs.itertuples())
for name,body in [('Manuscript_JOUC',(p/'article.md').read_text()+'\n'+(p/'references.md').read_text()),('Chinese_Translation',(p/'Chinese.md').read_text()),('Supplementary_Material',(p/'supp.md').read_text()+extra)]:
 doc=Document();ch=name.startswith('Chinese');main=name.startswith('Manu')
 sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.top_margin=sec.bottom_margin=Cm(2.1);sec.left_margin=sec.right_margin=Cm(2.55)
 foot=sec.footer.paragraphs[0];foot.add_run('Phase 23    /    Research draft                                    ')
 fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');foot._p.append(fld)
 def add(s,k=0):
  a=doc.add_paragraph();a.paragraph_format.keep_with_next=bool(k);a.paragraph_format.line_spacing=2.0 if main else 1.35;a.paragraph_format.space_after=Pt(4)
  r=a.add_run(s.replace('**',''));r.font.name='Times New Roman';r._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Serif CJK SC');r.font.size=Pt({0:12,1:16,2:14,3:12}[k]);r.bold=bool(k)
  if k:r.font.color.rgb=RGBColor.from_string('123B58')
 for line in body.splitlines():
  if line.strip():add(line.lstrip('# '),len(line)-len(line.lstrip('#')))
 if main:
  for i,c in enumerate(captions,1):
   doc.add_page_break();doc.add_picture('figures/Fig%d.png'%i,width=Cm(15.8));add('Figure %d. '%i+c)
  (p/'full.md').write_text(body+'\n'+'\n'.join(f'\n\\newpage\n\n![{c}](../figures/Fig{i}.pdf)\n' for i,c in enumerate(captions,1)))
 doc.save(p/(name+'.docx'))

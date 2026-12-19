from docx import Document
from docx.shared import Pt,Mm,RGBColor
from docx.oxml import OxmlElement
from pathlib import Path
import fitz
D=Path(__file__).resolve().parent
d=Document();sec=d.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297);sec.left_margin=sec.right_margin=Mm(26);sec.top_margin=Mm(22);sec.bottom_margin=Mm(23)
p=sec.footer.paragraphs[0];p.alignment=2
r=p.add_run('SST memory and persistence skill      /      ');r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string('446576')
fld=OxmlElement('w:fldSimple');from docx.oxml.ns import qn
fld.set(qn('w:instr'),'PAGE');p._p.append(fld)
d.settings.element.append(OxmlElement('w:doNotAutoCompressPictures'))
ref=False
for t in (D/'paper.txt').read_text().splitlines():
 if not t:continue
 head=t.startswith('#');lv=len(t)-len(t.lstrip('#'));fig=t.startswith('%')
 if fig:
  i=int(t[1]);t=t[3:];p=d.add_paragraph();p.paragraph_format.page_break_before=True;p.paragraph_format.keep_with_next=True;p.paragraph_format.line_spacing=1
  p.add_run().add_picture(str(D/f'figures/Fig{i}.png'),width=Mm(158))
  ref=False
 p=d.add_paragraph(style=('Title' if lv==1 else 'Heading '+str(lv-1)) if head else 'Normal');f=p.paragraph_format
 f.line_spacing=1.18 if head else 2;f.space_after=Pt(2);f.space_before=Pt(6 if head else 0);f.widow_control=True
 if ref or fig:f.keep_together=True
 if fig:
  rr=p.add_run(f'Figure {i}.  ');rr.bold=True;rr.font.name='Times New Roman';rr.font.size=Pt(12)
 r=p.add_run(t.lstrip('#! '));r.font.name='Times New Roman';r.font.size=Pt({1:17,2:14,3:12}.get(lv,12));r.bold=head
 r.font.color.rgb=RGBColor.from_string('123B58' if head else '151E25')
 if t.startswith('# '):d.core_properties.title=r.text
 if t=='## References':ref=True
d.core_properties.author='';d.save(D.parent/'Phase26_JOUC.docx')

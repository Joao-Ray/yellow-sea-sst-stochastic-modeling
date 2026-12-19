"""Typeset the Chinese review manuscript and embed freshly rendered plots."""
import re
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
from io import BytesIO
doc=Document()
s=doc.sections[0]
s.page_width=Cm(21)
s.page_height=Cm(29.7)
s.left_margin=s.right_margin=Cm(2.25)
s.top_margin=s.bottom_margin=Cm(2)
def write(p,t,size=10.5,bold=False,c='1A2733',sans=False):
    if not t.startswith('[') and re.search(r'\[\d[0-9,]*\]',t):
        for part in re.split(r'(\[\d[0-9,]*\])',t):
            if part:
                write(p,part,size,bold,c,sans)
                if part.startswith('['):p.runs[-1].font.superscript=True
        return
    r=p.add_run(t)
    r.font.name='Liberation Serif'
    r._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Sans CJK SC' if sans else 'Noto Serif CJK SC')
    r.bold=bold
    r.font.size=Pt(size)
    r.font.color.rgb=RGBColor.from_string(c)
def para(p,space=5,line=17):
    p.paragraph_format.space_after=Pt(space)
    p.paragraph_format.line_spacing=Pt(line)
    p.paragraph_format.widow_control=True
h=s.header.paragraphs[0]
write(h,'物理海洋学      /      渤海海表温度                                     研 究 论 文      ·      内 部 审 阅 稿',8,True,'176471',True)
ft=s.footer.paragraphs[0]
ft.alignment=2
write(ft,'渤海春季海温记忆与预报技巧      /      ',8,False,'607486',True)
field=OxmlElement('w:fldSimple')
field.set(qn('w:instr'),'PAGE')
ft._p.append(field)
table=None
new=False
for line in open('manuscript.md'):
    t=line.strip()
    if not t:continue
    if t=='---':
        new=True
        continue
    if t.startswith('|'):
        if t.startswith('|---'):continue
        fields=t.strip('|').split('|')
        if table is None:
            table=doc.add_table(rows=0,cols=len(fields))
            table.autofit=False
        row=table.add_row()
        header=len(table.rows)==1
        for j,(cell,field_text) in enumerate(zip(row.cells,fields)):
            p=cell.paragraphs[0]
            p.alignment=1
            para(p,1,14)
            borders=OxmlElement("w:tcBorders")
            for name in (['top','bottom'] if header else ['bottom'] if len(table.rows)==5 else []):
                el=OxmlElement("w:"+name)
                el.set(qn("w:val"),"single")
                el.set(qn("w:sz"),"5" if header and name=="bottom" else "10")
                borders.append(el)
            cell._tc.get_or_add_tcPr().append(borders)
            write(p,field_text,9,header)
        continue
    table=None
    p=doc.add_paragraph()
    if new:p.paragraph_format.page_break_before=True
    new=False
    if t.startswith('#'):
        n=t.index(' ')
        para(p,6,[0,28,22,19][n])
        write(p,t[n+1:],[0,17,13,11][n],True,'134F61',True)
    elif t.startswith('!'):
        img=Image.open(t.split('(')[1][:-1]).convert('RGB').quantize(96)
        mem=BytesIO()
        img.save(mem,format='PNG',optimize=True)
        p.alignment=1
        p.add_run().add_picture(mem,width=Cm(15.7))
        p.paragraph_format.space_after=Pt(2)
    elif t.startswith('>'):
        para(p,7,14)
        write(p,t[2:],9,False,'354F5A',True)
    elif t.startswith('**'):
        para(p,8,17)
        _,k,text=t.split('**')
        write(p,k,10.5,True,'134F61',True)
        write(p,text)
    elif t.startswith('['):
        para(p,6,14)
        write(p,t,10)
    else:
        para(p)
        p.paragraph_format.first_line_indent=Pt(21)
        p.alignment=3
        write(p,t,10.5)
doc.save('Phase29_CN.docx')

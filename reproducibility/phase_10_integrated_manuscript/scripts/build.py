from pathlib import Path
from docx import Document
from docx.shared import Pt,Mm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import re

def escaped(s):
    s=s.replace("–","--").replace("ò",chr(92)+chr(96)+"{o}").replace("é",r"\'{e}").replace("’","'")
    symbols={'Δ':'Delta','ₜ':'_t','ᵀ':'^T','ᵢ':'_i','Σ':'Sigma','²':'^2','μ':'mu','ε':'epsilon','ρ':'rho','η':'eta','λ':'lambda','θ':'theta','α':'alpha','δ':'delta','−':'-','₂':'_2','τ':'tau','≤':'<=','≥':'>=','±':'+/-','∈':'in','∞':'infinity'}
    return ''.join({'%':r'\%','&':r'\&','_':r'\_','#':r'\#','°':r'$^\circ$','²':r'$^2$','ᵀ':r'$^T$','ᵢ':r'$_i$','ₜ':r'$_t$','₂':r'$_2$','−':r'$-$','≤':r'$\leq$','≥':r'$\geq$','±':r'$\pm$','∈':r'$\in$','∞':r'$\infty$'}.get(ch,('$\\'+symbols[ch]+'$') if ch in symbols else ch) for ch in s)

for stem in ['MANUSCRIPT','MATHEMATICAL_SUPPLEMENT']:
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Mm(210);sec.page_height=Mm(297)
    sec.left_margin=sec.right_margin=Mm(19)
    sec.top_margin=sec.bottom_margin=Mm(21)
    style=doc.styles['Normal']
    style.font.name='Cambria';style.font.size=Pt(11)
    style.paragraph_format.line_spacing=1.12
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE')
    sec.footer.paragraphs[0]._p.append(field)
    tex=[r'\documentclass[11pt,a4paper]{article}',r'\usepackage[margin=19mm]{geometry}',r'\usepackage[OT1]{fontenc}\renewcommand{\rmdefault}{cmr}\usepackage{amsmath,amssymb,graphicx}',r'\setlength{\parskip}{5pt}\setlength{\parindent}{0pt}\raggedbottom\sloppy\begin{document}']
    for line in Path(stem+'.md').read_text().splitlines():
        if not line:continue
        s=line.lstrip('# ')
        if line.startswith('#'):
            level=len(line)-len(line.lstrip('#'))
            doc.add_heading(s,level-1)
            tex.append([r'{\LARGE\bfseries ',r'\section*{',r'\subsection*{'][level-1]+escaped(s)+'}\n')
        else:
            doc.add_paragraph(line)
            tex.append(escaped(line)+'\n')
    if stem=='MANUSCRIPT':
        for i,cap in enumerate(Path('captions.txt').read_text().splitlines(),1):
            if i%2:doc.add_page_break();tex.append(r'\clearpage')
            doc.add_picture(f'figures/F{i}.png',width=Mm(171))
            doc.add_paragraph(f'Figure {i}. '+cap)
            tex.append(r'\noindent\includegraphics[width=\linewidth]{figures/F'+str(i)+r'.pdf}\par{\small\textbf{Figure '+str(i)+'.} '+escaped(cap)+r'\par}\vspace{8mm}')
    tex.append(r'\end{document}')
    Path(stem+'.tex').write_text('\n'.join(tex))
    doc.save(stem+'.docx')

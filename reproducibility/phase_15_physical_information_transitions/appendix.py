"""Convert technical notes without altering unicode inequalities."""
from pathlib import Path
import re
escape={'&':r'\&','%':r'\%','_':r'\_','#':r'\#','$':r'\$','^':r'\textasciicircum{}','{':r'\{','}':r'\}','~':r'\textasciitilde{}'}
def clean(s):
    return ''.join(escape.get(c,c) for c in s.replace('**',''))
with open('technical.tex','w') as f:
    for name in ['bounds','adaptive','physics']:
        print(r'\clearpage',file=f)
        for s in Path(name+'.md').read_text().splitlines():
            if 'Reviewer 4' in s or 'Internal' in s:break
            if s.startswith('#'):
                print(r'\section{' if s.startswith('# ') else r'\subsection{',clean(s.strip('# ')),'}',file=f)
            elif s.startswith('|'):
                print(clean(s).replace('|',r'\quad ')+r'\par',file=f)
            else:print(clean(s.strip())+r'\par',file=f)

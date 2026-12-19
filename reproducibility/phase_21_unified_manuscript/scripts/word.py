from pathlib import Path
import re,subprocess
s=Path('main.tex').read_text()
body=s.split(r'\begin{thebibliography}')[0]
body=body.replace(r'\ref{regional}','7').replace(r'\ref{simulation}','8')
for k,n in [('SST','1'),('Kaufmann','2'),('Argo','3')]:body=body.replace(r'\cite{'+k+'}','['+n+']')
body+=r'\section*{References}'+'\n'
for i,l in enumerate(re.findall(r'\\bibitem\{.*?\} (.*)',s)):
 body+=str(i+1)+'. '+l+'\n\n'
for i,c in enumerate(re.findall(r'\\caption\{(.*)',s),1):
 c=c.split(r'\label')[0][:-1]
 body+='\n\n'+r'\includegraphics[width=5.6in]{figures/Fig'+str(i)+'.png}\n\n'+r'\textbf{Figure '+str(i)+'.} '+c+'\n\n'
subprocess.run(['pandoc','-f','latex','-o','Manuscript.docx'],input=body+r'\end{document}',text=True,check=True)

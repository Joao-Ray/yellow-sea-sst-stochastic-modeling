"""Keep the original body intact, append vector plates and matching captions."""
from pathlib import Path
import os,json
import pymupdf as pdf
import matplotlib
os.chdir(Path(__file__).resolve().parent)
captions=[
('Persistent errors can couple readings across purchases.',
'a, The correlation matrix R describes the persistent factors in the one-sign Gaussian comparison. b, For distinct purchases, the correlation between standardized residuals from channels i and j is r times the corresponding entry of R. These are model assumptions. The shared-tie comparison uses a different matrix.'),
('A shared error budget tightens the upper bound on power.',
'a, One-sign bounds use Gaussian likelihood ratios. The shared-tie bound limits the smaller of the two correct-call probabilities. b, The shaded range in a shows where the joint-factor curves cross 95%. The shared-tie threshold is about 0.04590, and equality at the exact root is infeasible. Lower values alone do not establish feasibility.'),
('Certified costs rise as the residual correlation cap increases.',
'a, Upper bounds on expected cost in separated states, on a logarithmic scale. OC pairs ordinary and calibration readings. J denotes a joint purchase. Two-stage designs start with six purchases or six OC pairs. b, Dots mark the last certified grid points (step 0.001) for 5% error, 95% power and 5% abstention targets. Grey denotes a lack of certification.'),
('Probe rotation and the effect of unequal immersion depths.',
'a, One possible allocation of probes A and B over five resets. The order must be randomized and recorded before measurement. R1 calibrates the probes and R2 remains sealed for verification. b, The predicted temperature difference equals the assumed gradient times the depth mismatch. These are design calculations. No probes have been tested.'),
('A finite purchase cap further limits correct decisions.',
'a, The oracle receives the maximum count of each purchase type simultaneously and the exact joint sum mean. b, Markers identify the first integer cap from 3 to 200 at which the upper bound reaches 95%. At r = 0.05 and 0.10, it stays below 95% throughout. Crossing the target does not guarantee that an adaptive policy can attain it.'),
('Temperature and salinity can fit separately but conflict jointly.',
'a, Each cell compares cycles k and k + 1 of float 6990659 in 2024. White dots mark incompatible retention ranges despite separate fits. Rows vary the deep-bin edge and scale the tolerances of 1 °C for temperature (T) and 0.10 for practical salinity (S). b, Counts cover eligible pairs only. Pairs overlap, so the counts are descriptive.')]
for i in range(1,7):
    assert json.loads(Path(f'qa/Fig{i}.alignment.json').read_text())['verdict']=='PASS'
    assert 'verdict: PASS' in Path(f'qa/Fig{i}.audit_figure_collisions.txt').read_text()
    assert 'below minimum: 0' in Path(f'qa/Fig{i}.audit_pdf_text.txt').read_text()
doc=pdf.open('original.pdf')
toc=doc.get_toc()
doc.delete_pages(4,9)
fontdir=Path(matplotlib.get_data_path())/'fonts/ttf'
styles={s:pdf.Font(fontfile=str(fontdir/('STIXGeneral'+s+'.ttf'))) for s in ('','Bol')}
def put(p,x,y,words,pt,bold=False,col=(.09,.15,.19)):
    font=styles['Bol' if bold else '']
    tw=pdf.TextWriter(p.rect)
    tw.append((x,y),words,font=font,fontsize=pt)
    tw.write_text(p,color=col)
def caption(p,x,y,w,content):
    line=''
    for word in content.split():
        if styles[''].text_length((line+' '+word).strip(),fontsize=10.5)>w:
            put(p,x,y,line,10.5)
            y+=12.6
            line=''
        line=(line+' '+word).strip()
    put(p,x,y,line,10.5)
    return y
for k in range(3):
    p=doc.new_page(width=612,height=792)
    for slot in range(2):
        i=k*2+slot+1; title,body=captions[i-1]
        top=32+slot*358
        fig=pdf.open(f'figures/Fig{i}.pdf')
        w,h=fig[0].rect.width,fig[0].rect.height
        assert abs(w-183*72/25.4)<.01
        p.show_pdf_page(pdf.Rect((612-w)/2,top,(612+w)/2,top+h),fig,0)
        put(p,56,top+h+15,'Fig. '+str(i)+'  |  '+title,11,True)
        last=caption(p,56,top+h+30,501,body)
        assert last<top+344,(last,top)
        print(i,round(last-top,1),len(body.split()))
        toc.append([1,'Fig. '+str(i)+'  '+title,5+k,top])
    p.draw_line((56,384),(556,384),color=(.78,.82,.84),width=.52)
    put(p,303,762,str(k+5),11)
doc.set_toc(toc)
doc.set_metadata(dict(doc.metadata, title='Joint calibration dependence can make sequential ocean forecast decisions unattainable',subject='Phase 20 | Research manuscript for internal review'))
doc.save('SST-Phase20-Manuscript.pdf',deflate=True,garbage=4)
doc.close()
new=pdf.open('SST-Phase20-Manuscript.pdf')
orig=pdf.open('original.pdf')
assert len(new)==7
for n in range(4):
    assert orig[n].get_text()==new[n].get_text()
    assert orig[n].get_pixmap().samples==new[n].get_pixmap().samples
    assert len(orig[n].get_links())==len(new[n].get_links())
for n in range(4,7):
    assert not new[n].get_images()
    assert len(new[n].get_xobjects())>=2
    assert len([x for x in new[n].get_text().splitlines() if x.startswith('Fig. ')])==2
    assert min(s['size'] for b in new[n].get_text('dict')['blocks'] for l in b['lines'] for s in l['spans'])>6.7
    new[n].get_pixmap(matrix=pdf.Matrix(1.25,1.25)).save('qa/page'+str(n+1)+'.png')
plates=pdf.open()
plates.insert_pdf(new,from_page=4,to_page=6)
plates.set_toc([[1,x[1],x[2]-4,x[3]] for x in toc[-6:]])
plates.save('SST-Phase20-Figures.pdf',deflate=True,garbage=4)
tex=Path('original.tex').read_text().split(r'\begin{figure}')[0]
for i,(title,body) in enumerate(captions,1):
    if i%2==1:tex+=r'\begin{figure}[p]\centering'+'\n'
    tex+=r'\includegraphics[width=\linewidth]{figures/Fig'+str(i)+'.pdf}\n'
    tex+=r'\caption{\textbf{'+title+'} '+body.replace('%',r'\%').replace('°C',r'$^{\circ}$C')+'}\n'
    if i%2==0:tex+='\\end{figure}\n\\clearpage\n'
    else:tex+=r'\vspace{12pt}\par'+'\n'
Path('main.tex').write_text(tex+'\\end{document}\n')

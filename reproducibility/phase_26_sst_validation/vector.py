from pathlib import Path
import fitz,re,sys
D=Path(__file__).resolve().parent
d=fitz.open(sys.argv[1])
src=[];caps=[];base=len(d)-8
for j in range(8):
 p=d[base+j];imgs=p.get_image_info();assert len(imgs)==1
 r=fitz.Rect(imgs[0]['bbox']);caps.append(p.get_text())
 assert r.y1<p.search_for(f'Figure {j+1}.')[0].y0
 p.clean_contents();x=p.get_contents()[0];data,n=re.subn(rb'/\w+\s+Do\b',b'',p.read_contents());assert n==1
 d.update_stream(x,data);p.clean_contents()
 src.append(fitz.open(D/f'figures/Fig{j+1}.pdf'))
 p.show_pdf_page(r,src[-1],0,keep_proportion=False)
for p in list(d)[:base]:p.clean_contents()
d.set_toc([[1,'Regional SST memory',1],[1,'Main figures',base+1]]+[[2,'Figure '+str(i+1)+' | '+nm,base+i+1] for i,nm in enumerate(['Shelf and regions','Memory and skill','Regional contributions','Increment over history','Lead sensitivity','Depth and distance','Baseline sensitivity','Shared observations'])])
dst=D.parent/'Phase26_JOUC.pdf';d.save(dst,garbage=4,deflate=True)
d=fitz.open(dst);print('pages',len(d))
for j,p in enumerate(d):
 assert len(p.get_text())>200
 if j>=base:assert caps[j-base].strip() in p.get_text()
 print(j+1,len(p.get_text()),p.get_text().splitlines()[1][:35])
 if j==base+5:p.get_pixmap(matrix=fitz.Matrix(1,1)).save('/tmp/verified.png')

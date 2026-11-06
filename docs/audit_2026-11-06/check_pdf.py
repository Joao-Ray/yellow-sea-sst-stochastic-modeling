"""PDF page inventory and contact sheets for subsequent human/agent visual review."""
from pathlib import Path
import json, re, hashlib, subprocess
from pypdf import PdfReader
from PIL import Image, ImageOps, ImageDraw

out=Path(__file__).resolve().parent/'pdf'
review=out/'review';review.mkdir(exist_ok=True)
records=[]
for name,prefix in [('manuscript_en','main'),('supplement_en','supp')]:
    pdf=out/(name+'.pdf')
    subprocess.run(['pdftoppm','-scale-to','1000','-png',str(pdf),str(review/prefix)],check=True,capture_output=True)
    reader=PdfReader(pdf)
    texts=[p.extract_text() for p in reader.pages]
    (review/(name+'.txt')).write_text('\n\n'.join(texts))
    assert all(t.strip() for t in texts)
    assert not any('{{' in t or '\ufffd' in t for t in texts)
    images=sorted(review.glob(prefix+'-*.png'))
    assert len(images)==len(texts)
    pages=[]
    for i,t in enumerate(texts):
        pages.append({'page':i+1,'characters':len(t),'figure_captions':re.findall(r'Figure\s+S?\d+\.',t),
                      'table_captions':re.findall(r'Table\s+S?\d+\.',t),'visual_review':'pending'})
    for start in range(0,len(images),6):
        sheet=Image.new('RGB',(900,1940),'#dce1e5');draw=ImageDraw.Draw(sheet)
        for j,p in enumerate(images[start:start+6]):
            im=Image.open(p).convert('RGB');im.thumbnail((430,610))
            x=10+(j%2)*450;y=25+(j//2)*645
            sheet.paste(im,(x,y));draw.text((x,y-18),f'{name}: page {start+j+1}',fill='black')
        sheet.save(review/f'{prefix}-contact-{start//6+1:02}.jpg',quality=92)
    records.append({'name':name,'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'pages':pages})
(out/'page_checks.json').write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps([{'name':r['name'],'pages':len(r['pages'])} for r in records]))

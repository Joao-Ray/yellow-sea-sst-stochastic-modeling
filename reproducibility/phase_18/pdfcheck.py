from pathlib import Path
import pdfplumber
for src in sorted(Path('.').glob('*.pdf')):
 with pdfplumber.open(src) as pdf:
  for p in pdf.pages:
   chars=[x for x in p.chars if x['text'].strip()]
   assert chars
   clip=[x for x in chars if min(x['x0'],x['top'],p.width-x['x1'],p.height-x['bottom'])<-.3]
   print(src,p.page_number,len(chars),'clipped',len(clip),'min_size',round(min(x['size'] for x in chars if x['upright']),2))
   assert not clip

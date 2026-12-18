import pdfplumber,glob
def cross(a,b,box):
 lo,hi=0,1
 for x,y,(l,r) in zip(a,b,box):
  if x==y:
   if x<l or x>r:return False
  else:
   t,u=sorted(((l-x)/(y-x),(r-x)/(y-x)))
   lo=max(t,lo);hi=min(u,hi)
 return lo<hi
for path in sorted(glob.glob('Fig*.pdf')):
 with pdfplumber.open(path) as pdf:
  p=pdf.pages[0];hits=[];segs=[]
  for obj in p.lines+p.curves:
   if obj.get('stroke') and not obj.get('fill'):
    segs.extend(zip(obj['pts'],obj['pts'][1:]))
  for c in p.chars:
   if not c['text'].strip():continue
   bounds=[(c['x0']+.4,c['x1']-.4),(c['top']+.6,c['bottom']-.6)]
   if any(cross(a,b,bounds) for a,b in segs):hits.append((c['text'],round(c['x0']),round(c['top'])))
  print(path,len(segs),hits)

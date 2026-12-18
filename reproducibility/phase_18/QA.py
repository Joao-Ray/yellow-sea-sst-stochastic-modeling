import matplotlib
matplotlib.use('Agg')
import matplotlib.text as mt
from matplotlib.figure import Figure
import itertools,runpy
save=Figure.savefig
def qa(f,name,**kwargs):
 if name.endswith('.pdf'):
  f.canvas.draw()
  boxes=[]
  skip=set()
  for ax in f.axes:
   for axis in (ax.xaxis,ax.yaxis):
    for tick in axis.get_major_ticks()+axis.get_minor_ticks():
     l,r=sorted(axis.get_view_interval())
     if not l<=tick.get_loc()<=r:skip.update([tick.label1,tick.label2])
  for t in f.findobj(mt.Text):
   if t in skip or not t.get_visible() or not t.get_text():continue
   b=t.get_window_extent()
   if b.width<=0 or b.height<=0:continue
   assert t.get_fontsize()>=5
   if not f.bbox.contains(*b.min) or not f.bbox.contains(*b.max):print('clip',name,t.get_text())
   boxes.append((b,t.get_text()))
  for (b,s),(c,t) in itertools.combinations(boxes,2):
   if b.overlaps(c):print('overlap',name,s,t)
  print(name,len(boxes))
 return save(f,name,**kwargs)
Figure.savefig=qa
runpy.run_path('figures.py')

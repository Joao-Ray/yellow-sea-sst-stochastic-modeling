from explore import *
for N in range(23,31):
 for drop in [.2,.4,.6,.8,1,1.2]:
  l,r=2.6,3
  for _ in range(9):
   m=(l+r)/2;B=np.r_[np.full(N,m),m-drop]
   e=calc(.1,.2,0,B)[0]+calc(-.0975,.0125,0,B)[0]
   if e>.04965:l=m
   else:r=m
  p,c=calc(1.1,0,1,B)
  if p>.95024:print(N,drop,m,e,p,c,flush=True);break

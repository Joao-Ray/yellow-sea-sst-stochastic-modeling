from audit import *
for B in [2.72,2.73,2.74]:
 H={i:backwards(i/400,np.arange(16)*.0125,h=.0025,B=B,N=30)[0] for i in range(-39,41)}
 tie=max(max(H[i]+H[1-i][::-1]) for i in range(1,41))
 hit,c=backwards(1.1,[.2],True,h=.0025,B=B,N=30)
 print(B,tie,1-hit+.0001,c)

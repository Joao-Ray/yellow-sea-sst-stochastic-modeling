from audit import *
for B in [2.72,2.74,2.76,2.78]:
 H={i:backwards(i/200,np.arange(8)*.025,h=.005,B=B,N=31)[0] for i in range(-19,21)}
 tie=max(max(H[i]+H[1-i][::-1]) for i in range(1,21))
 hit,c=backwards(1.1,[.2],True,h=.005,B=B,N=31)
 print(B,tie,1-hit+.0001,c)

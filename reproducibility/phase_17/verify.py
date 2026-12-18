from audit import *
import cert
H={i:backwards(i/200,np.arange(8)*.025,h=.005,B=2.76,N=31)[0] for i in range(-19,21)}
for i in H:
 gap=np.array(cert.run(i))*1e-9-H[i]
 assert (gap>=-1e-12).all() and gap.max()<.0002
hit,c=backwards(1.1,[.2],True,h=.005,B=2.76,N=31)
miss,cost=cert.run(220,True)
assert 0<cost/2e9-c[0]<.003 and 0<miss/1e9-(1-hit[0]+.0001)<.0001
print('320 directional comparisons passed',hit,c)

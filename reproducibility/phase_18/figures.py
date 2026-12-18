import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd,json
from scipy.stats import norm
blue,red,grey='#125879','#B24A21','#52626D'
mpl.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','axes.labelcolor':'#1F3643','axes.linewidth':.7,'legend.frameon':False})
geo={}
def start(k,name,cat):
 global f,a,i
 i=k;f=plt.figure(figsize=(6.45,3.23));a=f.add_axes([.19,.22,.765,.58])
 f.text(.04,.90,f'{i:02d}    {name}',size=12,weight='bold',color=blue)
 f.text(.04,.025,cat,size=8,color=grey)
def save(x='',y=''):
 a.set_xlabel(x);a.set_ylabel(y);f.canvas.draw()
 geo[i]=list(a.get_position().bounds)
 for fmt in ['pdf','svg','png','tiff']:f.savefig(f'Fig{i}.'+fmt,dpi=300,**({'pil_kwargs':{'compression':'tiff_lzw'}} if fmt=='tiff' else {}))
 plt.close(f)
start(1,'How a deep observation carries surface information','Mechanism hypothesis   /   Fixed layers, initial surface perturbation, no forcing')
a.axis('off')
for x,y,t,col in [(.16,.83,'Vertical exchange',blue),(.16,.48,'Deep response  g',blue),(.16,.13,'Signal  gθ',blue),(.71,.83,'Shared offset  B',red),(.71,.48,'Fresh noise  ε',grey),(.71,.13,'Reading  gθ + B + ε',blue)]:
 a.text(x,y,t,ha='center',va='center',color=col,weight='bold',transform=a.transAxes)
for p,q in [((.16,.73),(.16,.58)),((.16,.38),(.16,.23)),((.29,.13),(.50,.13)),((.71,.38),(.71,.23)),((.87,.83),(.92,.13))]:
 a.annotate('',q,p,xycoords='axes fraction',arrowprops=dict(arrowstyle='->',color=grey))
save()
d=pd.read_csv('lags.csv');labs=[str(x)+' / '+str(y) for x,y in d[['A','B']].drop_duplicates().values]
start(2,'Daily temperature changes across stations','NOAA NDBC 2023   /   Pearson correlation of changes at A(t) and B(t + lag)')
for j,((aa,bb),v) in enumerate(d.groupby(['A','B'])):
 a.plot(v.lag,v.cross_change,color=[blue,red][j//3],ls=['-','--',':'][j%3],label=labs[j])
a.set_xlim(-14,26);a.set_xticks(range(-14,15,7));a.legend(loc='center right',fontsize=8)
save('Lag (days)','Cross-correlation')
start(3,'Persistence can delay or cap mean precision','Known Gaussian covariance   /   Unit marginal variance, consecutive observations')
n=np.arange(1,301);out={'n':n}
for t,r,c in [(0,0,grey),(0,.8,blue),(.1,.8,red)]:
 q=1+(n-1)*(1-r)/(1+r);s=q/(1-t+t*q);lab=f'Floor {t}, AR {r}'
 out[lab]=s;a.plot(n,s,label=lab,color=c,lw=2)
a.set_yscale('log');a.set_ylim(.7,1000);a.legend(loc='upper left',fontsize=8)
pd.DataFrame(out).to_csv('precision.csv',index=False);save('Readings','Precision (log scale)')
start(4,'Exchange sets a conditional noise ceiling','Two-layer scenario   /   Below curve, finite 95% discrimination is possible for gap one')
x=np.linspace(0,5,201);g=.25*(1-np.exp(-x));t=g**2/(4*norm.ppf(.95)**2)
a.fill_between(x,0,t,color='#C8E5E1');a.plot(x,t,color=blue);a.set_ylim(0,.008)
pd.DataFrame(dict(exchange=x,response=g,variance_limit=t)).to_csv('physical.csv',index=False)
save('Integrated exchange (dimensionless)','Offset variance')
start(5,'The best purchase changes with the budget','Exact finite library   /   A costs 2 for precision 3, B costs 3 for precision 4')
for y,c,l in [([0,0,3,4,4,7],blue,'Optimal'),([0,0,3,3,3,7],red,'Ratio first')]:
 a.step(range(6),y,where='post',label=l,color=c,lw=2,ls='-' if c==blue else '--')
a.legend();save('Available price units','Precision')
start(6,'Two declarations share the tie risk','Model certificate   /   Same action menu and error requirements throughout')
for j,(l,u) in enumerate([(23.7715,30.34434518),(23.7715,28.3384752025),(24.48,168752685865/6e9)]):
 c=blue if j==2 else grey;a.plot([l,u],[j,j],'-o',lw=2,color=c)
 for xx in [l,u]:a.text(xx,j+.15,f'{xx:.4f}',ha='center',color=c)
a.set(yticks=[0,1,2],yticklabels=['Phase 16¹','Phase 17','Phase 18'],ylim=(-.35,2.55),xlim=(23,31))
a.set_yticklabels(['Phase 16 base','Phase 17','Phase 18'])
save('Worst separated expected price')
start(7,'Persistent station contrasts in two regions','NDBC 2023   /   Atlantic above, Pacific below. Stations are reused within each region.')
v=d[d.lag==1];y=np.arange(6)[::-1]
for k,c,l in [('acf_gap',blue,'Daily gap'),('acf_gap_change',red,'Change in gap')]:a.scatter(v[k],y,color=c,label=l)
a.set(yticks=y,yticklabels=labs,xlim=(-.2,1.05),ylim=(-.6,5.6));a.axhline(2.5,color='#C6CFD5',lw=.7)
a.legend(loc='upper center',fontsize=8);save('Lag-one correlation')
start(8,'Small correlations erode the error guarantee','Gaussian simulation   /   Tie at 0.1, offset 0.2, 400,000 paths per setting')
s=pd.read_csv('stress.csv')
for j,(k,v) in enumerate(s[(s.sdU==.5)&(s.rho<=.01)].groupby('phase')):
 a.errorbar(v.rho*100,v.rate*100,200*v.mcse,label=f'Phase {k}',color=[grey,red][j],marker=['o','s'][j],capsize=3)
a.axhline(5,color=blue,ls='--');a.legend();a.set_xticks([0,.5,1]);save('Pair-difference correlation (%)','Wrong calls (%)')
json.dump(geo,open('geometry.json','w'));assert np.allclose(list(geo.values()),geo[1])

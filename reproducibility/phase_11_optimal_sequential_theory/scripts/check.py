import numpy as np, pandas as pd, scipy,sys
from scipy.special import rel_entr
print(sys.version,np.__version__,pd.__version__,scipy.__version__)
rng=np.random.default_rng(491)
errors=[]
for _ in range(400):
    n=rng.integers(2,16)
    R=rng.normal(size=(n,n))
    R=R@R.T+np.eye(n)*.1
    d=rng.normal(size=n)
    u=np.ones(n)
    v=10**rng.uniform(-4,3)
    P=np.linalg.inv(R)
    a=(u@P@d)/(1/v+u@P@u)
    errors.append(abs(d@np.linalg.solve(R+v,d)-a*a/v-(d-a)@P@(d-a)))
assert max(errors)<1e-8
print("latent completion max abs",max(errors))
f=pd.read_csv('results/frontier.csv')
print(f[['gap','shortfall']].abs().max())
e=[]
for t in f[np.isinf(f.s)&(f.B==.2)].itertuples():
    p=t.joint_price
    r=t.rho
    j=lambda z:1/(4*(1-r))+(z-.5)**2/(1+r)
    a=lambda z:(1-z)**2/2
    l,h=.5,.6
    for _ in range(65):
        m=(l+h)/2
        if j(m)/p>a(m):h=m
        else:l=m
    e.append(abs(1/max(j(m)/p,a(m))-t.total))
assert max(e)<1e-4
print('price expression max abs',max(e))
print(f.query('s==1 and B==.2 and joint_price==2.5 and rho==0').to_string(index=False))
x=np.linspace(-1,1,40)
g=1+.7*np.sin(4*x)
p=np.sqrt(2+(np.arange(40)%4==0))
r=np.max(abs(g[:,None]-g)/(p[:,None]+p))
r0=max(g/p)
print('R, R0, factor',r,r0,(r0/r)**2)
for power in [.3,.95]:
    k=rel_entr([power,1-power],[.05,.95]).sum()
    print('power, necessary cost d=.16 against 0',power,2*(.16**2+.08**2)*k/(.95*r*r*.16**2))
rows=[]
for name in pd.read_csv('results/residual.csv').rule:
    u=np.load('results/'+name+'.npz')
    for j,d in enumerate([-.4,-.16,0,.16,.4]):
        i=u['true']==j
        a=u['decision'][i]
        rows.append([name,d,len(a),np.mean((a!=0)&(a==np.sign(d))),np.mean((a!=0)&(a!=np.sign(d))),np.mean(a==0),u['paid'][i].mean()])
t=pd.DataFrame(rows,columns='rule d n right wrong abstain cost'.split())
t.to_csv('results/by_state.csv',index=False)
print(t.query("rule=='eliminate'").to_string(index=False))
from scipy.stats import norm
# Dominating Gaussian experiment under a hard cap. Include all sites at most once.
def knapsack(cap,offset):
    a=np.zeros(cap+1)
    for h,c in zip(g,2+(np.arange(40)%4==0)):
        a[c:]=np.maximum(a[c:],a[:-c]+(h-offset)**2)
    return a[-1]
for c in [0,1]:
    for budget in [64,90]:
        I=knapsack(budget,c)*.16**2/.032
        print('offset, cap, Gaussian information, power ceiling',c,budget,I,norm.cdf(np.sqrt(I)-norm.isf(.05)))
for budget in [64,90]:
    I=knapsack(budget,1)*.16**2/.032+.16**2/.25**2
    print('known Gaussian, cap, information, ceiling',budget,I,norm.cdf(np.sqrt(I)-norm.isf(.05)))
from itertools import product
def tails(c):
    j=np.flatnonzero(2+(np.arange(40)%4==0)==c)
    j=j[g[j].argsort()]
    return [(c*(l+r),tuple(j[:l])+tuple(j[len(j)-r:])) for l in range(len(j)+1) for r in range(len(j)+1-l)]
rows=[]
for cap in [2,3,10,20,40,64,90]:
    for a in [0,.032/.25**2]:
        def info(i):
            h=g[list(i)]
            return .8*(h@h-h.sum()**2/(len(i)+a)) if i else 0.
        v,idx=max((info(i+j),i+j) for (b,i),(c,j) in product(tails(2),tails(3)) if b+c<=cap)
        rows.append([cap,a,v,norm.cdf(np.sqrt(v)-norm.isf(.05)),' '.join(map(str,idx))])
q=pd.DataFrame(rows,columns='cap precision Q ceiling sites'.split())
q.to_csv('results/hardcap.csv',index=False)
print(q.iloc[:,:4].to_string(index=False))

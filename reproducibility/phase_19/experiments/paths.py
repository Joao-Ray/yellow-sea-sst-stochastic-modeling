"""Vectorized policies. All future readings generated for diagnostics only."""
import csv
import numpy as np
N=120000
def switch(y,x,oc,rng):
    s=np.array([1,-1])[:,None]
    u=48/35*(s*(y-.1)-.6)+(s*x-.6)/2
    d=np.zeros(len(y),int)
    cost=np.full(len(y),5.5)
    for k in range(66):
        if k:
            cost[d==0]+=2
            w=u+.4*(s*next(oc)-.6)
            flags=(w>=3.06)|(np.log(rng.random(u.shape)) < -2*(3.06-u)*(3.06-w)/.32)
            u=w
        else:
            flags=u>=3.06
        for i in (0,1):
            d[(d==0)&flags[i]]=s[i,0]
    return d,cost
def run(model,r,t,seed):
    rng=np.random.default_rng(seed)
    z=lambda:rng.standard_normal(N)
    y=t+(.2 if t==.1 else 0)+np.sqrt(7/12)*z()
    f=z()
    last=z()
    u=48/35*(y-.1)
    d=np.zeros(N,int)
    c=np.full(N,3.)
    score=np.zeros(N)
    total=np.zeros(N)
    for k in range(28):
        if k:
            c[d==0]+=2.5
            if model=='AR':
                last=r*last+np.sqrt(1-r*r)*z()
                a=last
            else:
                if model=='blocks' and k%5==1:
                    f=z()
                if model=='mixed':
                    last=.4*last+np.sqrt(.84)*z()
                    a=np.sqrt(r)*f+np.sqrt(1-r)*last
                else:
                    a=np.sqrt(r)*f+np.sqrt(1-r)*z()
            if k==1:
                x=t+np.sqrt(2)*a
            score+=total*a
            total+=a
            u+=(t+np.sqrt(2)*a)/2
        h=(1.5675 if k==27 else 2.7675)+.6*(48/35+k/2)
        d[(d==0)&(abs(u)>=h)]=np.sign(u[ (d==0)&(abs(u)>=h)])
    if model=='equicorr' and r==0:
        q=score*(d!=0)
        print('equicorrelation derivative of any-call probability',t,q.mean(),q.std()/np.sqrt(N))
        # separated power corner b=0 permits e=0
        oc=(t+(.1 if t==.1 else 0)+np.sqrt(2)*z() for _ in range(65))
        save('switch','all',t,*switch(y,x,oc,rng))
    save(model,r,t,d,c)
def save(model,r,t,d,c):
    p=np.mean(d!=0) if t==.1 else np.mean(d<0)
    out.writerow([model,r,t,N,p,np.sqrt(p*(1-p)/N),np.mean(d==1) if t>1 else '',np.mean(d==0),c.mean(),c.std()/np.sqrt(N)])
if __name__=='__main__':
    with open('results/paths.csv','w') as fp:
        out=csv.writer(fp)
        out.writerow('law,rho,theta,N,wrong,se,correct,abstain,cost,cost_se'.split(','))
        for model in ('equicorr','AR','blocks','mixed'):
            for r in (0,.001,.0025,.005,.01,.025,.05,.1):
                for t in (.1,1.1):
                    run(model,r,t,19001+int(10*t))

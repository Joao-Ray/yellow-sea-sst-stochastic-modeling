"""Rational Bellman lower bounds and exact feasible adaptive policy, no LP library."""
from fractions import Fraction as Q
from itertools import product
from functools import lru_cache
import csv
states=list(product([-1,0,1],[-1,1]))
price={'O':1,'C':Q(65,100),'J':Q(155,100)}
root=(Q(1,2),)*6
@lru_cache(None)
def children(w,a):
    forbits=list(product([0,1],repeat=2 if a=='J' else 1))
    def prob(t,s,bits):
        p=Q(50+40*t+8*s,100)
        r=Q(50+37*s,100)
        return (1 if a=='C' else p if bits[0] else 1-p)*(1 if a=='O' else r if bits[-1] else 1-r)
    return tuple(tuple(x*prob(t,s,b) for (t,s),x in zip(states,w)) for b in forbits)
def lower(name):
    y=list(map(Q,open('results/'+name+'.multipliers.txt')))
    assert min(y)>=0
    @lru_cache(None)
    def dp(w,plan):
        m=[sum(w[i:i+2]) for i in (0,2,4)]
        opts=[0,y[1]*m[1]+y[2]*m[2]-y[3]*m[0],y[0]*m[0]+y[1]*m[1]-y[5]*m[2]]
        if plan:
            for a in ('OCJ' if plan[0]=='*' else plan[0]):
                opts.append(price[a]*sum(w)/3+sum(dp(v,plan[1:]) for v in children(w,a)))
        return min(opts)
    plans=['****'] if name=='optimal' else product('OCJ',repeat=4)
    return min(dp(root,p) for p in plans)-sum(y[:3])/20+Q(3,10)*(y[3]+y[5])
rules={}
for path,a,_ in list(csv.reader(open('results/policy.csv')))[1:]:
    rules.setdefault(path,[]).append(a)
fork=[p for p in rules if len(rules[p])>1]
assert len(fork)==3
def evaluate(x,verify=False):
    # x contains unconditional realization flows along own actions at split nodes
    out=[Q(0)]*7
    def go(w,path,mass):
        acts=rules[path or 'root']
        flows=[mass]
        if len(acts)>1:
            v=x[fork.index(path)]
            flows=[v,mass-v]
        for a,f in zip(acts,flows):
            if verify: assert f>=0
            if a in price:
                out[6]+=f*price[a]*sum(w)/3
                for k,u in enumerate(children(w,a)):go(u,path+a+str(k),f)
            elif int(a):
                for i,(t,s) in enumerate(states):
                    out[1+t+3*(t==int(a))]+=f*w[i]
    go(root,'',Q(1))
    return out
base=evaluate([Q(0)]*3)
cols=[evaluate([Q(i==j) for i in range(3)]) for j in range(3)]
A=[[v[i]-base[i] for v in cols]+[b-base[i]] for i,b in zip([1,3,5],[Q(1,20),Q(3,10),Q(3,10)])]
for j in range(3):
    A[j]=[v/A[j][j] for v in A[j]]
    for i in range(3):
        if i!=j:A[i]=[v-A[i][j]*u for v,u in zip(A[i],A[j])]
x=[row[-1] for row in A]
out=evaluate(x,True)
assert max(out[:3])<=Q(1,20) and min(out[3],out[5])>=Q(3,10)
print('first action realization flows',dict(zip(fork,x)))
print('wrong, correct, mean price',out)
l=lower('optimal')
p=lower('precommit')
print('adaptive lower, feasible, precommit lower',l,out[6],p)
print(float(l),float(out[6]),float(p))
assert 0<=out[6]-l<Q(1,10**10) and out[6]<Q(3476,1000)<Q(3769,1000)<p

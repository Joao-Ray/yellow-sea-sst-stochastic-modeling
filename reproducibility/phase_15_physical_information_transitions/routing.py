"""Finite flow LP. HiGHS suggests both certificates. Check both over Q."""
from fractions import Fraction as Q
from itertools import product
from scipy.optimize import linprog
import csv

states = list(product((1,2),(-1,0,1),(-1,0,1)))
orders=[(0,1,2),(0,2,1),(1,2),(2,1)]
def solve(schedules, power, stop=True):
    constraints=[]; bounds=[]; eq=[]; rhs=[]
    n=1
    def new():
        nonlocal n
        n+=1
        return n-1
    for i,t in enumerate(states):
        constraints.extend([{0:-1}, {}, {}])
        bounds.extend([0,Q(1,20),-power if t[t[0]] else 0])
    def branch(I, parent, actions):
        row={parent:-1}
        eq.append(row); rhs.append(0)
        if stop or not actions:
            for d in (-1,0,1):
                v=new();row[v]=1
                for i in I:
                    t=states[i];target=t[t[0]]
                    if d:
                        constraints[3*i+(1 if d!=target else 2)][v]=1 if d!=target else -1
        for a in (actions if schedules is None else actions[:1]):
            v=new();row[v]=1
            for i in I:
                t=states[i]
                if t[t[0]]:
                    constraints[3*i][v]=1 if a else Q(1,5)
            tail=tuple(b for b in actions if b!=a and (b or not a))
            for obs in sorted({states[i][a] for i in I}):
                branch([i for i in I if states[i][a]==obs],v,tail)
    roots={}
    for order in ([(0,1,2)] if schedules is None else schedules):
        v=new();roots[v]=1
        branch(range(len(states)),v,order)
    eq.append(roots);rhs.append(1)
    def full(rows):
        return [[float(r.get(j,0)) for j in range(n)] for r in rows]
    c=[1]+[0]*(n-1)
    res=linprog(c,full(constraints),list(map(float,bounds)),full(eq),rhs,method="highs")
    if not res.success:
        raise ArithmeticError(res.message)
    def rat(a):
        return [Q(float(v)).limit_denominator(100000) for v in a]
    x=rat(res.x)
    y,z=rat(res.ineqlin.marginals),rat(res.eqlin.marginals)
    assert min(x)>=0 and max(y)<=0
    dual=[0]*n
    for r,b,d in zip(constraints+eq,bounds+rhs,y+z):
        lhs=sum(x[j]*a for j,a in r.items())
        assert lhs<=b and (lhs==b or not d)
        for j,a in r.items():
            dual[j]+=d*a
    assert all(sum(x[j]*a for j,a in r.items())==b for r,b in zip(eq,rhs))
    assert all(u<=v for u,v in zip(dual,c))
    assert x[0]==sum(a*b for a,b in zip(y+z,bounds+rhs))
    return x[0]

if __name__=='__main__':
    with open("routing.csv","w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["power","policy","exact","cost"])
        for p in (Q(4,5),Q(19,20)):
            for name,value in [
                ("deterministic_full",Q(11,5)),
                ("one_order_stop",solve([orders[0]],p)),
                ("random_full",solve([(),(0,),(1,),(2,),(0,1),(0,2),(1,2),(0,1,2)],p,False)),
                ("random_stop",solve(orders,p)),
                ("adaptive",solve(None,p)),
                ("oracle",p-Q(1,40))]:
                w.writerow([str(p),name,str(value),float(value)])

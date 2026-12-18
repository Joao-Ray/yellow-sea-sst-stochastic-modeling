"""Exact enumeration and constrained finite-horizon dynamic programming via occupancy LP."""
import itertools as it, numpy as np, pandas as pd
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from functools import lru_cache
states=np.array(list(it.product([-1,0,1],[-1,1])))
t,b=states.T
# probability of positive binary return, persistent sign shared by the four instruments
H=np.array([[.31,.17],[.31,-.17],[0,.44],[.39,0]])
p=.5+states@H.T
assert p.min()>0 and p.max()<1
def entropy(v):
    v=v[v>0]
    return -v@np.log(v)
def label(w):return w.reshape(3,2).sum(1)
@lru_cache(None)
def belief(h):
    w=np.ones(6)/6
    for a,y in h:w*=p[:,a] if y else 1-p[:,a]
    return w
def route(h,mode):
    left=sorted(set(range(4))-{a for a,y in h})
    if mode=='DP':return left
    w=belief(h); w=w/w.sum()
    def gain(a):
        if mode=='c-opt':
            Z=states-w@states
            return (w@(Z[:,0]*p[:,a]))**2/((w@p[:,a])*(1-w@p[:,a]))
        def utility(v):
            u=label(v)
            if mode=='Bayes':return max(u)
            if mode=='IG':return -u.sum()*entropy(u/u.sum())
            # target sign distance from strongest rival, future one-step posterior
            return max(0,u[0]-4*(u[1]+u[2]),u[2]-4*(u[0]+u[1]))
        return sum(utility(w*z) for z in (p[:,a],1-p[:,a]))-utility(w)
    return [max(left,key=lambda a:(round(gain(a),12),-a))]
def solve(mode,B,goal,limit=.05):
    # Each history has a reach mass in units of policy probability, independent of nature.
    I=[];J=[];V=[];rhs=[];cols=[]
    def row(value=0):rhs.append(value);return len(rhs)-1
    def add(i,j,v):I.append(i);J.append(j);V.append(v)
    def var(r,c):
        j=len(cols);cols.append(c);add(r,j,1);return j
    def visit(h,r,order=None):
        w=3*label(belief(h))
        for d in [-1,0,1]: # 0 abstains
            cols0=np.zeros(6)
            if d:
                cols0[1:4]=w;cols0[d+2]=0;cols0[4+(d>0)]=w[d+1]
            var(r,cols0)
        if len(h)>=B:return
        for a in ([order[len(h)]] if order else route(h,mode)):
            j=var(r,[w.sum()/3,0,0,0,0,0])
            for y in (0,1):
                rr=row();add(rr,j,-1);visit(h+((a,y),),rr,order)
    root=row(1)
    if mode in ['Fixed','Random','LinearC']:
        orders=list(it.permutations(range(4),B))
        if mode=='LinearC':
            # Exact subset c-optimal for mean estimation with nuisance b, working variance .25
            def criterion(o):
                M=4*H[list(o)].T@H[list(o)]
                l=np.linalg.pinv(M)[:,0]
                return l[0] if np.allclose(M@l,[1,0]) else np.inf
            v=min(map(criterion,orders))
            orders=[o for o in orders if abs(criterion(o)-v)<1e-8]
        for o in orders:
            j=var(root,np.zeros(6));rr=row();add(rr,j,-1)
            if mode=='Random':add(row(1/len(orders)),j,1)
            visit((),rr,o)
    else:visit((),root)
    A=np.array(cols).T
    eq=coo_matrix((V,(I,J)),shape=(len(rhs),len(cols))).tocsr()
    res=linprog(A[0],np.vstack([A[1:4],-A[4:]]),[limit]*3+[-goal]*2,eq,rhs,bounds=(0,None),method='highs')
    if res.status==2:return [False]+[np.nan]*8
    assert res.success and max(abs(eq@res.x-rhs))<1e-7
    c,*v=A@res.x
    assert max(v[:3])<=limit+1e-7 and min(v[3:])>=goal-1e-7
    return [True,c,max(v[:3]),min(v[3:]),*v]
if __name__=='__main__':
    rows=[]
    for B,u,m in it.product(range(1,5),[.05,.08,.1,.11,.12,.13,.14,.15,.16,.17,.18,.19,.2,.3,.4,.5,.6,.7,.8],['Random','Fixed','LinearC','c-opt','Bayes','IG','Margin','DP']):
        rows.append([B,u,m]+solve(m,B,u))
    x=pd.DataFrame(rows,columns='cap goal rule feasible cost worst_error power err_minus err_tie err_plus correct_minus correct_plus'.split())
    x['abstain']=1-x.iloc[:,7:12].sum(axis=1,min_count=5)/3
    x.to_csv('frontier.csv',index=False)
    print(x[x.cap==4].pivot(index='goal',columns='rule',values='cost'))
    for _,a in x.groupby(['cap','goal']):
        assert a.feasible.sum()==0 or a[a.rule=='DP'].cost.iloc[0]<=a.cost.min()+1e-7
    rows=[]
    for level,u,m in it.product([.01,.025,.05,.1],[.05,.08,.10,.12,.15,.2,.8],x.rule.unique()):
        rows.append([level,u,m]+solve(m,4,u,level))
    pd.DataFrame(rows,columns=['limit']+list(x.columns[1:-1])).to_csv('sensitivity.csv',index=False)

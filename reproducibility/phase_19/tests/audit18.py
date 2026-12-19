"""Independent enclosure, using Arb special functions and integer backward sums."""
import numpy as np
from functools import lru_cache
from flint import arb, ctx
ctx.prec = 112
Q = 3_000_000_000
N = 5107
grid = np.arange(-4000, 1107)
z = arb(55051)/100000
beta = arb(12)/5-4*z
r = max((1-z)**2/2, (z-arb(1)/5+beta/2)**2/2, ((1-z)**2+z**2)/5)
for k in (4634000,4632564):
    for n,a,t in [(k,z-beta,r),(5000000-k,arb(-3)/5,arb(9)/50)]:
        p,q = arb(19)/20,arb(n)/10**8
        v = (p*(p/q).log()+(1-p)*((1-p)/(1-q)).log()-2*a*a)/t
        print('split weight / 10^8', n, 'lower endpoint', v)
        assert v > arb(2448736 if k==4632564 else 2448000)/100000
assert (-arb(9409)/1000).exp()+arb(-18).exp() < arb(1)/10000

@lru_cache(None)
def mass(x, d):
    # floor of Q Phi(x/sqrt(d)). Negative arguments use exact symmetry.
    if x < 0:
        return Q-1-mass(-x,d)
    value = arb(Q)/2 * (1+(arb(x)/(2*arb(d)).sqrt()).erf())
    f = value.floor().unique_fmpz()
    if f is None:
        assert value > Q-1 and x>0
        return Q-1
    return int(f)

def table(start, end, factor, offset, d):
    return np.fromiter((mass(factor*i-offset,d) for i in range(start,end+1)),np.int64)

def bins(table):
    return np.maximum(np.diff(table)-1,0)

@lru_cache(None)
def solve(i, power):
    # P(D < j) for an integer displacement D. First j is 1-N.
    shift = 0 if power else -1
    T = table(1-N,N,2,i-240-2*shift,320000)
    jump = bins(T)[::-1].copy()
    tail = Q-1-T[N:][::-1] if power else T[:N][::-1]
    def update(v):
        return (np.convolve(jump,v,'valid') + tail*(Q if power else v[0]))//Q
    # Terminal value at the reduced barrier.
    v = ((grid>=627) if power else (grid<627)).astype(np.int64)*Q
    # Cost to go at times 0..26 uses only the high barrier.
    u = np.zeros(N,dtype=np.int64)
    history = []
    for m in range(27):
        if power:
            history.append(u)
            u = update(u)
        v = update(v)
    return history+[v]

@lru_cache(None)
def bound(i,j,power=False):
    # 14000 times initial score has mean 48*(i-j-200).
    T = table(-4000,1107,35,48*(i-j-200)+(0 if power else 35),215040000)
    row = bins(T)
    if not power:
        row[0]+=T[0]
    base = int(Q-1-T[-1]) if power else 0
    deficits = [Q-base-int(row@v)//Q for v in solve(i,power)]
    if not power:
        return deficits[0]
    cost = 6*Q + 5*sum(deficits[:-1])
    assert 28*2*Q < cost <= 168752685865
    assert deficits[-1]+Q//10000 <= 147247087
    print('miss / Q',deficits[-1]+Q//10000,'cost / (2Q)',cost)
    # A branch surviving all early looks crosses only at the terminal look.
    # Y=.7 and X1=4.6, X2..27=.6 give S+=2 at every positive look.
    from fractions import Fraction as F
    from pathlib import Path
    import importlib.util
    src = Path(__file__).resolve().parents[2]/'phase_18'/'upper.py'
    spec = importlib.util.spec_from_file_location('benchmark18',src)
    policy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(policy)
    stream = [(F(23,5),0)]+[(F(3,5),0)]*26
    assert policy.decide([F(7,10)]*3,stream)==(1,F(141,2))
    *history,v = solve(i,power)
    assert (history[1][4000] < v[4000] and all(row@history[m] <= row@history[m+1] for m in range(26)))

bound(440,80,True)
def cover(a,b,c,d):
    # 400 theta in [a,b], 400(.2-bias) in [c,d]
    w = bound(b,c)+bound(-a,80-d)
    if w <= 149409637:
        return w,1
    if b-a>1:
        m = (a+b)//2
        halves = [(a,m,c,d),(m,b,c,d)]
    else:
        assert d-c>5
        m = 5*((c+d)//10)
        halves = [(a,b,c,m),(a,b,m,d)]
    (u,s),(v,t) = map(lambda box:cover(*box),halves)
    return max(u,v),s+t
print('wrong / Q and number of covering boxes',cover(0,40,0,80))

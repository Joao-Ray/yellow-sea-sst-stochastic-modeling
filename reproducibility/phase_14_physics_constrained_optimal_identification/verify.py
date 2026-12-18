from run import gain,np
from scipy.optimize import linprog
from itertools import product
# Independent pair LP via positive/negative sign cones.
for u,c,Z,d in product([0,.12,.4,.66,.8,.99,1],[0,.6,1],[4,4.5],[0,.2,.667,2,5]):
    best=0
    for s,t in product([-1,1],repeat=2):
        # x_i=|z_i|, y_i=r_i |z_i|
        a=[s,-s,t,-t]
        res=linprog([0,-s,0,-t],A_ub=[a,[-i for i in a],[-u,1,0,0],[c*u,-1,0,0],[0,0,-u,1],[0,0,c*u,-1]],b_ub=[2*d,2*d,0,0,0,0],bounds=(0,Z))
        assert res.success
        best=max(best,-res.fun/2)
    assert abs(u*Z-best-gain(u,c,Z,d))<1e-8,(u,c,Z,d,best)
print('210 pair checks passed')
from run import pd,src,norm,binom
d=pd.read_csv(src('phase_11*/results/attain.csv')).query('alpha==.05 and tau==.5')
assert np.allclose(d.minimax_lower,23.77150871338396) and np.allclose(d.separated_upper,71.6471271411333)
assert norm.cdf((np.log(40)-57*.25)/np.sqrt(57*.5))<.025
assert binom.sf(61,100,.5)<.05/3<binom.sf(60,100,.5)
d=pd.read_csv('price.csv')
z=norm.isf
out=[]
for r,k in zip(d.r,d.k):
    i=max(k-.1,0)**2/2
    # ED price 1, OC price 2.5. At 100 attempts, all minima below are affordable.
    def best(m):
        return max((min(100-c,int(m-2.5*c))*i+.32*c,c) for c in range(min(100,int(m/2.5))+1))
    K,c=best(20)
    out.append([r,K,c,norm.cdf(np.sqrt(2*K)-z(.025)),norm.cdf(np.sqrt(2*K)-z(.05)),
        *[next(m/2 for m in range(101) if best(m/2)[0]>=(z(alpha)+z(.2))**2/2) for alpha in [.05,.025]]])
pd.DataFrame(out,columns=['r','K20','OC_count_at_K20','power_lower','power_upper','min_price_lower','min_price_upper']).to_csv('hardcap.csv',index=False)
print('Integer archive designs checked',out[0],out[-1])

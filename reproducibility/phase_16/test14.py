from gain14 import gain,np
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

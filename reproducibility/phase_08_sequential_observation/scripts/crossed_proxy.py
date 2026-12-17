"""Post-review comparison crossing reveal order and temperature admissibility."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import vstack
from shelf_analysis import bound, difference_matrix

PHASE=Path(__file__).resolve().parents[1]
OUT=PHASE/"results"


def run():
    p=pd.read_csv(PHASE/"source_data/proxy_case.csv")
    base=pd.read_csv(OUT/"shelf_edges.csv")
    seen=pd.read_csv(OUT/"proxy_acquisitions.csv")
    w=p.weight.to_numpy()
    a,b=p.EOF_AR.to_numpy(),p.ExtraTrees.to_numpy()
    q,c=2*w*(b-a),np.dot(w,a*a-b*b)
    edge=difference_matrix(base[["i","j"]].to_numpy(),len(w))
    cap=base.max_plus_point25.to_numpy()
    inequalities=vstack([edge,-edge]).tocsr()
    rhs=np.r_[cap,cap]
    data=[]
    for method in ["loss_leverage","physical_directional"]:
        order=seen[seen.method.eq(method)].sort_values("cost").cell.to_numpy()
        for n in [0,8,16,32,49,64,96]:
            lo,hi=np.full(len(q),-3.),np.full(len(q),35.)
            idx=order[:n]
            lo[idx]=hi[idx]=p.archived_OISST.iloc[idx]
            b0,b1=bound(q,c,lo,hi)
            fit=[linprog(i*q,A_ub=inequalities,b_ub=rhs,bounds=list(zip(lo,hi)),method="highs")
                 for i in [1,-1]]
            assert all(i.success for i in fit)
            g0,g1=c+fit[0].fun,c-fit[1].fun
            data.extend([dict(order=method,budget=n,admissible_set="box",lower=b0,upper=b1,width=b1-b0),
                         dict(order=method,budget=n,admissible_set="graph",lower=g0,upper=g1,width=g1-g0)])
    tab=pd.DataFrame(data)
    p49=tab.query("budget==49").pivot(index="order",columns="admissible_set",values="width")
    np.testing.assert_allclose(p49.loc[["loss_leverage","physical_directional"],["box","graph"]],
                               [[22.895,5.775],[24.091,3.430]],atol=.005)
    tab.to_csv(OUT/"proxy_crossed_assumptions.csv",index=False)
    print(p49.round(3).to_string())


if __name__=="__main__":
    run()

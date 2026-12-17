"""Equal-cost exhaustive layouts and stress tests for a synthetic shelf."""

from itertools import product
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import solve
from scipy.optimize import minimize_scalar
from scipy.stats import norm

from moments import decision_threshold

PHASE = Path(__file__).resolve().parents[1]
SPEC = json.loads((PHASE/"configs/PROTOCOL.json").read_text())["network"]
SITES = np.arange(8)*45.0
DEPTHS = ["surface", "subsurface"]
FRONT = np.exp(-((SITES-180)/65)**2)
TROUGH = np.exp(-((SITES-245)/95)**2)
LOCS = np.tile(SITES,2)
DEPTH = np.repeat([0,1],len(SITES))
# A fixed linear contrast that uses both seasonal states and has signed
# contributions from opposite sides of a stylized shelf front.
Q = np.tile(np.array([-.25,-.15,-.05,.11,.21,.27,.16,.05]), 2) * np.repeat([.39,.61],8)
DIST = np.abs(LOCS[:,None]-LOCS)
CROSS_STATE = DEPTH[:,None] != DEPTH


def law(name):
    if name == "nominal":
        scale, coherence, noise, vscale, response = 95,.35,.09,1+.15*np.tile(FRONT,2),.73
    elif name == "nonstationary":
        scale, coherence, noise, vscale, response = 150,.75,.32,1+.85*np.tile(TROUGH,2),.40
    else:
        scale, coherence, noise, vscale, response = 180,.62,.20,1+.28*np.tile(FRONT,2),.55
    K = np.exp(-DIST/scale)*np.where(CROSS_STATE,coherence,1.)*np.outer(vscale,vscale)
    signal = np.vstack((np.eye(16), np.diag(np.tile(response-.18*FRONT,2))))
    layers = np.repeat([0,1],16)
    sigma = np.where(layers==0,.14,.22)
    R = np.diag(sigma**2)+noise**2*(layers[:,None]==layers)
    cov = signal@K@signal.T+R
    return K,signal,R,cov


def ids(layout):
    return np.array([j + state*8 + 16*(depth-1)
                     for j,depth in enumerate(layout) if depth
                     for state in [0,1]])


def moment(law_set, i):
    k,h,_,matrix = law_set
    h = h[i]
    return matrix[np.ix_(i,i)], h@k@Q, Q@k@Q


def loss(g, m):
    matrix, cross, prior = m
    return float(prior - 2*g@cross + g@matrix@g)


def nominal_gain(m):
    return solve(m[0],m[1],assume_a="pos")


def robust_gain(m0,m1):
    # Maximize the dual average Bayes risk of two PSD laws. At a smooth
    # interior optimum the two residual variances agree.
    def gain(w):
        return solve(w*m0[0]+(1-w)*m1[0],w*m0[1]+(1-w)*m1[1],assume_a="pos")
    def value(w):
        g=gain(w)
        return w*loss(g,m0)+(1-w)*loss(g,m1)
    opt=minimize_scalar(lambda w:-value(w),bounds=(0,1),method="bounded",
                        options={"xatol":1e-6})
    w=max([0.,1.,opt.x],key=value)
    g=gain(w)
    gap=max(loss(g,m0),loss(g,m1))-value(w)
    if gap>1e-5:
        raise ArithmeticError(f"Uncertified minimax variance: {gap:g}")
    return g,gap


def score_layout(layout, nominal, shifted):
    i = ids(layout)
    m0,m1 = (moment(law_set,i) for law_set in [nominal,shifted])
    g0 = nominal_gain(m0)
    g1,gap = robust_gain(m0,m1)
    v0 = loss(g0,m0)
    bias_cap = [.22*abs(g.sum()) for g in [g0,g1]]
    worst = [max(loss(g,m0),loss(g,m1)) for g in [g0,g1]]
    valid_halfwidth = [decision_threshold(.05,b,v) for b,v in zip(bias_cap,worst)]
    chosen = int(valid_halfwidth[1] < valid_halfwidth[0])
    k,h,_,_=nominal
    h=h[i]
    cross=h@k
    trace=np.trace(k)-np.sum(cross*solve(m0[0],cross,assume_a="pos"))
    occupied=np.flatnonzero(layout)
    max_gap=float(np.max(np.min(abs(SITES[:,None]-SITES[occupied]),axis=1)))
    state_score=np.sum((FRONT+TROUGH)[occupied]) + .38*np.dot(TROUGH,np.asarray(layout)==2)
    return dict(layout=layout,i=i,nominal=g0,design=(g0,g1)[chosen],selected_gain=chosen,
                var=v0,worst=worst[chosen],bias=bias_cap[chosen],
                halfwidth=valid_halfwidth[chosen],gap=gap,
                trace=float(trace),spatial_gap=max_gap,state_criterion=state_score)


def simulate(law_name, rng, n):
    data_law=law(law_name)
    if law_name=="nonstationary":
        data_law=law("nonstationary")
    elif law_name in {"correlated_shift","heavy_tail","mnar"}:
        data_law=law("correlated_shift")
    else:
        data_law=law("nominal")
    k,h,r,_=data_law
    x=rng.standard_normal((n,16))@np.linalg.cholesky(k).T
    noise=rng.standard_normal((n,32))@np.linalg.cholesky(r).T
    if law_name=="heavy_tail":
        factor=np.sqrt(2/rng.chisquare(4,n))[:,None]
        x *= factor
        noise *= factor
    offset={"correlated_shift":.16,"heavy_tail":.12,"nonstationary":.22,"shared_bias":.22,"mnar":.16}.get(law_name,0)
    y=x@h.T+noise+offset
    missing=np.zeros_like(y,dtype=bool)
    if law_name=="mnar":
        # The censor sees the latent warm signal, not the retrieval itself.
        protected=FRONT[np.arange(32)%8] < .20
        missing=(x[:,np.arange(32)%16]>.55)&~protected[None,:]
        # This diagnostic deliberately scores zero filling, outside the certificate.
        y[missing]=0
    return .10-x@Q,y,missing


def run():
    nominal, shifted = law("nominal"), law("correlated_shift")
    rng=np.random.default_rng(SPEC["seed"])
    fields={name:simulate(name,rng,SPEC["paths_per_law"]) for name in SPEC["laws"]}
    outputs,layouts,counts=[],[],[]
    for budget in SPEC["budgets"]:
        feasible = [l for l in product([0,1,2],repeat=len(SITES)) if sum(l)==budget]
        records = [score_layout(l,nominal,shifted) for l in feasible]
        counts.append(dict(cost=budget,layouts=len(records),
                           maximum_variance_dual_gap=max(r["gap"] for r in records)))
        choices={
            "random":records[rng.integers(len(records))],
            "uniform":min(records,key=lambda d:(d["spatial_gap"],d["trace"])),
            "field":min(records,key=lambda d:d["trace"]),
            "directional":min(records,key=lambda d:d["var"]),
            "robust":min(records,key=lambda d:d["halfwidth"]),
            "state":max(records,key=lambda d:d["state_criterion"]),
        }
        for name,r in choices.items():
            g=r["design"] if name=="robust" else r["nominal"]
            width=r["halfwidth"] if name=="robust" else norm.ppf(.975)*np.sqrt(r["var"])
            xy=ids(r["layout"])
            prior = float(Q@nominal[0]@Q)
            # This variance ratio is not a mutual information claim in non-Gaussian laws.
            info = .5*np.log(prior/loss(g,moment(nominal,xy)))
            for i,depth in enumerate(r["layout"]):
                if depth:
                    layouts.append(dict(method=name,cost=budget,site=i,distance_km=SITES[i],
                                        depth=DEPTHS[depth-1],site_cost=depth,
                                        guaranteed_halfwidth=width,
                                        gain_law="mixture" if name=="robust" and r["selected_gain"] else "nominal"))
            for scenario,(truth,y,missing) in fields.items():
                error = .1-y[:,xy]@g-truth
                estimate=error+truth
                declare=abs(estimate)>width
                same=np.sign(estimate)==np.sign(truth)
                coverage=np.mean(abs(error)<=width)
                correct=np.mean(declare&same)
                outputs.append(dict(method=name,cost=budget,law=scenario,n=len(truth),
                                    width=2*width,coverage=coverage,correct=correct,
                                    false=np.mean(declare&~same),abstain=np.mean(~declare),
                                    missing_fraction=missing[:,xy].mean(),rmse=np.sqrt(np.mean(error**2)),
                                    nominal_log_variance_gain=info,
                                    certified_law=scenario not in {"nonstationary","mnar"} and name=="robust"))
    pd.DataFrame(outputs).to_csv(PHASE/"results/network_operating.csv",index=False)
    pd.DataFrame(layouts).to_csv(PHASE/"results/network_layouts.csv",index=False)
    pd.DataFrame(counts).to_csv(PHASE/"results/network_search.csv",index=False)
    pd.DataFrame({"site":range(len(SITES)),"distance_km":SITES,"front_index":FRONT,
                  "trough_index":TROUGH,"mixed_weight":Q[:8],"stratified_weight":Q[8:]}).to_csv(
        PHASE/"source_data/synthetic_network_geometry.csv",index=False)
    print(pd.DataFrame(counts).to_string(index=False))
    print(pd.DataFrame(outputs).query("cost==6").pivot(index="method",columns="law",values="coverage").round(4))


if __name__ == "__main__":
    run()

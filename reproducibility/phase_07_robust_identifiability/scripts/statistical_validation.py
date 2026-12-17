"""Simulations, archived extreme-event contrasts, and horizon power calculations."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr, rankdata

from moments import decision_threshold, guaranteed_correct, tie_risk

PHASE=Path(__file__).resolve().parents[1]
BASE=PHASE.parent/"phase_06_scientific_breakthrough"/"results"
SPEC=json.loads((PHASE/"configs/PROTOCOL.json").read_text())


def simulate_risk():
    spec=SPEC["shift"]["risk"]
    rng=np.random.default_rng(spec["seed"])
    n=spec["paths_per_condition"]
    draws={
        "gaussian":rng.normal(size=n),
        "t4":rng.standard_t(4,size=n)/np.sqrt(2),
        "skew":(rng.exponential(size=n)-1),
        "out_of_class":rng.normal(size=n),
    }
    alpha=SPEC["shift"]["alpha"]
    rows=[]
    for b in spec["bias_levels"]:
        for sd in spec["sd_levels"]:
            thresholds={
                "nominal_gaussian":norm.ppf(.975)*sd,
                "bias_gaussian":b+norm.ppf(.975)*sd,
                "triangle_chebyshev":b+sd/np.sqrt(alpha),
                "sharp_moment":decision_threshold(alpha,b,sd*sd),
            }
            for effect in spec["effects"]:
                for law,z in draws.items():
                    offset=2*b+.12 if law=="out_of_class" else b
                    x=effect+sd*z+(offset if effect==0 else -offset)
                    for method,t in thresholds.items():
                        declare=abs(x)>t
                        true=(x>t) if effect else np.zeros(n,dtype=bool)
                        rows.append(dict(effect=effect,bias_cap=b,sd=sd,law=law,method=method,n=n,
                                         threshold=t,false=np.mean(declare & ~true),correct=np.mean(true),
                                         abstain=np.mean(~declare),
                                         guaranteed_correct=guaranteed_correct(effect,t,b,sd*sd)))
    pd.DataFrame(rows).to_csv(PHASE/"results/decision_simulation.csv",index=False)
    pareto=[]
    b,sd,e=.10,.16,.30
    for t in np.linspace(.101,.9,141):
        for law,z in draws.items():
            if law=="out_of_class":
                continue
            obs=e+sd*z-b
            positive=obs>t
            pareto.append(dict(law=law,threshold=t,bias=b,sd=sd,effect=e,
                               worst_law_false_risk=tie_risk(t,b,sd*sd),
                               empirical_false_tie=np.mean(abs(sd*z+b)>t),
                               empirical_wrong_nonzero=np.mean(obs < -t),
                               empirical_correct=np.mean(positive),empirical_abstain=np.mean(abs(obs)<=t),
                               guaranteed_correct=guaranteed_correct(e,t,b,sd*sd)))
    pd.DataFrame(pareto).to_csv(PHASE/"results/decision_pareto.csv",index=False)


def derived_power():
    archived=5.337
    records=[]
    for n in sorted(set(range(180,4201,20)) | {365,730,1095,3650}):
        for multiplier in [1.,.75,.5,.25]:
            long_sd=archived*multiplier
            for effect in [.1,.3,.6]:
                noncentral=effect*np.sqrt(n)/long_sd
                records.append(dict(days=n,variance_scale=multiplier**2,long_run_sd=long_sd,
                                    effect=effect,power=norm.sf(1.96-noncentral)+norm.cdf(-1.96-noncentral),
                                    mde80=(norm.ppf(.975)+norm.ppf(.8))*long_sd/np.sqrt(n)))
    pd.DataFrame(records).to_csv(PHASE/"results/power_horizon.csv",index=False)


def resampling(n,block,draws,seed):
    rng=np.random.default_rng(seed)
    start=rng.integers(n,size=(draws,(n+block-1)//block))
    return ((start[:,:,None]+np.arange(block)[None,None,:])%n).reshape(draws,-1)[:,:n]


def extremes():
    s=SPEC["extremes"]
    daily=pd.read_csv(BASE/"extreme_daily.csv")
    stats=pd.read_csv(BASE/"extreme_intervals.csv")
    rows=[]
    for (year, group), data in daily.query("group in ['all','cold','warm']").groupby(["year","group"]):
        fix=data.loc[data.method.eq("fixed")].sort_values("date")
        I=resampling(len(fix),30,3999,731907)
        weights=fix.n.to_numpy()
        valid=weights>0
        count=weights[I].sum(axis=1)
        if not np.all(count):
            raise ValueError("Bootstrap has unsupported replicate")
        score_n=valid[I].sum(axis=1)
        for method in s["candidates"]:
            a=data.loc[data.method.eq(method)].sort_values("date")
            assert a.date.to_list()==fix.date.to_list() and a.n.to_list()==fix.n.to_list()
            assert np.isfinite(a.loc[valid,"score"]).all()
            more=a.covered.to_numpy()-fix.covered.to_numpy()
            scores=np.where(valid,a.score.to_numpy()-fix.score.to_numpy(),0)
            c=scores[I].sum(axis=1)/score_n
            v=more[I].sum(axis=1)/count
            p=stats.query("year==@year and group==@group and method==@method").iloc[0]
            base=stats.query("year==@year and group==@group and method=='fixed'").iloc[0]
            dlo,dhi=np.quantile(v,[.025,.975])
            slo,shi=np.quantile(c,[.025,.975])
            rows.append(dict(year=year,group=group,method=method,total_cell_days=weights.sum(),
                             contributing_days=valid.sum(),coverage=p.coverage,
                             coverage_change=more.sum()/weights.sum(),coverage_lo=dlo,coverage_hi=dhi,
                             width=p.width,width_change=p.width-base.width,
                             score=p.score,daily_score_change=np.mean(scores[valid]),
                             daily_score_lo=slo,daily_score_hi=shi,
                             weighted_miss_loss=(2. if group=="cold" else 1.)*(1-p.coverage),
                             passes_numeric_gate=bool(group=="cold" and dlo>0 and p.coverage>=.9 and shi<=0)))
    pd.DataFrame(rows).to_csv(PHASE/"results/extreme_paired_replay.csv",index=False)


def month_anomaly(z,name):
    month=z.month.dt.month
    year=z.month.dt.year
    x=z[name].to_numpy()
    return np.array([v-np.mean(x[(month==m)&(year!=y)]) for v,m,y in zip(x,month,year)])


def partial_spearman(x,y,z):
    m=np.column_stack((np.ones(len(z)),rankdata(z)))
    a,b=rankdata(x),rankdata(y)
    p=a-m@np.linalg.lstsq(m,a,rcond=None)[0]
    q=b-m@np.linalg.lstsq(m,b,rcond=None)[0]
    return np.corrcoef(p,q)[0,1]


def physics():
    z=pd.read_csv(BASE/"heat_budget.csv").query("group=='all'").copy()
    z["month"]=pd.to_datetime(z.month)
    for name in ["residual_proxy","mean_shift","mld"]:
        z[name+"_anomaly"]=month_anomaly(z,name)
    # The published same-month calculation uses the current row in the
    # climatology; retained as a separate legacy comparator.
    for name in ["residual_proxy","mean_shift"]:
        z[name+"_legacy_anomaly"]=z[name]-z.groupby(z.month.dt.month)[name].transform("mean")
    x,y = z.residual_proxy_anomaly.to_numpy(), z.mean_shift_anomaly.to_numpy()
    rows=[dict(case="raw",n=len(x),estimate=spearmanr(z.residual_proxy,z.mean_shift).statistic),
          dict(case="legacy_same_month",n=len(x),estimate=spearmanr(z.residual_proxy_legacy_anomaly,z.mean_shift_legacy_anomaly).statistic),
          dict(case="leave_year_out_climatology",n=len(x),estimate=spearmanr(x,y).statistic),
          dict(case="leave_year_out_partial_MLD",n=len(x),estimate=partial_spearman(x,y,z.mld_anomaly))]
    for year in sorted(z.month.dt.year.unique()):
        use=z.month.dt.year!=year
        # Delete one year of the already defined anomalies. Re-estimating
        # climatologies from only two partial years would leave some months undefined.
        rows.append(dict(case=f"exclude_{year}_from_association",n=int(use.sum()),estimate=spearmanr(x[use],y[use]).statistic))
    for k in range(2,len(x)-1):
        rows.append(dict(case=f"diagnostic_circular_shift_{k}",n=len(x),estimate=spearmanr(x,np.roll(y,k)).statistic))
    z.to_csv(PHASE/"source_data/physical_monthly_diagnostics.csv",index=False)
    pd.DataFrame(rows).to_csv(PHASE/"results/physics_sensitivity.csv",index=False)


if __name__=="__main__":
    simulate_risk()
    derived_power()
    extremes()
    physics()
    print("Wrote Monte Carlo decision, Pareto, horizon power, archive-extremes and physical sensitivity tables")

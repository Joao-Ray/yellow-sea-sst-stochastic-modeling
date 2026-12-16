"""Crossref title retrieval. Retain bibliographic fields only."""

from pathlib import Path
import json, requests, time, re, csv

B = Path(__file__).resolve().parents[1]
queries = """forecast ranking imperfect observations
ranking forecasts measurement error robust loss functions
forecast evaluation imperfect proxies conditional measurement error
observation uncertainty forecast verification scores rankings
model ranking reversal probability uncertainty
rank uncertainty confidence sets ranks populations
triple collocation error cross correlations extended collocation
sea surface temperature three way error analysis
Forecast score distributions with imperfect observations
strictly proper scoring rules prediction estimation
the model confidence set Hansen
comparing predictive accuracy Diebold Mariano
the stationary bootstrap Politis Romano
Jackknife bootstrap general stationary observations
positive semi definite heteroskedasticity autocorrelation covariance matrix Newey West
confidence intervals partially identified parameters
distributionally robust optimization moment uncertainty
nonseparable stationary covariance functions space time data
inconsistent estimation asymptotically equal interpolations spatial
forecast rankings observation error precipitation verification
spatial aggregation verification scale forecast skill
measurement error regression models validation
estimating errors and adjustments triple collocation wind
robust loss functions forecast ranking proxy
ranking stability uncertainty model evaluation observations
assessing the uncertainty of the ranking of models
effects observation errors verification probabilistic forecasts
multiple testing stepdown general dependence Romano Wolf
forecast comparison evaluation noisy proxy loss robustness
uncertainty quantification forecast rankings observation errors earth system
relative performance noisy ground truth prediction error
robust forecast evaluation imperfect proxies Hoga
forecast evaluation with measurement error Hoga Dimitriadis
confidence sets for ranks populations Mogstad
uncertainty in the ranking of environmental performance
robustness of forecast rankings observational uncertainty
forecast verification observation errors Ferro
rank reversal probability ranking uncertainty
The probability of ranking reversal
Stochastic multicriteria acceptability analysis rank acceptability
triple collocation sea surface temperature Gentemann
linear optimization intersection two balls trust region
forecast evaluation proxy robustness loss differential
measurement error effect ranking predictions""".splitlines()
fields = "id query number DOI title authors year journal abstract_available".split()
tmp = Path("/tmp/rankrefs")
tmp.mkdir(exist_ok=True)
with open(B / "logs/search.csv", "w") as f:
    w = csv.DictWriter(f, fields, lineterminator="\n")
    w.writeheader()
    for i, q in enumerate(queries):
        p = tmp / f"{i}.json"
        if not p.exists():
            try:
                u = requests.get(
                    "https://api.crossref.org/works",
                    params={"query.title": q, "rows": 10},
                    timeout=25,
                )
                u.raise_for_status()
                p.write_text(json.dumps(u.json()["message"]["items"]))
                time.sleep(4)
            except Exception as e:
                time.sleep(7)
                print(i, str(e)[:180], flush=True)
                continue
        for j, r in enumerate(json.loads(p.read_text())):
            w.writerow(
                dict(
                    id=f"{i}.{j}",
                    query=q,
                    number=j + 1,
                    DOI=r["DOI"],
                    title=" ".join(r.get("title", [])),
                    authors="; ".join(
                        a.get("family", "") for a in r.get("author", [])[:12]
                    ),
                    year=r.get("published", {}).get("date-parts", [[""]])[0][0],
                    journal=" ".join(r.get("container-title", [])),
                    abstract_available="abstract" in r,
                )
            )
        f.flush()
        print(i, "OK", flush=True)

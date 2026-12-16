from pathlib import Path
import time, json, requests, csv

tmp = Path("/tmp/rankrefs")
tmp.mkdir(exist_ok=True)
ids = [
    "10.1002/qj.3115",
    "10.1198/016214506000001437",
    "10.1002/2013JC009716",
    "10.1198/016214502760047113",
    "10.1080/07350015.1995.10524599",
    "10.1111/1468-0262.00395",
]
queries = [
    "Inference for ranks with applications to mobility across neighborhoods",
    "Forecast evaluation with imperfect observations and robust loss functions",
    "Robust forecast comparisons in the presence of measurement error",
    "SMAA-2 stochastic multicriteria acceptability analysis for group decision making",
    "predictive ability testing with measurement error",
    "simultaneous confidence intervals for ranks with application to the Dutch primary school end test",
    "exact and approximate stepdown methods for multiple hypothesis testing",
    "optimization over the intersection of balls",
    "Ranking probability top ranking uncertainty ranking reversal pairwise probability",
    "The effect of observation error on the assessment of forecast skill",
    "Robustness to measurement errors loss functions for point forecasts",
]
with (Path(__file__).resolve().parents[1] / "logs/focused.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("id query DOI title authors year journal abstract_available".split())
    for i, q in enumerate(ids + queries, 50):
        p = tmp / f"{i}.json"
        if not p.exists():
            try:
                url = "https://api.crossref.org/works"
                r = requests.get(
                    url + "/" + q if q in ids else url,
                    params={} if q in ids else {"query.bibliographic": q, "rows": 6},
                    timeout=30,
                )
                r.raise_for_status()
                t = r.json()["message"]
                p.write_text(json.dumps([t] if q in ids else t["items"]))
            except Exception as e:
                print(i, str(e)[:70], flush=True)
            time.sleep(5)
        if not p.exists():
            continue
        for j, r in enumerate(json.loads(p.read_text())):
            w.writerow(
                [
                    f"{i}.{j}",
                    q,
                    r["DOI"],
                    " ".join(r.get("title", [])),
                    "; ".join(a.get("family", "") for a in r.get("author", [])[:12]),
                    r.get("published", {}).get("date-parts", [[""]])[0][0],
                    " ".join(r.get("container-title", [])),
                    "abstract" in r,
                ]
            )
        f.flush()

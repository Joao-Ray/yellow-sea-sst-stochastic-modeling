"""Check data lineage, operating summaries and final PDF invariants."""
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd
import pymupdf

PHASE=Path(__file__).resolve().parents[1]
P6="d6b1608b26db8066437f5ac45bfaa3e4cfa9d28c"
EQ="d08b40d1377d9c5e6180eddcf676be59b42d45fc"
ART=PHASE.parent/"phase_08a_nature_figure"
ARCHIVE=PHASE.parent/"equal_observation_budget/results"
RESULT=PHASE/"results"


def check_sources():
    for row in json.loads((PHASE/"source_data/NOAA_INPUTS.json").read_text()):
        path=PHASE/"source_data"/row["local_file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row["sha256"]
    a=pd.read_csv(RESULT/"argo_profile_audit.csv")
    assert len(a)==24
    for row in a.itertuples():
        path=PHASE/"source_data/argo"/row.filename
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row.sha256
    assert a.loc[a.within_shelf_bounds & a.season.eq("JJA")].shallow_minus_deep_C.notna().sum()==8
    for rev in (P6,EQ):
        subprocess.run(["git","merge-base","--is-ancestor",rev,"HEAD"],cwd=PHASE,check=True)
    subprocess.run(["git","diff","--quiet",EQ,"--",str(ARCHIVE.parent)],cwd=PHASE,check=True)


def check_numbers():
    replay=pd.read_csv(ARCHIVE/"budget_curves.csv")
    x=replay.query("design=='platform' and deleted_block==-1 and mode=='box' and spend_total==49").set_index("strategy")
    np.testing.assert_allclose(x.loc[list("ABC"),"width"],[10.705,10.35,6.66],atol=.006)
    assert (x.resolved_cases==0).all()
    p=pd.read_csv(RESULT/"proxy_budget_paths.csv")
    assert p.contains_target.all() and (p.label==0).all()
    np.testing.assert_allclose(p.query("method=='physical_directional' and observations==49").width,[3.43],atol=.006)
    q=pd.read_csv(RESULT/"physical_feasibility.csv").query("season=='all' and radius=='max_plus_point25'")
    assert q.groupby("region").violating_days.sum().to_dict()=={
        "yellow_bohai":383,"kuroshio_extension":493,"central_mediterranean":296}
    sim=pd.read_csv(RESULT/"stochastic_operating.csv")
    np.testing.assert_allclose(sim.correct+sim.ever_wrong+sim.abstain,1)
    t=sim.query("policy=='physical_directional' and budget==36 and effect_stratum=='all'").set_index("law")
    np.testing.assert_allclose(t.loc["nominal",["correct","ever_wrong","abstain"]].to_numpy(dtype=float),[.474,0,.526])
    assert t.loc["shared_bias_outside","ever_wrong"]==.158


def check_publication():
    for pdf in [PHASE/"MANUSCRIPT.pdf",PHASE/"MATHEMATICAL_SUPPLEMENT.pdf",ART/"EXTENDED_DATA_ATLAS.pdf"]:
        with pymupdf.open(pdf) as d:
            pages=[x.get_text() for x in d]
            assert all(len(x)>150 and "\ufffd" not in x for x in pages),pdf
            print(pdf.name,len(pages),"pages")
    assert len(pd.read_csv(ART/"FIGURE_AUDIT.csv"))==23


if __name__=="__main__":
    check_sources()
    check_numbers()
    check_publication()
    print("Verified five NOAA and 24 Argo file digests, figure gates, exact history, and declared numbers.")

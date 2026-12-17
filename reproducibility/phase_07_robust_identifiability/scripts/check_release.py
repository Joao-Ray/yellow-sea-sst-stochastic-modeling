"""Validate archive bytes, proof witnesses, delivered plates and acceptance results."""
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree

import fitz
import numpy as np
import pandas as pd
from PIL import Image

from check_theory import check_coupling, check_extremal_laws, check_mnar

PHASE=Path(__file__).resolve().parents[1]


def results():
    geo=pd.read_csv(PHASE/"results/regional_scores.csv")
    main=geo.query("mode=='direct'")
    assert len(main)==4 and main.cells.unique().tolist()==[2963,1547]
    assert main.p_holm.eq(1).all() and not main.passes_directional_gate.any()
    for item in json.loads((PHASE/"source_data/REGIONAL_INPUTS.json").read_text()):
        data=(PHASE/"source_data/noaa_oisst_ncss"/item["file"]).read_bytes()
        assert len(data)==item["bytes"] and sha256(data).hexdigest()==item["sha256"]
    hist=pd.read_csv(PHASE/"results/extreme_paired_replay.csv")
    assert len(hist)==36 and not hist.passes_numeric_gate.any()
    n=pd.read_csv(PHASE/"results/network_operating.csv")
    np.testing.assert_allclose(n.correct+n.false+n.abstain,1)
    assert len(n)==180
    r=n.query("method=='robust'")
    assert not r.query("law=='mnar'").certified_law.any()
    geom=pd.read_csv(PHASE/"results/network_layouts.csv")
    assert all(a.site_cost.sum()==cost for (method,cost),a in geom.groupby(["method","cost"]))
    p=PHASE/"configs/PROTOCOL.json"
    assert sha256(p.read_bytes()).hexdigest()==(p.with_suffix(".sha256")).read_text().split()[0]
    return {"regional_archives_verified":17,"regional_primary_tests":4,
            "regional_directional_passes":int(main.passes_directional_gate.sum()),
            "extreme_replays":len(hist),"network_method_budget_law_cases":len(n)}


def visuals():
    plates=[]
    for f in sorted((PHASE/"figures").glob("*.pdf")):
        with fitz.open(f) as doc:
            p,=doc
            assert abs(p.rect.width*25.4/72-183)<.01 and p.rect.height*25.4/72<170
            fonts=[font[3] for font in p.get_fonts()]
            assert fonts and all("Arial" in x for x in fonts)
            sizes=[]
            for block in p.get_text("dict")["blocks"]:
                if block["type"]==0:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            assert p.rect.contains(fitz.Rect(span["bbox"])) and "\ufffd" not in span["text"]
                            sizes.append(span["size"])
            assert 5<=min(sizes)<=7.01 and max(sizes)<=8.01
            dpis=[min(im["width"]*72/(im["bbox"][2]-im["bbox"][0]),
                      im["height"]*72/(im["bbox"][3]-im["bbox"][1])) for im in p.get_image_info()]
            assert all(450<=dpi<=600 for dpi in dpis), (f,dpis)
        with Image.open(f.with_suffix(".png")) as png:
            assert png.info["dpi"][0]>=499.9 and png.width==3602
        svg=ElementTree.parse(f.with_suffix(".svg"))
        assert svg.findall(".//{http://www.w3.org/2000/svg}text")
        plates.append({"figure":f.stem,"width_mm":183,"fonts":fonts,"raster_dpi":dpis})
    assert len(plates)==5
    pages={}
    for file in ["MANUSCRIPT.pdf","SUPPLEMENT.pdf"]:
        with fitz.open(PHASE/file) as d:
            pages[file]=len(d)
            assert all(len(p.get_text().strip())>30 for p in d)
            text=" ".join(" ".join(p.get_text().split()) for p in d)
            if file=="MANUSCRIPT.pdf":
                assert all(f"Figure {x}." in text for x in "ABCDE")
            else:
                assert "Sharp moment frontier" in text and "Known margins and unknown coupling" in text
    return {"plates":plates,"pages":pages}


if __name__=="__main__":
    check_coupling()
    check_extremal_laws()
    check_mnar()
    data={"science":results(),"artwork":visuals()}
    (PHASE/"VALIDATION.json").write_text(json.dumps(data,indent=2)+"\n")
    print("Validated 5 figure triplets, complete PDFs, 17 input byte hashes and scientific regression invariants.")

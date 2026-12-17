"""Verify submission-scale outputs and write machine-readable release checks."""

import argparse
import csv
import json
from pathlib import Path
import re
import sys

from PIL import Image
import pymupdf

PHASE = Path(__file__).resolve().parents[1]
SCRIPT = PHASE.parents[1] / ".agents/skills/nature-figure/scripts"
sys.path.insert(0, str(SCRIPT))
from audit_pdf_text import audit_pdf as audit_text

CONTRACTS = {
    "Figure_1": "Shelf bathymetry, SST and flow share the study geography",
    "Figure_2": "Reference products and target errors compared on stated grid support",
    "Figure_3": "Compatibility and sign identification have distinct thresholds",
    "Figure_4": "Nighttime support and held-out compatibility restrict interpretation",
    "Figure_5": "Dependence-aware decisions trade correct calls against false calls",
    "Figure_6": "Regional score changes depend on product and transfer mode",
    "Extended_Data_1": "Seasonal spatial structure does not establish operational ranking",
    "Extended_Data_2": "Seasonal stratification and unresolved tendency are contextual",
    "Extended_Data_3": "Simulated coverage separates budget compatibility and true inclusion",
    "Extended_Data_4": "Operating power depends on persistence and sampled support",
    "Extended_Data_5": "Synthetic targeted designs lose coverage after shifts",
    "Extended_Data_6": "Cold-event coverage gains have interval width and score costs",
    "Figure_A": "Budget incompatibility and conditional power are separate tests",
    "Figure_B": "Density sections and season-adjusted residual association are complementary",
    "Figure_C": "Wrong-direction risk, refusal and planning power answer different questions",
    "Figure_D": "Equal-cost simulation exposes the decision and coverage trade-off",
    "Figure_E": "Expanded regional verification against OISST leaves rankings inconclusive",
}

CHANGES = {
    "Figure_1": "Repositioned map-label gutters and velocity key; retained local current and depth geometry",
    "Figure_2": "Aligned projected map rows and separated common and panel-specific scale bars",
    "Figure_3": "Matched interval and sensitivity plot widths and title anchors",
    "Figure_4": "Shared forest axes alignment and moved RMS budget excess label clear of marker",
    "Figure_5": "Sized three comparison panels equally and put path counts in clear title rows",
    "Figure_6": "Replaced crossing geographic callouts with keyed symbols and widened paired-effect display",
    "Extended_Data_1": "Aligned four seasonal map panels and moved coordinates into dedicated gutters",
    "Extended_Data_2": "Repeated section coordinates and moved heat-budget legends outside data",
    "Extended_Data_3": "Matched contrast-panel width and labeled inclusion geometry distinctly",
    "Extended_Data_4": "Equalized simulation-panel size and separated power curve from matrix axes",
    "Extended_Data_5": "Aligned matched process-shift panels and separated site and coverage displays",
    "Extended_Data_6": "Assigned independent letters to both year score panels and moved marker key",
    "Figure_A": "Matched diagnostic and theory-panel widths; maintained distinct units",
    "Figure_B": "Aligned section and scatter pairs; distinguished raw and season-adjusted estimands",
    "Figure_C": "Equalized three axes, exposed full risk support and moved legends below the marks",
    "Figure_D": "Aligned three fixed-cost axes and distinguished correct declarations in the title",
    "Figure_E": "Matched regional forest-panel widths and used consistent scale labels",
}


def check(baseline):
    report_path = PHASE / "FIGURE_AUDIT.csv"
    previous = {}
    if report_path.exists():
        with report_path.open() as report:
            previous = {row["figure"]: row["baseline_collisions"] for row in csv.DictReader(report)}
    rows = []
    for name, question in CONTRACTS.items():
        pdf, svg, png = [PHASE / "figures" / f"{name}.{ext}" for ext in ("pdf", "svg", "png")]
        a = json.loads((PHASE / "figure_qa" / f"{name}.alignment.json").read_text())
        b = json.loads((PHASE / "figure_qa" / f"{name}.collision.json").read_text())
        c = audit_text(pdf.read_bytes())
        with pymupdf.open(pdf) as doc:
            assert len(doc) == 1
            width_mm, height_mm = [x * 25.4 / 72 for x in (doc[0].rect.width, doc[0].rect.height)]
            assert abs(width_mm - 183) < .02 and height_mm <= 170
            for xref, _, typ, name_font, *_ in doc[0].get_fonts():
                assert "Arial" in name_font and typ == "Type0" and doc.extract_font(xref)[3], name
        with Image.open(png) as bitmap:
            assert bitmap.mode in {"RGB", "RGBA"} and all(abs(d - 500) < 1 for d in bitmap.info["dpi"])
            if bitmap.mode == "RGBA":
                assert bitmap.getchannel("A").getextrema() == (255, 255)
        assert re.search(r"<text\b", svg.read_text())
        assert a["verdict"] == b["verdict"] == "PASS" and a["summary"]["comparisons"] > 0
        assert c["auditable"] and c["below_minimum_count"] == 0
        before = previous.get(name, "")
        if baseline:
            before = json.loads((baseline / f"{name}.json").read_text())["verdict"]
        rows.append({"figure": name, "evidence_question": question, "layout_change": CHANGES[name],
                     "baseline_collisions": before, "alignment": a["verdict"], "collisions": b["verdict"],
                     "min_text_pt": c["minimum_found_pt"], "width_mm": round(width_mm, 1),
                     "height_mm": round(height_mm, 1), "png_dpi": 500})
    with report_path.open("w", newline="") as report:
        writer = csv.DictWriter(report, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified {len(rows)} source-linked PDF/SVG/PNG triplets and all alignment, artwork and text gates")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="optional original-plate collision audit folder")
    check(parser.parse_args().baseline)

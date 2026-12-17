"""Check copied data, displayed scientific invariants and printable file properties."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from xml.etree import ElementTree

import fitz
import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import norm

PHASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PHASE.parents[1]))
from src.statistics.partial_identification import lens, tie_radius
from prepare_data import DATA


def scientific_checks():
    z = pd.read_csv(DATA / "anchor_holdouts.csv")
    original = z.iloc[0]
    np.testing.assert_allclose(z.R - z.rO - z.rA, z.excess, atol=1e-12)
    assert original["fold"] == "original" and z.excess.gt(0).sum() == 1
    assert round(original.excess, 3) == .665 and original.hold_days == 167
    g = pd.read_csv(DATA / "anchor_gates.csv").pivot(index=["km", "h"], columns="split")
    assert len(g) == 9 and (g["R"]["hold"] > g["upperO"]["cal"] + g["upperA"]["cal"]).all()
    with np.load(DATA / "night_support.npz", allow_pickle=False) as n:
        mask = n["0_value"]
        assert np.isfinite(mask).sum() == 651 and (mask == 0).sum() == 288

    e = pd.read_csv(DATA / "empirical_diagram.csv").query("region == 'Yellow–Bohai'")
    for row in e.itertuples():
        np.testing.assert_allclose(tie_radius(row.D0, row.D1, row.G, row.R), row.r_tie)
        lo, hi = lens(row.D0, row.D1, row.G, row.R, row.assumed, row.assumed)
        np.testing.assert_allclose([lo, hi], [row.sample_lo, row.sample_hi])
        assert row.outer_lo <= lo <= hi <= row.outer_hi
    summer = e.set_index("group").loc["JJA"]
    assert summer.sample_hi < 0 < summer.outer_hi
    # O=A_sst=0, forecasts +1 and -1, G=2. The observed score is zero.
    np.testing.assert_allclose(lens(0, 0, 2, 0, .25, .25), [-1, 1])
    assert min(max(p, 1-p) for p in np.linspace(0, 1, 101)) == .5
    independent = np.array([-.5, -.5]), np.array([.5, .5])
    assert sum(independent[0]) == -1 and sum(independent[1]) == 1
    coupled = np.linspace(-1, 1, 21)
    np.testing.assert_array_equal((coupled + -coupled) / 2, 0)

    swap = pd.read_csv(DATA / "paired_product.csv")
    np.testing.assert_allclose(swap.ostia - swap.oisst, swap.ostia_minus_oisst, atol=2e-10)
    med = swap.query("region == 'Mediterranean' and mode == 'scaled' and block_days == 60").iloc[0]
    assert med.oisst_lo < 0 < med.oisst_hi and med.ostia_lo < 0 < med.ostia_hi and med.paired_hi < 0
    risk = pd.read_csv(DATA / "calibrated_risk.csv")
    np.testing.assert_allclose(risk.wrong + risk.correct + risk.abstain, 1)
    assert risk.query("true_contrast == 0 and scenario != 'in-model'").wrong_lo.gt(.05).all()
    power = pd.read_csv(DATA / "power.csv").query("calendar_sd == 5.337 and days == 1095 and D == .10").iloc[0]
    p = .1 * np.sqrt(1095) / 5.337
    np.testing.assert_allclose(power.power, norm.sf(1.96-p)+norm.cdf(-1.96-p))

    ext = pd.read_csv(DATA / "extreme_intervals.csv")
    daily = pd.read_csv(DATA / "extreme_daily.csv").groupby(["year","method","group"])[["n","covered"]].sum()
    d = ext.merge(daily, left_on=["year","method","group"], right_index=True, validate="1:1")
    np.testing.assert_array_equal(d.cell_days, d.n)
    np.testing.assert_allclose(d.coverage, d.covered / d.n)
    a = ext.query("year == 2025 and group == 'cold'").set_index("method")
    assert a.loc["block14max", "coverage"] > a.loc["fixed", "coverage"]
    assert a.loc["block14max", "score"] > a.loc["fixed", "score"]
    section = pd.read_csv(DATA / "glorys_section.csv")
    assert section.lon.nunique() == 67 and section.depth_m.nunique() == 22
    assert section.groupby("month").potential_temp_deg_c.count().tolist() == [1213, 1213]
    q = section.loc[np.isclose(section.lon, 123)].pivot(index="month", columns="depth_m",
                                                         values="potential_temp_deg_c")
    contrast = q.iloc[:,0] - q.iloc[:,q.columns.get_indexer([29.44], method="nearest")[0]]
    np.testing.assert_allclose(contrast, [.00878933, 13.50187653], atol=2e-6)
    argo = pd.read_csv(DATA / "argo_context.csv")
    assert len(argo) == 24 and argo.plotted.sum() == 17 and argo.sha256.eq(argo.original_sha256).all()
    assert argo.assimilation_exclusion.eq("unknown").all()
    return {
        "joint_holdout_excess_deg_c": float(original.excess),
        "matched_mediterranean_change_deg_c_squared": float(med.ostia_minus_oisst),
        "phase_6a_argo_objects_hash_matched": len(argo),
        "phase_6a_argo_map_positions": int(argo.plotted.sum()),
        "glorys_valid_temperature_cells_per_month": 1213,
        "glorys_surface_minus_29m_deg_c_at_123e": contrast.round(6).to_dict(),
    }


def print_checks(figures):
    ns = {"svg": "http://www.w3.org/2000/svg"}
    items = sorted(figures.glob("*.pdf"))
    assert len(items) == 12
    result = []
    for p in items:
        with fitz.open(p) as doc:
            page, = doc
            w, h = (dimension*25.4/72 for dimension in (page.rect.width, page.rect.height))
            assert abs(w - 183) < .01 and h <= 170
            fonts = [font[3] for font in page.get_fonts()]
            assert fonts and all("Arial" in name for name in fonts), (p, fonts)
            assert all(doc.extract_font(font[0])[3] for font in page.get_fonts())
            spans = [span for b in page.get_text("dict")["blocks"] if b["type"] == 0
                     for row in b["lines"] for span in row["spans"]]
            sizes = [round(s["size"], 2) for s in spans]
            assert min(sizes) >= 5 and max(sizes) <= 8.01
            labels = [s["text"] for s in spans if np.isclose(s["size"], 8, atol=.05)]
            labels.sort()
            assert labels == [chr(97+i) for i in range(len(labels))], (p, labels)
            assert labels and all("Bold" in s["font"] for s in spans if s["size"] > 7.05)
            for s in spans:
                assert "\ufffd" not in s["text"]
                box = fitz.Rect(s["bbox"])
                assert page.rect.contains(box), (p, s["text"], box)
            info = page.get_image_info()
            dpis = [min(img["width"]*72/(img["bbox"][2]-img["bbox"][0]),
                        img["height"]*72/(img["bbox"][3]-img["bbox"][1])) for img in info]
            assert all(450 <= dpi <= 600 for dpi in dpis), (p, dpis)
        with Image.open(p.with_suffix(".png")) as image:
            assert image.info.get("dpi", (0, 0))[0] >= 499.9
            assert abs(image.width - round(183/25.4*500)) <= 1
            assert image.mode in {"RGB", "RGBA"}
            assert image.mode == "RGB" or image.getchannel("A").getextrema() == (255, 255)
        svg = ElementTree.parse(p.with_suffix(".svg"))
        assert svg.findall(".//svg:text", ns)
        result.append(dict(item=p.stem,width_mm=round(w,2),height_mm=round(h,2),
                           min_text_pt=min(sizes),max_text_pt=max(sizes),editable_svg_text=True,
                           panel_labels=labels,pdf_embedded_fonts=fonts,
                           min_raster_dpi=round(min(dpis),1) if dpis else None))
    return result


def manuscript_checks(output):
    report = {}
    for filename in ["MANUSCRIPT.pdf", "SUPPLEMENT.pdf"]:
        with fitz.open(output / filename) as doc:
            text = " ".join(" ".join(p.get_text().split()) for p in doc)
            assert "\ufffd" not in text
            for p in doc:
                assert len(p.get_text().strip()) > 25, (filename, p.number)
            if filename == "MANUSCRIPT.pdf":
                for i in range(1, 7):
                    assert f"Figure {i}." in text and f"Extended Data Fig. {i}." in text
                assert "0.665" in text and "13.50" in text
            else:
                assert "two-state risk bound" in text
            report[filename] = {"pages": len(doc), "searchable_text": True}
    return report


def file_hashes():
    with (DATA / "SHA256SUMS").open("w") as output:
        for p in sorted(DATA.iterdir()):
            if p.name != "SHA256SUMS" and p.is_file():
                print(sha256(p.read_bytes()).hexdigest(), " " + p.name, file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", default=PHASE/"figures", type=Path)
    parser.add_argument("--output", default=PHASE, type=Path)
    parser.add_argument("--skip-manuscript", action="store_true")
    args = parser.parse_args()
    result = {"science": scientific_checks(), "artwork": print_checks(args.figures)}
    if not args.skip_manuscript:
        result["manuscript"] = manuscript_checks(args.output)
    file_hashes()
    (args.output / "VALIDATION.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"Verified {len(result['artwork'])} figure triplets and displayed scientific invariants.")

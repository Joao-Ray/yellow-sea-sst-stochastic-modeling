"""Audit export structure and create print-size review previews outside the release."""
import argparse
import json
import os
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import pymupdf as fitz
from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parents[1]
BASE = HERE.parent / "phase_10_integrated_manuscript"


def thumbnail(page, width):
    factor = width / page.rect.width
    pix = page.get_pixmap(matrix=fitz.Matrix(factor, factor), alpha=False)
    return Image.frombytes("RGB", (pix.width,pix.height),pix.samples)


def contact(pdf, target, key):
    for start in range(0,len(pdf),4):
        subset = [thumbnail(pdf[i],330) for i in range(start,min(start+4,len(pdf)))]
        slot = max(i.height for i in subset)+21
        sheet = Image.new("RGB",(684,2*slot+8),"#e6ebec")
        draw=ImageDraw.Draw(sheet)
        for j,img in enumerate(subset):
            x=8+338*(j%2)
            y=8+slot*(j//2)
            draw.text((x,y),f"Page {start+j+1}",fill="#17222b")
            sheet.paste(img,(x,y+17))
        sheet.save(target / f"{key}_{start//4+1}.jpg",quality=89)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("preview",type=Path)
    p.add_argument("--docx-review-pdf",type=Path)
    a=p.parse_args()
    a.preview.mkdir(parents=True,exist_ok=True)
    path=os.environ.get("NATURE_FIGURE_SCRIPTS")
    if path:
        sys.path.insert(0,path)
        from audit_figure_collisions import audit_pdf as collisions
        from audit_pdf_text import audit_pdf as font_minimum
    panels=[9,12,12,16,6,6,16,9]
    review=[]
    for i,count in enumerate(panels,1):
        stem=HERE/"figures"/f"F{i}"
        pdf=fitz.open(stem.with_suffix(".pdf"))
        assert len(pdf)==1
        pg=pdf[0]
        width=pg.rect.width * 25.4/72
        assert abs(width-183)<.003
        spans=[s for b in pg.get_text("dict")["blocks"] if "lines" in b
               for ln in b["lines"] for s in ln["spans"] if s["text"].strip()]
        assert min(s["size"] for s in spans) >= 4.99
        assert all(s["text"].strip()!="�" for s in spans)
        svg=ET.parse(stem.with_suffix(".svg"))
        assert len(svg.findall(".//{http://www.w3.org/2000/svg}text"))>=count
        with Image.open(stem.with_suffix(".png")) as png:
            assert all(abs(v-600)<.2 for v in png.info["dpi"])
            assert abs(png.width-183*600/25.4)<2
            sizes=png.size
        im=thumbnail(pg,720)
        im.save(a.preview/f"F{i}_183mm.jpg",quality=89)
        ImageOps.grayscale(im).save(a.preview/f"F{i}_gray.jpg",quality=87)
        thumbnail(pg,350).save(a.preview/f"F{i}_89mm.jpg",quality=85)
        info={"figure":i,"panels":count,"width_mm":round(width,3),"height_mm":round(pg.rect.height*25.4/72,3),
              "png_px":sizes,"min_text_pt":round(min(s["size"] for s in spans),2),
              "typefaces":sorted(set(s["font"] for s in spans))}
        if path:
            collision_report=collisions(stem.with_suffix(".pdf"))
            scan=font_minimum(stem.with_suffix(".pdf").read_bytes())
            info["collision_summary"]=collision_report["summary"]
            info["font_audit"]=scan
            (HERE/"logs"/f"collisions_F{i}.json").write_text(
                json.dumps(collision_report,ensure_ascii=False,indent=2,default=str)+"\n")
        review.append(info)
    for name,expected in [("FIGURE_ATLAS",8),("FIGURE_BEFORE_AFTER",8),("UPDATED_MANUSCRIPT",None)]:
        with fitz.open(HERE/(name+".pdf")) as pdf:
            if expected:
                assert len(pdf)==expected
            if name=="UPDATED_MANUSCRIPT":
                for i in range(1,9):
                    pg=pdf[len(pdf)-9+i]
                    text=pg.get_text()
                    assert f"Figure {i}" in text
            contact(pdf,a.preview,name.lower())
    if a.docx_review_pdf:
        with fitz.open(a.docx_review_pdf) as doc:
            assert len(doc)>=8
            for i in range(1,9):
                pg=doc[len(doc)-9+i]
                assert f"Figure {i}" in pg.get_text() and pg.get_images()
            contact(doc,a.preview,"docx")
    (HERE/"logs"/"export_check.json").write_text(json.dumps(review,indent=2,default=str)+"\n")
    print(f"Reviewed export structure for {len(review)} figure plates and paper outputs")


if __name__=="__main__":
    main()

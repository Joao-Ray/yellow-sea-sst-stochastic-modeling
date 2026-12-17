"""Verify artwork triplets and render comparison and accessibility proof sheets."""
import csv
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw
import pymupdf

PHASE=Path(__file__).resolve().parents[1]
OLD=PHASE.parent/"phase_08_nature_skills/figures"
WIDTH_PT=183/25.4*72

CHANGE={
    "Figure_1":("Figure_1","Moved retrieval support, common-night SST and native density into a single observation-evidence plate."),
    "Figure_2":("Figure_A","Added sharp sensor-block and finite cost witnesses next to the inherited diagnostics."),
    "Figure_3":("Figure_D","Replaced the synthetic main budget panel with actual in situ budget curves and separate proxy replay."),
    "Figure_4":("Figure_B","Added simultaneous physical constraint stress and real GDAC profile diagnostics."),
    "Figure_5":("Figure_C","Added known-truth cost paths, misspecification operating points and explicit abstention."),
    "Figure_6":("Figure_E","Linked native domain geometry, direct forest intervals, eligibility and cold-event trade-offs.")
}
MACHADO_DEUTAN=np.array([[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.011820,.042940,.968881]])


def inspect(pair,mode):
    png=Image.open(pair).convert("RGB")
    if mode=="gray":
        return png.convert("L").convert("RGB")
    if mode=="deutan":
        vis=np.asarray(png,dtype=float)/255
        lin=np.where(vis<=.04045,vis/12.92,((vis+.055)/1.055)**2.4)
        v=np.clip(lin@MACHADO_DEUTAN.T,0,1)
        corrected=np.where(v<=.0031308,12.92*v,1.055*v**(1/2.4)-.055)
        return Image.fromarray(np.round(corrected*255).astype("uint8"))
    return png


def sheets(paths,scratch,prefix,mode,maxwh=(480,350)):
    for i in range(0,len(paths),4):
        canvas=Image.new("RGB",(990,790),"#e7edf0")
        draw=ImageDraw.Draw(canvas)
        for j,p in enumerate(paths[i:i+4]):
            dst=(j%2*495+7,j//2*392+7)
            f=inspect(p,mode)
            f.thumbnail(maxwh)
            draw.text(dst,p.stem,fill="#20252b")
            canvas.paste(f,(dst[0],dst[1]+18))
        canvas.save(scratch/f"{prefix}_{i//4}.jpg",quality=84)


def audit(scratch):
    scratch.mkdir(parents=True,exist_ok=True)
    compare=pymupdf.open()
    catalogue=[*sorted((PHASE/"figures").glob("*.pdf")),*sorted((PHASE/"extended").glob("*.pdf"))]
    assert len(catalogue)==23
    rows=[]
    for path in catalogue:
        k=path.stem
        align=json.loads((PHASE/"qa"/f"{k}.alignment.json").read_text())
        touch=json.loads((PHASE/"qa"/f"{k}.collision.json").read_text())
        text=json.loads((PHASE/"qa"/f"{k}.text.json").read_text())
        with pymupdf.open(path) as d:
            w,h=d[0].rect.width,d[0].rect.height
            assert abs(w-WIDTH_PT)<.08 and h*25.4/72<=170 and len(d)==1,k
            assert all("Arial" in f[3] for f in d[0].get_fonts()),k
        with Image.open(path.with_suffix(".png")) as bitmap:
            assert bitmap.mode=="RGB" and all(abs(n-600)<1 for n in bitmap.info["dpi"]),k
        assert re.search(r"<text\b",path.with_suffix(".svg").read_text()),k
        assert align["verdict"]=="PASS" and touch["verdict"]=="PASS" and text["below_minimum_count"]==0,k
        before, change=CHANGE.get(k,(k.split("_",2)[-1],"Rerendered the previously peer-reviewed evidence at 600 dpi; statistical encoding retained."))
        rows.append({"plate":k,"paired_baseline":before,"new_evidence_or_encoding":change,
                     "width_mm":round(w*25.4/72,1),"height_mm":round(h*25.4/72,1),
                     "minimum_text_pt":round(text["minimum_found_pt"],2),"raster_dpi":600,
                     "alignment":align["verdict"],"collisions":touch["verdict"]})
        if k in CHANGE:
            page=compare.new_page(width=1084,height=450)
            page.insert_text((16,22),k.replace("_"," ")+"  |  Evidence structure comparison",fontsize=13)
            page.insert_text((16,43),"Inherited plate",fontsize=10)
            page.insert_text((555,43),"Revised plate",fontsize=10)
            for x, source in [(16,OLD/f"{before}.pdf"),(550,path)]:
                with pymupdf.open(source) as d:
                    h=d[0].rect.height
                    page.show_pdf_page(pymupdf.Rect(x,55,x+WIDTH_PT,55+h),d,0)
            page.insert_text((16,432),change,fontsize=10)
    compare.save(PHASE/"FIGURE_BEFORE_AFTER.pdf",garbage=4,deflate=True)
    with (PHASE/"FIGURE_AUDIT.csv").open("w") as file:
        writer=csv.DictWriter(file,rows[0],lineterminator="\n")
        writer.writeheader();writer.writerows(rows)
    for mode in ["rgb","gray","deutan"]:
        sheets([p.with_suffix(".png") for p in catalogue[:6]],scratch,f"main_{mode}",mode)
        if mode=="rgb":
            sheets([p.with_suffix(".png") for p in catalogue[6:]],scratch,"extended",mode)
    print("23 successful 183-mm PDF/SVG/600-dpi RGB gates; visual proofs generated")


if __name__=="__main__":
    audit(Path(sys.argv[1]))

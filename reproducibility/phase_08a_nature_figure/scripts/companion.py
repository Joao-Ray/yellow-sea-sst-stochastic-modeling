"""Export inherited active plates at 600 dpi using the checked Phase 8 geometry."""
import argparse
import importlib.util
import json
from pathlib import Path

from PIL import Image
import plates

PHASE=Path(__file__).resolve().parents[1]
PREVIOUS=PHASE.parent/"phase_08_nature_skills/scripts/redraw.py"
spec=importlib.util.spec_from_file_location("inherited_redraw",PREVIOUS)
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def run(args):
    base=previous.load("companion06",previous.BASE)
    new=previous.load("companion07",previous.NEW)
    base.setup(args.font_dir)
    base.LAND_SHELF=base.cached_land("land_shelf_10m.geojson")
    base.LAND_WORLD=base.cached_land("land_world_110m.geojson")
    plots=base.FIGURES|new.FIGURES
    args.output.mkdir(parents=True,exist_ok=True)
    args.qa.mkdir(parents=True,exist_ok=True)
    for i,key in enumerate(plots,1):
        if args.index and i not in args.index:
            continue
        fig=plots[key]()
        panels=previous.layout(key,fig,base)
        name=f"ED_{i:02d}_{key}"
        previous.require_matplotlib_panel_alignment(
            fig,json_out=args.qa/f"{name}.alignment.json",axes=list(panels.values()),panel_ids=list(panels),
            row_groups=[list(row) for row in previous.ROWS[key]],
            column_groups=[list(col) for col in previous.COLUMNS.get(key,())],
            require_panel_labels=True,strict=True)
        for ext in ["pdf","svg","png"]:
            path=args.output/f"{name}.{ext}"
            fig.savefig(path,dpi=600)
            if ext=="png":
                with Image.open(path) as source:
                    rgb=source.convert("RGB")
                rgb.save(path,dpi=(600,600))
            if ext=="svg":
                path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")
        plates.plt.close(fig)
        collision=plates.audit_pdf(args.output/f"{name}.pdf")
        font=plates.text_points((args.output/f"{name}.pdf").read_bytes())
        for suffix,report in (("collision",collision),("text",font)):
            (args.qa/f"{name}.{suffix}.json").write_text(json.dumps(report,indent=2)+"\n")
        print(name,collision["verdict"],font["minimum_found_pt"],flush=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--font-dir",type=Path,required=True)
    cli.add_argument("--output",type=Path,default=PHASE/"extended")
    cli.add_argument("--qa",type=Path,default=PHASE/"qa")
    cli.add_argument("--index",type=int,action="append")
    run(cli.parse_args())

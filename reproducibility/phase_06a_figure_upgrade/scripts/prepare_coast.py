"""Clip public-domain Natural Earth land polygons to the study-map domain."""
import argparse
from pathlib import Path
import json
import zipfile

import shapefile
from shapely.geometry import box, mapping, shape

DATA = Path(__file__).resolve().parents[1] / "source_data"


def export(archive, output, extent):
    with zipfile.ZipFile(archive) as source:
        parts = {Path(n).suffix: n for n in source.namelist() if Path(n).suffix in {".shp", ".shx", ".dbf"}}
        with shapefile.Reader(**{k[1:]: source.open(f) for k, f in parts.items()}) as reader:
            land = (shape(record.__geo_interface__) for record in reader.iterShapes())
            if extent:
                domain = box(*extent)
                land = (g.intersection(domain) for g in land if g.intersects(domain))
            features = [
                {"type": "Feature", "geometry": mapping(g), "properties": {}}
                for g in land if not g.is_empty and g.geom_type in {"Polygon", "MultiPolygon"}
            ]
    (DATA / output).write_text(json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ne_10m_zip", type=Path)
    parser.add_argument("ne_110m_zip", type=Path)
    args = parser.parse_args()
    export(args.ne_10m_zip, "land_shelf_10m.geojson", (116, 32, 128, 42))
    export(args.ne_110m_zip, "land_world_110m.geojson", None)

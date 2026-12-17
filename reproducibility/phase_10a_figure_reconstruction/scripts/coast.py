"""Crop the unmodified Natural Earth 1:10m land polygons to the two map extents."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

from cartopy.io.shapereader import Reader
from shapely import clip_by_rect, union_all, to_geojson

archive = Path(sys.argv[1])
data = Path(__file__).resolve().parents[1] / "source_data"
regions = {"shelf": (116.5, 30.5, 128.5, 42.5), "north": (-5.5, 49.5, 12.5, 61.5)}
with tempfile.TemporaryDirectory() as directory:
    with ZipFile(archive) as zipped:
        zipped.extractall(directory)
    geometry = list(Reader(Path(directory) / "ne_10m_land.shp").geometries())
    for name, bounds in regions.items():
        clipped = [clip_by_rect(shape, *bounds) for shape in geometry]
        land = union_all([shape for shape in clipped if not shape.is_empty])
        (data / f"coast_{name}.geojson").write_text(to_geojson(land) + "\n")
(data / "coast_source.json").write_text(json.dumps({
    "source": "https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip",
    "sha256": sha256(archive.read_bytes()).hexdigest(),
    "licence": "Natural Earth public domain", "crop_bounds": regions
}, indent=2) + "\n")

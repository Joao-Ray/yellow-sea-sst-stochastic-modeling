from core import *
from src.evaluation import (
    publication_report as pub,
    confirmation_report as con,
    process_transfer_report as pr,
    anomaly_transfer_report as an,
    destination_report as dest,
)
import tempfile, shutil, traceback
from PIL import Image

fig = A / "figures"
fig.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    shutil.copytree(P, "paper")
    for k in [
        "submission",
        "confirmation",
        "process_transfer",
        "anomaly_transfer",
        "destination_validation",
    ]:
        out = Path("data/processed") / k
        shutil.copytree(P / k / "results", out)
        if k == "submission":
            for image in (P / k).glob("*.png"):
                shutil.copy2(image, out)
        tables = {p.stem: pd.read_csv(p) for p in out.glob("*.csv")}
        try:
            if k == "submission":
                sp = load_spatial(out / "spatial_parameters.json")
                grid = (
                    tables["product_grid"]
                    .drop_duplicates(["lat", "lon"])
                    .sort_values(["lat", "lon"])
                )
                pub.write_publication(
                    tables,
                    tables["spatial_selection"],
                    sp,
                    grid.lat.values,
                    grid.lon.values,
                    sp.weights,
                    cfg,
                    out,
                )
            if k == "confirmation":
                con.write_report(tables, read(P / k / "frozen_protocol.json"), out)
            if k == "process_transfer":
                for name in ["yellow_bohai", "northern_ecs"]:
                    shutil.copy(cache / (name + "_forcing.csv"), out)
                q = np.load(cache / "cube.npz")
                pd.DataFrame(
                    dict(yellow_bohai=q["s"], northern_ecs=q["b"]), index=q["d"]
                ).to_csv(out / "regional_sst.csv", index_label="date")
                data = {}
                with xr.open_dataset(cache / "0") as ds:
                    v = ds.sst.sel(lat=slice(31, 42), lon=slice(117, 128))[0]
                    for name, i, path in [
                        ("yellow_bohai", 1947, "boundaries/yellow_sea_iho"),
                        ("northern_ecs", 1946, "processes/east_china_sea_iho"),
                    ]:
                        p = Path("data/raw/" + path + ".geojson")
                        p.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy(cache / str(i), p)
                        mask = grid_mask(
                            shape(read(p)["features"][0]["geometry"]), v.lat, v.lon
                        ).values & np.isfinite(v.values)
                        for label, arr in zip(
                            ["lat", "lon"], np.meshgrid(v.lat, v.lon, indexing="ij")
                        ):
                            data[name + "__" + label] = arr[mask]
                np.savez(out / "domains.npz", **data)
                pr.write_report(out, read(H / "configs/process_transfer.json"))
            if k == "anomaly_transfer":
                an.write_report(out, read(H / "configs/anomaly_transfer.json"))
            if k == "destination_validation":
                shutil.copy(cache / "matched_buoy_points.csv", out)
                dest.deliver()
        except Exception:
            traceback.print_exc()
        for p in out.glob("*.png"):
            if any(
                orig.exists() and p.stat().st_mtime_ns == orig.stat().st_mtime_ns
                for orig in [P / k / "results" / p.name, P / k / p.name]
            ):
                continue
            with Image.open(p) as im:
                print(k, p.name, im.size)
                im.verify()
            shutil.copy(p, fig)

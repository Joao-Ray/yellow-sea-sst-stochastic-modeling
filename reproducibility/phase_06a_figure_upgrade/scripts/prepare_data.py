"""Export tracked slices used by the Phase 6A figures without refitting models."""
from pathlib import Path
import shutil

import numpy as np
import pandas as pd

PHASE = Path(__file__).resolve().parents[1]
P5 = PHASE.parent / "phase_05_manuscript"
P6 = PHASE.parent / "phase_06_scientific_breakthrough"
EDITORIAL = PHASE.parent / "phase_06_editorial"
DATA = PHASE / "source_data"


def main():
    sources = {
        "shelf_context.npz": P5 / "source_data/Figure_1.npz",
        "archived_forecasts.npz": P5 / "source_data/Figure_2.npz",
        "matched_sst.npz": P5 / "source_data/Figure_3.npz",
        "night_support.npz": P5 / "source_data/Figure_5.npz",
        "monthly_spatial.npz": P5 / "source_data/Figure_7.npz",
        "historical_transfer.csv": P5 / "results/regions.csv",
        "paired_product.csv": EDITORIAL / "PAIRED_PRODUCT_R2.csv",
        "calibrated_risk.csv": EDITORIAL / "R3_RISK_POWER.csv",
    }
    tables = [
        "anchor_gates", "anchor_holdouts", "empirical_diagram", "state_prediction",
        "inference", "power", "phase_diagram", "latent_models", "synthetic_budget",
        "heat_budget", "network", "network_layout", "extreme_intervals", "extreme_daily",
        "cross_region",
    ]
    sources.update({f"{name}.csv": P6 / f"results/{name}.csv" for name in tables})
    for name, path in sources.items():
        shutil.copyfile(path, DATA / name)

    # Keep cell counts and descriptive area-weighted fractions explicit in the source.
    with np.load(DATA / "monthly_spatial.npz", allow_pickle=False) as maps:
        rows = []
        for month in range(12):
            contrast = maps[f"{month}_contrast"]
            weights = np.broadcast_to(np.cos(np.deg2rad(maps[f"{month}_y"]))[:, None], contrast.shape)
            mask = np.isfinite(contrast)
            rows.append({
                "month": month + 1,
                "cells": mask.sum(),
                "tree_lower_area_fraction": weights[mask & (contrast > 0)].sum() / weights[mask].sum(),
            })
        pd.DataFrame(rows).to_csv(DATA / "monthly_sign_fraction.csv", index=False)


if __name__ == "__main__":
    main()

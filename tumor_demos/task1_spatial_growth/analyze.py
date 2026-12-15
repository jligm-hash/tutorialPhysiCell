#!/usr/bin/env python3
"""Analyse Task 1 snapshots: growth curves, morphology, oxygen profiles."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TASK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK_DIR.parent))
import common  # noqa: E402

TASK = "task1_spatial_growth"
RUNS = TASK_DIR / "results" / "runs"
COLORS = {"2d": "#1f77b4", "3d": "#d95f02"}
LABELS = {"2d": "2-D (monolayer)", "3d": "3-D (spheroid)"}


def summarize_condition(condition: str) -> tuple[pd.DataFrame, dict]:
    run_dir = RUNS / condition
    series = common.load_time_series(run_dir)
    rows = []
    final_snapshot = None
    for snap in series:
        c = snap["cells"]
        tumor = c["type_name"] == "tumor cell"
        live = tumor & ~c["dead"]
        dead = tumor & c["dead"]
        x, y, z = c["x"][live], c["y"][live], c["z"][live]
        if live.sum() > 0:
            r = np.sqrt(x**2 + y**2 + z**2)
            max_r = float(r.max())
            rms_r = float(np.sqrt(np.mean(x**2 + y**2 + z**2)))
        else:
            max_r = 0.0
            rms_r = 0.0
        rows.append({
            "time_min": snap["time"],
            "condition": condition,
            "live_tumor_cells": int(live.sum()),
            "dead_tumor_cells": int(dead.sum()),
            "max_radius_um": max_r,
            "rms_radius_um": rms_r,
        })
        final_snapshot = snap

    df = pd.DataFrame(rows)
    c = final_snapshot["cells"]
    tumor_live = (c["type_name"] == "tumor cell") & ~c["dead"]
    x, y, z = c["x"][tumor_live], c["y"][tumor_live], c["z"][tumor_live]
    oxygen = common.read_oxygen(run_dir, final_snapshot["stem"])
    r_vox = np.sqrt(oxygen["x"] ** 2 + oxygen["y"] ** 2 + oxygen["z"] ** 2)
    center = oxygen["oxygen"][r_vox < 75.0]
    edge = oxygen["oxygen"][r_vox > 180.0]
    last = df.iloc[-1]
    summary = {
        "condition": condition,
        "final_time_min": float(last["time_min"]),
        "final_live_tumor": int(last["live_tumor_cells"]),
        "final_dead_tumor": int(last["dead_tumor_cells"]),
        "final_max_radius_um": round(float(last["max_radius_um"]), 2),
        "final_rms_radius_um": round(float(last["rms_radius_um"]), 2),
        "final_z_extent_um": round(float(z.max() - z.min()), 2) if len(z) else 0.0,
        "oxygen_center_mmHg": round(float(center.mean()), 4) if len(center) else np.nan,
        "oxygen_mean_mmHg": round(float(oxygen["oxygen"].mean()), 4),
        "oxygen_min_mmHg": round(float(oxygen["oxygen"].min()), 4),
        "oxygen_edge_mmHg": round(float(edge.mean()), 4) if len(edge) else np.nan,
    }
    return df, summary


def radial_oxygen_profile(condition: str) -> tuple[np.ndarray, np.ndarray]:
    run_dir = RUNS / condition
    series = common.load_time_series(run_dir)
    oxygen = common.read_oxygen(run_dir, series[-1]["stem"])
    r = np.sqrt(oxygen["x"] ** 2 + oxygen["y"] ** 2 + oxygen["z"] ** 2)
    bins = np.arange(0, 301, 20)
    centers, means = [], []
    for lo, hi in zip(bins[:-1], bins[1:]):
        mask = (r >= lo) & (r < hi)
        if mask.any():
            centers.append(0.5 * (lo + hi))
            means.append(float(oxygen["oxygen"][mask].mean()))
    return np.array(centers), np.array(means)


def main() -> None:
    results_dir, fig_dir = common.ensure_results_dirs(TASK_DIR / "results")
    all_rows, summaries = [], []
    final_cells = {}
    for condition in ("2d", "3d"):
        df, summary = summarize_condition(condition)
        all_rows.append(df)
        summaries.append(summary)
        series = common.load_time_series(RUNS / condition)
        final_cells[condition] = series[-1]["cells"]

    metrics = pd.concat(all_rows, ignore_index=True)
    metrics.to_csv(results_dir / "task1_timeseries.csv", index=False)
    summary_df = pd.DataFrame(summaries)
    summary_df.to_csv(results_dir / "task1_summary.csv", index=False)
    print(summary_df.to_string(index=False))

    # 1) Growth curves
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for condition in ("2d", "3d"):
        d = metrics[metrics["condition"] == condition]
        hours = d["time_min"] / 60.0
        axes[0].plot(hours, d["live_tumor_cells"], lw=2.2,
                     color=COLORS[condition], label=LABELS[condition])
        axes[1].plot(hours, d["rms_radius_um"], lw=2.2,
                     color=COLORS[condition], label=LABELS[condition])
    axes[0].set_xlabel("time (h)")
    axes[0].set_ylabel("live tumour cells")
    axes[0].set_title("A. Growth curves")
    axes[1].set_xlabel("time (h)")
    axes[1].set_ylabel("RMS radius from origin (µm)")
    axes[1].set_title("B. Colony / spheroid spread")
    for ax in axes:
        ax.grid(alpha=0.3)
        ax.legend(frameon=False)
    fig.tight_layout()
    common.save_figure(fig, fig_dir / "task1_growth_curves.png")
    plt.close(fig)

    # 2) Final morphology
    fig, axes = plt.subplots(2, 2, figsize=(10, 9))
    c2 = final_cells["2d"]
    m2 = (c2["type_name"] == "tumor cell") & ~c2["dead"]
    axes[0, 0].scatter(c2["x"][m2], c2["y"][m2], s=28, alpha=0.8,
                       color=COLORS["2d"], edgecolors="none")
    axes[0, 0].set_title(f"A. 2-D final (t = {metrics['time_min'].max():.0f} min)")
    axes[0, 0].set_xlabel("x (µm)")
    axes[0, 0].set_ylabel("y (µm)")
    axes[0, 0].set_aspect("equal")

    c3 = final_cells["3d"]
    m3 = (c3["type_name"] == "tumor cell") & ~c3["dead"]
    sc = axes[0, 1].scatter(c3["x"][m3], c3["y"][m3], c=c3["z"][m3],
                            s=20, alpha=0.85, cmap="viridis", edgecolors="none")
    axes[0, 1].set_title("B. 3-D xy view (colour = z)")
    axes[0, 1].set_xlabel("x (µm)")
    axes[0, 1].set_ylabel("y (µm)")
    axes[0, 1].set_aspect("equal")
    fig.colorbar(sc, ax=axes[0, 1], shrink=0.75, label="z (µm)")

    axes[1, 0].scatter(c3["x"][m3], c3["z"][m3], s=20, alpha=0.85,
                       color=COLORS["3d"], edgecolors="none")
    axes[1, 0].set_title("C. 3-D xz side view")
    axes[1, 0].set_xlabel("x (µm)")
    axes[1, 0].set_ylabel("z (µm)")
    axes[1, 0].set_aspect("equal")

    axes[1, 1].scatter(c3["y"][m3], c3["z"][m3], s=20, alpha=0.85,
                       color=COLORS["3d"], edgecolors="none")
    axes[1, 1].set_title("D. 3-D yz side view")
    axes[1, 1].set_xlabel("y (µm)")
    axes[1, 1].set_ylabel("z (µm)")
    axes[1, 1].set_aspect("equal")
    for ax in axes.flat:
        ax.grid(alpha=0.2)
    fig.suptitle("Final tumour morphology: 2-D monolayer vs 3-D spheroid", y=1.01)
    fig.tight_layout()
    common.save_figure(fig, fig_dir / "task1_morphology.png")
    plt.close(fig)

    # 3) Radial oxygen profile at final time
    fig, ax = plt.subplots(figsize=(6.2, 4))
    for condition in ("2d", "3d"):
        centers, means = radial_oxygen_profile(condition)
        ax.plot(centers, means, marker="o", ms=3.5, lw=1.8,
                color=COLORS[condition], label=LABELS[condition])
    ax.axhline(38.0, color="grey", ls="--", lw=1, label="boundary value (38 mmHg)")
    ax.set_xlabel("radial distance from tumour centre (µm)")
    ax.set_ylabel("mean oxygen (mmHg)")
    ax.set_title("Final oxygen profile (cell uptake = 10 /min)")
    ax.grid(alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    common.save_figure(fig, fig_dir / "task1_oxygen_profile.png")
    plt.close(fig)


if __name__ == "__main__":
    main()

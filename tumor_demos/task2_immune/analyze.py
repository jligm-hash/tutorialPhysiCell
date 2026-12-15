#!/usr/bin/env python3
"""Analyse Task 2: tumour vs T-cell burden, attack sweeps, spatial snapshots."""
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

TASK = "task2_immune"
RUNS = TASK_DIR / "results" / "runs"
CONDITIONS = [
    "tumor_only",
    "immune_n10",
    "immune_n25",
    "immune_n50",
    "immune_n25_low_attack",
    "immune_n25_high_attack",
]
NICE = {
    "tumor_only": "tumour only",
    "immune_n10": "10 T cells",
    "immune_n25": "25 T cells",
    "immune_n50": "50 T cells",
    "immune_n25_low_attack": "25 T, attack 0.01",
    "immune_n25_high_attack": "25 T, attack 0.15",
}
COLORS = {
    "tumor_only": "#222222",
    "immune_n10": "#6baed6",
    "immune_n25": "#2171b5",
    "immune_n50": "#08306b",
    "immune_n25_low_attack": "#fdae6b",
    "immune_n25_high_attack": "#d94801",
}


def collect() -> tuple[pd.DataFrame, dict]:
    rows = []
    snapshots = {}
    for condition in CONDITIONS:
        run_dir = RUNS / condition
        series = common.load_time_series(run_dir)
        for snap in series:
            c = snap["cells"]
            tumor = c["type_name"] == "tumor cell"
            immune = c["type_name"] == "T cell"
            tumor_live = int((tumor & ~c["dead"]).sum())
            tumor_dead = int((tumor & c["dead"]).sum())
            immune_live = int((immune & ~c["dead"]).sum())
            immune_dead = int((immune & c["dead"]).sum())
            rows.append({
                "time_min": snap["time"],
                "condition": condition,
                "tumor_live": tumor_live,
                "tumor_dead": tumor_dead,
                "tumor_total": tumor_live + tumor_dead,
                "immune_live": immune_live,
                "immune_dead": immune_dead,
            })
        snapshots[condition] = series
    return pd.DataFrame(rows), snapshots


def main() -> None:
    results_dir, fig_dir = common.ensure_results_dirs(TASK_DIR / "results")
    df, snapshots = collect()
    df.to_csv(results_dir / "task2_timeseries.csv", index=False)

    names = [c for c in CONDITIONS if c in df["condition"].unique()]
    idx_tumor_only = df[df["condition"] == "tumor_only"].set_index("time_min")["tumor_live"]

    rows = []
    for condition in names:
        d = df[df["condition"] == condition].sort_values("time_min")
        final = d.iloc[-1]
        control = idx_tumor_only.reindex(d["time_min"]).values
        ratio = float(final["tumor_live"] / control[-1]) if control[-1] > 0 else np.nan
        min_idx = d["tumor_live"].idxmin()
        rows.append({
            "condition": condition,
            "label": NICE.get(condition, condition),
            "final_time_min": float(final["time_min"]),
            "final_tumor_live": int(final["tumor_live"]),
            "final_tumor_dead": int(final["tumor_dead"]),
            "final_tumor_total": int(final["tumor_total"]),
            "final_immune_live": int(final["immune_live"]),
            "min_tumor_live": int(d.loc[min_idx, "tumor_live"]),
            "time_of_min_tumor_live_min": float(d.loc[min_idx, "time_min"]),
            "final_live_ratio_vs_tumor_only": round(ratio, 4) if np.isfinite(ratio) else np.nan,
            "tumor_reduction_pct_vs_tumor_only": round(100.0 * (1.0 - ratio), 2) if np.isfinite(ratio) else np.nan,
        })
    summary = pd.DataFrame(rows)
    summary.to_csv(results_dir / "task2_summary.csv", index=False)
    print(summary.to_string(index=False))

    # Figure 1: burden and immune-cell dynamics (2 x 2)
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharex=True)
    dose = ["tumor_only", "immune_n10", "immune_n25", "immune_n50"]
    attack = ["tumor_only", "immune_n25_low_attack", "immune_n25", "immune_n25_high_attack"]
    for condition in dose:
        d = df[df["condition"] == condition]
        h = d["time_min"] / 60.0
        axes[0, 0].plot(h, d["tumor_live"], lw=2.1, color=COLORS[condition],
                        ls="--" if condition == "tumor_only" else "-", label=NICE[condition])
        axes[1, 0].plot(h, d["immune_live"], lw=2.1, color=COLORS[condition],
                        ls="--" if condition == "tumor_only" else "-", label=NICE[condition])
    for condition in attack:
        d = df[df["condition"] == condition]
        h = d["time_min"] / 60.0
        axes[0, 1].plot(h, d["tumor_live"], lw=2.1, color=COLORS[condition],
                        ls="--" if condition == "tumor_only" else "-", label=NICE[condition])
        axes[1, 1].plot(h, d["immune_live"], lw=2.1, color=COLORS[condition],
                        ls="--" if condition == "tumor_only" else "-", label=NICE[condition])
    axes[0, 0].set_title("A. T-cell dose: live tumour cells")
    axes[1, 0].set_title("B. T-cell dose: live T cells")
    axes[0, 1].set_title("C. Attack-rate sweep (25 T cells): live tumour cells")
    axes[1, 1].set_title("D. Attack-rate sweep: live T cells")
    axes[0, 0].set_ylabel("live tumour cells")
    axes[1, 0].set_ylabel("live T cells")
    axes[0, 1].set_ylabel("live tumour cells")
    axes[1, 1].set_ylabel("live T cells")
    for ax in axes[1, :]:
        ax.set_xlabel("time (h)")
    for ax in axes.flat:
        ax.grid(alpha=0.3)
        ax.legend(frameon=False, fontsize=8)
    fig.suptitle("Tumour growth with attacking T cells (72 h, 2-D)", y=1.01)
    fig.tight_layout()
    common.save_figure(fig, fig_dir / "task2_burden_curves.png")
    plt.close(fig)

    # Figure 2: spatial snapshots
    fig, axes = plt.subplots(2, 2, figsize=(11, 10))
    panels = [
        ("tumor_only", -1, "A. Tumour only (final 72 h)"),
        ("immune_n25", 24 * 60, "B. 25 T cells at 24 h"),
        ("immune_n25", -1, "C. 25 T cells at 72 h"),
        ("immune_n50", -1, "D. 50 T cells at 72 h"),
    ]
    for ax, (condition, wanted_time, title) in zip(axes.flat, panels):
        series = snapshots[condition]
        if wanted_time < 0:
            snap = series[-1]
        else:
            snap = min(series, key=lambda s: abs(s["time"] - wanted_time))
        c = snap["cells"]
        tumor_live = (c["type_name"] == "tumor cell") & ~c["dead"]
        tumor_dead = (c["type_name"] == "tumor cell") & c["dead"]
        immune_live = (c["type_name"] == "T cell") & ~c["dead"]
        ax.scatter(c["x"][tumor_live], c["y"][tumor_live], s=20, color="#2c7fb8",
                   alpha=0.85, edgecolors="none", label="live tumour")
        ax.scatter(c["x"][tumor_dead], c["y"][tumor_dead], s=20, color="#9e9e9e",
                   alpha=0.8, edgecolors="none", label="dead tumour")
        ax.scatter(c["x"][immune_live], c["y"][immune_live], s=26, color="#d7301f",
                   alpha=0.95, edgecolors="none", label="live T cell")
        ax.set_xlim(-200, 200)
        ax.set_ylim(-200, 200)
        ax.set_aspect("equal")
        ax.set_title(title)
        ax.set_xlabel("x (µm)")
        ax.set_ylabel("y (µm)")
        ax.grid(alpha=0.2)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    common.save_figure(fig, fig_dir / "task2_spatial_snapshots.png")
    plt.close(fig)


if __name__ == "__main__":
    main()

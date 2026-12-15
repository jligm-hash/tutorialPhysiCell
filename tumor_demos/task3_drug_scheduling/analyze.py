#!/usr/bin/env python3
"""Analyse Task 3: drug schedule curves, nadirs, regrowth and exposure."""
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

TASK = "task3_drug_scheduling"
RUNS = TASK_DIR / "results" / "runs"
CONDITIONS = ["no_treatment", "continuous", "intermittent_bolus", "metronomic"]
NICE = {
    "no_treatment": "no treatment",
    "continuous": "continuous",
    "intermittent_bolus": "intermittent bolus (daily)",
    "metronomic": "metronomic",
}
COLORS = {
    "no_treatment": "#444444",
    "continuous": "#1b9e77",
    "intermittent_bolus": "#d95f02",
    "metronomic": "#7570b3",
}


def active_fraction_at(times: np.ndarray, start: float, interval: float, duration: float) -> np.ndarray:
    times = np.asarray(times, dtype=float)
    if interval <= 0 or duration <= 0:
        return np.zeros_like(times)
    active = times >= start
    if duration >= interval:
        return active.astype(float)
    phase = np.mod(times - start, interval)
    return (active & (phase < duration)).astype(float)


def active_time_min(start: float, end: float, interval: float, duration: float) -> float:
    if duration <= 0 or interval <= 0 or start >= end:
        return 0.0
    if duration >= interval:
        return max(0.0, end - start)
    total = 0.0
    pulse_start = start
    while pulse_start < end:
        total += min(duration, end - pulse_start)
        pulse_start += interval
    return total


def collect() -> tuple[pd.DataFrame, dict]:
    rows = []
    meta = {}
    for condition in CONDITIONS:
        run_dir = RUNS / condition
        info = __import__("json").loads((run_dir / "run_meta.json").read_text())
        meta[condition] = info["param_updates"]
        series = common.load_time_series(run_dir)
        for snap in series:
            c = snap["cells"]
            tumor = c["type_name"] == "tumor cell"
            rows.append({
                "time_min": snap["time"],
                "condition": condition,
                "tumor_live": int((tumor & ~c["dead"]).sum()),
                "tumor_dead": int((tumor & c["dead"]).sum()),
                "tumor_total": int(tumor.sum()),
            })
    return pd.DataFrame(rows), meta


def main() -> None:
    results_dir, fig_dir = common.ensure_results_dirs(TASK_DIR / "results")
    df, meta = collect()
    df.to_csv(results_dir / "task3_timeseries.csv", index=False)

    rows = []
    for condition in CONDITIONS:
        p = meta[condition]
        start = float(p["drug_start"])
        interval = float(p["drug_interval"])
        duration = float(p["drug_duration"])
        kill_rate = float(p["drug_kill_rate"])
        times = np.linspace(0.0, 7200.0, 12001)
        active = active_fraction_at(times, start, interval, duration)
        trapz = getattr(np, "trapezoid", np.trapz)
        active_time = (
            active_time_min(start, 7200.0, interval, duration) if kill_rate > 0 else 0.0
        )
        auc = kill_rate * active_time

        d = df[df["condition"] == condition].sort_values("time_min")
        t = d["time_min"].to_numpy()
        live = d["tumor_live"].to_numpy()
        min_idx = int(np.argmin(live))
        nadir = int(live[min_idx])
        t_nadir = float(t[min_idx])
        after = d.iloc[min_idx + 1 :]

        threshold_2x = 2 * max(nadir, 1)
        regrowth = after[after["tumor_live"] >= threshold_2x]
        regrowth_time = (
            float(regrowth.iloc[0]["time_min"]) if len(regrowth) else np.nan
        )
        recovery = after[after["tumor_live"] >= 25]
        recovery_time = (
            float(recovery.iloc[0]["time_min"]) if len(recovery) else np.nan
        )
        if condition == "no_treatment":
            # Growth-only control: nadir is the initial state and "regrowth"
            # after a treatment nadir is not meaningful.
            regrowth_time = np.nan
            recovery_time = np.nan
        live_auc = float(trapz(live, t))

        rows.append({
            "condition": condition,
            "label": NICE[condition],
            "drug_start_min": start,
            "drug_interval_min": interval,
            "drug_duration_min": duration,
            "peak_kill_rate_per_min": round(kill_rate, 8),
            "total_active_time_min": round(active_time, 1),
            "cumulative_exposure_auc": round(auc, 4),
            "initial_live": int(live[0]),
            "final_live": int(live[-1]),
            "final_dead": int(d.iloc[-1]["tumor_dead"]),
            "final_total": int(d.iloc[-1]["tumor_total"]),
            "nadir_live": nadir,
            "time_of_nadir_min": t_nadir,
            "live_tumor_auc_cells_min": round(live_auc, 1),
            "regrowth_time_min": regrowth_time,
            "recovery_to_initial_time_min": recovery_time,
        })
    summary = pd.DataFrame(rows)
    summary.to_csv(results_dir / "task3_summary.csv", index=False)
    print(summary.to_string(index=False))

    # Figure 1: schedules + cumulative exposure
    times = np.linspace(0.0, 7200.0, 14401)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for condition in ("continuous", "intermittent_bolus", "metronomic"):
        p = meta[condition]
        start = float(p["drug_start"])
        interval = float(p["drug_interval"])
        duration = float(p["drug_duration"])
        kill_rate = float(p["drug_kill_rate"])
        active = active_fraction_at(times, start, interval, duration)
        axes[0].step(times / 60.0, kill_rate * active, where="post",
                     lw=1.8, color=COLORS[condition], label=NICE[condition])
        axes[1].plot(times / 60.0, np.cumsum(kill_rate * active) * (times[1] - times[0]),
                     lw=2.0, color=COLORS[condition], label=NICE[condition])
    axes[0].set_xlabel("time (h)")
    axes[0].set_ylabel("drug-induced apoptosis hazard (1/min)")
    axes[0].set_title("A. Dosing schedules")
    axes[1].set_xlabel("time (h)")
    axes[1].set_ylabel("cumulative hazard (dimensionless)")
    axes[1].set_title("B. Equal cumulative exposure (AUC = 4)")
    for ax in axes:
        ax.grid(alpha=0.3)
        ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    common.save_figure(fig, fig_dir / "task3_schedules.png")
    plt.close(fig)

    # Figure 2: tumour burden and final live/dead
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for condition in CONDITIONS:
        d = df[df["condition"] == condition].sort_values("time_min")
        h = d["time_min"] / 60.0
        axes[0].plot(h, d["tumor_live"], lw=2.1, color=COLORS[condition],
                     label=NICE[condition])
        min_idx = d["tumor_live"].idxmin()
        axes[0].scatter([d.loc[min_idx, "time_min"] / 60.0],
                        [d.loc[min_idx, "tumor_live"]],
                        s=28, color=COLORS[condition], zorder=5, edgecolors="white")
    axes[0].axvline(360.0 / 60.0, color="grey", ls=":", lw=1)
    axes[0].set_yscale("log")
    axes[0].set_xlabel("time (h)")
    axes[0].set_ylabel("live tumour cells (log scale)")
    axes[0].set_title("A. Tumour burden, log scale (dots = nadir)")
    axes[0].grid(alpha=0.3, which="both")
    axes[0].legend(frameon=False, fontsize=8)

    final = summary.set_index("condition").loc[CONDITIONS]
    x = np.arange(len(CONDITIONS))
    axes[1].bar(x, final["final_live"], color=[COLORS[c] for c in CONDITIONS], label="live")
    axes[1].bar(x, final["final_dead"], bottom=final["final_live"],
                color="#bdbdbd", label="dead")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([NICE[c] for c in CONDITIONS], rotation=15, ha="right")
    axes[1].set_ylabel("tumour cells at 120 h")
    axes[1].set_title("B. Final composition")
    axes[1].grid(alpha=0.3, axis="y")
    axes[1].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    common.save_figure(fig, fig_dir / "task3_growth_curves.png")
    plt.close(fig)


if __name__ == "__main__":
    main()

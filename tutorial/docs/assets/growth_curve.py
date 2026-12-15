#!/usr/bin/env python3
"""Plot total cell number over time from PhysiCell's output/ directory.

Usage: run from the PhysiCell/ directory after ./project has finished.
Requires: pip install pcdl matplotlib
"""
import matplotlib.pyplot as plt
import pcdl

# 1. Load every snapshot in ./output
ts = pcdl.TimeSeries("output", verbose=False)
cells = ts.get_cell_df()   # one row per cell per snapshot, with a "time" column (min)

# 2. Count cells at each saved time
counts = cells.groupby("time").size()

# 3. Plot the growth curve
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(counts.index, counts.values, linewidth=2, color="#1f6fb2")
ax.set_xlabel("time (min)")
ax.set_ylabel("number of cells")
ax.set_title("PhysiCell growth curve (template project)")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("growth-curve.png", dpi=150)
print(f"saved growth-curve.png - {counts.index[-1]:.0f} min, {counts.iloc[-1]:.0f} cells")

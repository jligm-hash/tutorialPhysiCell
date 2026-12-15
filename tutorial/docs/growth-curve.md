# 3. Plot the growth curve

The snapshots in `output/` follow the MultiCellDS format: XML metadata plus `.mat` files
holding the cell data. The **PhysiCell Data Loader**
[`pcdl`](https://github.com/elmbeech/physicelldataloader) reads them for you.

## Install the plotting environment

From `~/src/PhysiCell` (Python 3.9+):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pcdl matplotlib
```

## Create `growth_curve.py`

Save this file next to `project` (inside `~/src/PhysiCell`):

```python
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
```

Prefer to download it? [growth_curve.py](assets/growth_curve.py)

## Run it

```bash
python growth_curve.py
# saved growth-curve.png - 7200 min, 291 cells
```

![Growth curve of the template project](assets/growth-curve.png)

## What the plot shows

The curve counts every saved snapshot (`cells.groupby("time").size()`): 5 cells at
t = 0 rising to 291 cells at t = 7200 min, with the slowing growth typical of a crowded
2-D colony. Loading all 121 snapshots takes about half a minute.

That is the complete pipeline: **release → build → run → growth curve**. From here you can
switch to another [sample project](https://github.com/MathCancer/PhysiCell#key-makefile-rules)
(`make reset && make cancer-immune-sample`), edit `config/PhysiCell_settings.xml`, or
write your own `custom_modules/`.

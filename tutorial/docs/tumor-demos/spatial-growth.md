# Task 1 — 2-D vs 3-D spatial growth in an oxygen field

## Hypothesis

Seed 25 tumour cells in the centre of a domain and supply oxygen from the
boundary. Compare a **2-D monolayer** with an otherwise identical **3-D
spheroid**:

* Does dimensionality change the growth curve and colony/spheroid spread?
* How does a 3-D cell mass differ in morphology from a flat 2-D colony?
* How much does cellular oxygen uptake lower oxygen near the tumour centre?

## Model set-up (where each parameter lives)

| Quantity | Location | Value |
| --- | --- | --- |
| Domain | `config/{2d,3d}/PhysiCell_settings.xml` → `<domain>` | x/y `[-200, 200]` µm; 2-D z `[-10, 10]`, 3-D z `[-200, 200]`; voxel 20 µm |
| Run time | `<overall><max_time>` | 2880 min (48 h) |
| Output | `<save>` | Full data every 60 min; SVG disabled |
| Initial tumour | `user_parameters`: `n_tumor_cells`, `seed_radius`, `model_mode=1`; placement in `custom.cpp` → `place_tumor_cluster()` | 25 cells, radius 70 µm, Vogel spiral (2-D) or rejection-sampled sphere (3-D) |
| Tumour cycle | `cell_definitions` → `<cycle code="6">` | Phase durations 300 / 480 / 240 / 60 min (~18 h total) |
| Tumour death | `<death>` | Apoptosis baseline `5.31667e-5` /min; necrosis 0 |
| Mechanics | `<mechanics>` | Adhesion 0.4, repulsion 10, max adhesion distance 1.25 |
| Oxygen | `<microenvironment_setup>` + tumour `<secretion>` | Initial/boundary 38 mmHg; `D = 1e5 µm²/min`; decay `0.1 /min`; cell uptake `10 /min` |
| Speed/stability | `<overall>` | `dt_diffusion 0.01`, `dt_mechanics 0.1`, `dt_phenotype 6` min; 20 OpenMP threads |
| Reproducibility | `<user_parameters><random_seed>` | `12345` |

The 3-D XML differs from the 2-D XML only in the z bounds, `use_2D`, the
motility `use_2D` flag, and the output folder. Both use the same stock tumour
cell definition.

## How to run

```bash
python3 tumor_demos/run_all.py --task 1
```

This compiles the shared module once, runs `2d` and `3d`, and then calls
`analyze.py` to write:

* `tumor_demos/task1_spatial_growth/results/task1_timeseries.csv`
* `tumor_demos/task1_spatial_growth/results/task1_summary.csv`
* three figures in `results/figures/` (copied here with
  `python3 tutorial/tools/sync_demo_assets.py`)

## Reference results

| Condition | Final live | Final dead | Max radius (µm) | RMS radius (µm) | z extent (µm) | Centre O₂ (mmHg) | Min O₂ (mmHg) | Edge O₂ (mmHg) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2-D | 124 | 3 | 111.7 | 75.7 | 0.0 | 25.0 | 23.1 | 36.7 |
| 3-D | 114 | 1 | 89.7 | 59.3 | 133.9 | 35.4 | 31.0 | 37.6 |

Both runs start from 25 tumour cells at t = 0 and finish at 48 h (2880 min).
The 2-D monolayer reaches slightly more cells (124 live vs 114 live) and has a
larger planar radius, while the 3-D spheroid occupies ~134 µm of vertical
extent. Oxygen depletion is much stronger in the 2-D simulation in this demo:
the centre drops to about 25 mmHg in 2-D versus 35 mmHg in 3-D, because the same
number of cells produces a denser oxygen sink per unit volume in the thin 2-D
layer. This is a useful illustration that dimensionality changes not only
geometry but also the effective cell density seen by the substrate solver.

![Growth curves and spread](../assets/tumor-demos/task1_growth_curves.png)

![Final morphology](../assets/tumor-demos/task1_morphology.png)

![Oxygen radial profile](../assets/tumor-demos/task1_oxygen_profile.png)

## What to look for

1. **Growth curves.** Both arms begin from 25 cells. The 3-D spheroid keeps a
   proliferating outer shell around an inner region, while the 2-D monolayer
   spreads across the surface; comparing the curves shows whether geometry
   helps or slows net expansion in this setup.
2. **Morphology.** In 2-D all cells have `z = 0`. In 3-D the xy projection is
   coloured by z and the x–z / y–z side views show the vertical extent of the
   spheroid.
3. **Oxygen.** The boundary is clamped at 38 mmHg, but cell uptake creates a
   radial gradient: oxygen is lowest at the tumour centre and recovers toward
   the boundary. The summary table reports the final centre, edge and minimum
   values for both conditions.
4. **What is NOT coupled yet.** To keep Task 1 focused on geometry and
   transport, oxygen does not change cell fate here. A natural next step is to
   make low oxygen reduce proliferation or trigger necrosis using
   `update_cell_and_death_parameters_O2_based` or a cell rule.

## Try your own parameter change

For example, double the tumour oxygen uptake in both configs:

```xml
<!-- in the tumour cell <substrate name="oxygen"> block -->
<uptake_rate units="1/min">20</uptake_rate>
```

Re-run and inspect `task1_summary.csv` and `task1_oxygen_profile.png`. You
should see a deeper central oxygen minimum and a steeper radial gradient. You
can also test `seed_radius`, `n_tumor_cells`, or a smaller/larger domain.

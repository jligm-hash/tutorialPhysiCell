# Tumor simulation demos: from hypothesis to parameters

The first part of this tutorial got PhysiCell installed and produced one growth
curve. This section shows how to go further: take a biological question, state
it as a testable **hypothesis**, encode it in **cell definitions / user
parameters / rules / a small custom module**, run a controlled comparison, and
turn the raw MultiCellDS snapshots into figures and summary tables.

All three demos live in the repository under [`tumor_demos/`](https://github.com/jligm-hash/tutorialPhysiCell/tree/main/tumor_demos).
They reuse the same PhysiCell 1.14.2 source tree and a single shared C++ module
(`tumor_demos/custom_modules/custom.cpp`), selected by the `model_mode` user
parameter. Each task has a base `PhysiCell_settings.xml`, a `run.py` that
generates conditions by changing only the parameters under study, an
`analyze.py`, and committed summary CSVs and figures.

| Task | Question | What changes between runs | Key metrics |
| --- | --- | --- | --- |
| [Task 1 — 2-D vs 3-D spatial growth](spatial-growth.md) | How do geometry and oxygen transport shape growth and morphology? | Domain dimensionality (`use_2D`, z bounds); same tumour model and oxygen supply | Live/dead cells, RMS radius, z extent, oxygen radial profile |
| [Task 2 — tumour + immune](immune.md) | Can attacking T cells control a tumour, and how do T-cell number and attack rate matter? | `n_immune_cells` (0, 10, 25, 50) and T-cell `attack_rate` (0.01, 0.03, 0.15 /min) | Live/dead tumour, live T cells, reduction vs tumour-only, nadir |
| [Task 3 — drug scheduling](drug-scheduling.md) | At equal total drug exposure, does schedule change outcome? | Dosing interval/duration and matching peak kill rate at fixed AUC | Live/dead cells, nadir, regrowth/recovery time, burden AUC |

## The workflow each demo teaches

1. **State a hypothesis and a comparison.** For example: *"At equal cumulative
   drug exposure, intermittent bolus dosing produces a lower nadir and later
   regrowth than continuous dosing."* The comparison determines which runs you
   need (control + arms that differ in one factor).
2. **Separate built-in phenotype from custom logic.**
   * Put standard cell properties (cycle, death, mechanics, motility, secretion,
     interactions) in the **XML cell definition**.
   * Put rules that map a signal to a behaviour (for example damage → apoptosis)
     in **`cell_rules.csv`** when PhysiCell's CBHG rule engine fits.
   * Put time-dependent or geometry-dependent logic in the small
     **`phenotype_function()`** in `custom.cpp` (drug on/off hazard; homing
     migration direction).
3. **Seed reproducibly.** `setup_tissue()` in `custom.cpp` creates the initial
   tumour cluster and, in Task 2, the T-cell ring using deterministic
   low-discrepancy patterns plus `random_seed`. No hand-written initial CSV is
   needed, but CSV initial conditions remain supported by PhysiCell.
4. **Sweep parameters with a script, not by hand-editing dozens of files.**
   Each `run.py` calls `common.run_condition()`, which:
   * copies the base XML,
   * patches named `<user_parameters>` (or a literal XML value such as the
     T-cell `attack_rate`),
   * rewrites only the `<save><folder>` path,
   * runs the compiled binary from the repository root, and
   * saves a log and `run_meta.json` (including wall time) next to the raw
     snapshots.
5. **Analyse raw snapshots directly.** `common.py` parses the label indices
   from each run's `initial.xml` and reads `*_cells.mat` and
   `*_microenvironment0.mat` with `scipy.io.loadmat`. This makes the analysis
   transparent (no hidden pre-processing) and avoids requiring `pcdl` for the
   demos.

## Running the demos

Prerequisites: a working PhysiCell compiler (`PHYSICELL_CPP` if needed) and an
environment with `numpy`, `scipy`, `matplotlib`, `pandas`:

```bash
python3 -m pip install -r tumor_demos/requirements.txt
```

From the repository root:

```bash
python3 tumor_demos/run_all.py            # all three tasks
python3 tumor_demos/run_all.py --task 1   # one task
```

Raw output is written to `tumor_demos/<task>/results/runs/` and is ignored by
git; the compact deliverables (CSV + PNG) are written to
`tumor_demos/<task>/results/`. After re-running, copy figures into the docs
assets with:

```bash
python3 tutorial/tools/sync_demo_assets.py
```

!!! note "Teaching model, not a clinical calibration"
    Parameters were chosen to be plausible and to make each mechanism visible
    in a few minutes on a laptop/workstation. They are not fitted to
    experimental data. Treat the numbers as a way to learn the workflow and to
    reason about hypotheses, not as biological predictions.

## Reference runtimes (20-core x86_64 macOS, GCC 15, OpenMP)

Task 1: 2-D 194.7 s, 3-D 224.5 s (48 h; 400 vs 8000 microenvironment voxels).
Task 2: six 2-D conditions, 61–90 s each (≈7 min total).
Task 3: four 2-D conditions, 102–193 s each (≈9 min total; the no-treatment
control is the slowest because it reaches 1509 cells in 120 h).
A full sequential `run_all.py` plus analysis takes roughly 20–25 min on the
reference 20-core machine. 3-D is the heaviest case; 2-D tasks with a uniform
neutral substrate use `dt_diffusion = 0.1 min`, while Task 1 needs
`dt_diffusion = 0.01 min` for stable oxygen diffusion.

## Parameter set-up cheat sheet

| If your hypothesis is about... | Change in XML or `user_parameters` | Measure |
| --- | --- | --- |
| Cell proliferation / crowding | `cycle` phase durations, mechanics strengths, initial seeding radius/count | live cells, radius, growth curves |
| Oxygen limitation | oxygen initial/boundary value, diffusion/decay, cell `uptake_rate` | oxygen radial profile, hypoxic fraction |
| Immune killing | T-cell `attack_rate`, `attack_damage_rate`, `attack_duration`, T-cell count, damage repair, `cell_rules.csv` | tumour burden, dead cells, nadir, T-cell contact pattern |
| Drug schedule | `drug_start`, `drug_interval`, `drug_duration`, `drug_kill_rate`, or a PK substrate + rule | burden curve shape, nadir, regrowth time, burden AUC |
| Parameter sensitivity | script a list of values for one parameter and re-run `run_condition` | summary CSV comparison |

Next: start with [Task 1 — spatial growth](spatial-growth.md), then
[Task 2 — immune](immune.md), then [Task 3 — drug scheduling](drug-scheduling.md).

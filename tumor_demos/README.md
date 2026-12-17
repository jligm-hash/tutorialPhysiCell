# Tumor simulation demos (PhysiCell 1.14.2)

Three small, reproducible PhysiCell demos built for teaching how to go from a
biological **hypothesis** to a **configuration + custom code + run script +
quantitative figures**. They reuse the PhysiCell source tree in this repository
and are run on a laptop/desktop with OpenMP.

| Task | Biological question | Model ingredients | Main comparison |
| --- | --- | --- | --- |
| [Task 1 — spatial growth](task1_spatial_growth/README.md) | How does 2-D vs 3-D geometry change growth, morphology and oxygen penetration? | Growing tumour cells, cell mechanics, oxygen diffusion + uptake | 2-D monolayer vs 3-D spheroid over 48 h |
| [Task 2 — tumour + immune](task2_immune/README.md) | Can attacking T cells control a growing tumour? How do T-cell number and attack rate matter? | Tumour cells, migrating T cells, damage → apoptosis cell rule | Tumour only vs 10/25/50 T cells, low/base/high attack rate |
| [Task 3 — drug scheduling](task3_drug_scheduling/README.md) | At the same total drug exposure, does schedule change outcome? | Tumour cells, time-dependent apoptosis hazard from a custom module | No treatment vs continuous vs daily bolus vs metronomic |

> These are **teaching demos**, not calibrated clinical models. Parameter values
> are chosen to be biologically plausible and to run quickly while producing
> clear, interpretable behaviour. Every simulation is deterministic given its
> seed and configuration.

## Quick start

Requirements:

* PhysiCell 1.14.2 source (already in `PhysiCell/` in this repo)
* a GNU `g++` with OpenMP (set `PHYSICELL_CPP` if your compiler has a custom name)
* Python 3.10+ with `numpy`, `scipy`, `matplotlib`, `pandas`:
  `python3 -m pip install -r tumor_demos/requirements.txt`

From the repository root:

```bash
# run everything (compiles the shared module once, then runs all demos)
python3 tumor_demos/run_all.py

# or one task at a time
python3 tumor_demos/run_all.py --task 1
python3 tumor_demos/run_all.py --task 2
python3 tumor_demos/run_all.py --task 3
```

Raw PhysiCell output goes to `tumor_demos/<task>/results/runs/<condition>/`
(gitignored). Each task's `analyze.py` reads the MultiCellDS `.mat` snapshots
directly with `scipy.io.loadmat` (no `pcdl` needed) and writes summary CSVs and
PNG figures to `tumor_demos/<task>/results/`.

To reproduce a single condition manually:

```bash
# 1. compile the shared demo module in .build/tumor_demos/project
python3 -c "import sys; sys.path.insert(0,'tumor_demos'); import common; common.build_demo_binary()"

# 2. edit a generated config and run it from the repository root
./.build/tumor_demos/project tumor_demos/task1_spatial_growth/config/2d/PhysiCell_settings.xml
```

`run.py` in each task is the easiest way to see how a condition is generated
from the base XML: it patches only named `user_parameters` (and a few literal
XML values for sweeps) and sets the output folder.

## How the demos are structured

```
tumor_demos/
├── common.py                 # build once, patch configs, run, read .mat files
├── custom_modules/
│   ├── custom.cpp            # ONE shared C++ module for all three modes
│   └── custom.h
├── requirements.txt
├── run_all.py
├── task1_spatial_growth/
│   ├── config/{2d,3d}/PhysiCell_settings.xml
│   ├── run.py
│   ├── analyze.py
│   └── results/              # committed CSVs + figures; runs/ is gitignored
├── task2_immune/
│   ├── config/PhysiCell_settings.xml
│   ├── config/cell_rules.csv
│   ├── run.py
│   ├── analyze.py
│   └── results/
└── task3_drug_scheduling/
    ├── config/PhysiCell_settings.xml
    ├── run.py
    ├── analyze.py
    └── results/
```

The shared `custom.cpp` chooses its behaviour from the `model_mode`
user parameter:

* `model_mode = 1` (Task 1): places a reproducible central tumour cluster and
  colours cells for snapshots.
* `model_mode = 2` (Task 2): additionally seeds T cells in a ring; sets their
  migration direction toward the tumour centre; the damage → apoptosis rule is
  handled by PhysiCell's XML cell-rule machinery (`cell_rules.csv`).
* `model_mode = 3` (Task 3): switches the tumour apoptosis rate on/off according
  to `drug_start`, `drug_interval`, `drug_duration`, `drug_kill_rate`.

## Reading and editing parameters

Each task's `config/PhysiCell_settings.xml` is the single source of truth for
PhysiCell's built-in phenotype parameters (cell cycle, death, mechanics,
motility, secretion, interactions) and contains comments explaining the key
choices. The custom scheduler / placement values are ordinary
`<user_parameters>` read in `custom.cpp`:

| User parameter | Type | Used in | Meaning |
| --- | --- | --- | --- |
| `model_mode` | int | all | 1 spatial growth, 2 immune, 3 drug |
| `n_tumor_cells` | int | 1, 2, 3 | initial tumour cells in the central cluster |
| `n_immune_cells` | int | 2 | initial T cells in the surrounding ring |
| `seed_radius` | double | 1, 2, 3 | radius of the initial tumour cluster (µm) |
| `immune_ring_inner`, `immune_ring_outer` | double | 2 | inner/outer T-cell seeding radius (µm) |
| `drug_start` | double | 3 | first dose start time (min) |
| `drug_interval`, `drug_duration` | double | 3 | dosing period and on-time per period (min) |
| `drug_kill_rate` | double | 3 | additional apoptosis hazard while drug is active (1/min) |
| `baseline_apoptosis_rate` | double | 3 | background tumour apoptosis hazard (1/min) |
| `random_seed` | int | all | seed for reproducible placement/division |

To design your own experiment: write the hypothesis as a quantitative
comparison, choose which parameters encode it, change them in the XML for a
stable base condition, and use a run script to generate a small sweep (as
`run.py` does). See the tutorial pages under `tutorial/docs/tumor-demos/` for a
step-by-step walkthrough.

## Citations and AI assistance

The demos run on **PhysiCell 1.14.2**. Cite PhysiCell and BioFVM when publishing
results produced with them:

- A Ghaffarizadeh, R Heiland, SH Friedman, SM Mumenthaler, P Macklin,
  *PhysiCell: an Open Source Physics-Based Cell Simulator for Multicellular
  Systems*, PLoS Comput Biol 14(2): e1005991, 2018,
  DOI: [10.1371/journal.pcbi.1005991](https://doi.org/10.1371/journal.pcbi.1005991).
- A Ghaffarizadeh, SH Friedman, P Macklin, *BioFVM: an efficient parallelized
  diffusive transport solver for 3-D biological simulations*, Bioinformatics
  32(8): 1256–1258, 2016,
  DOI: [10.1093/bioinformatics/btv730](https://doi.org/10.1093/bioinformatics/btv730).

See [`tutorial/docs/credits.md`](../tutorial/docs/credits.md) for the other
upstream resources and licences. These demo write-ups and their analyses were
drafted with assistance from OpenAI's GPT (ChatGPT) and reviewed by the
repository author; all simulations, figures and numbers were produced by running
the code in this repository.

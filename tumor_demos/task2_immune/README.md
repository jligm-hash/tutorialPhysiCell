# Task 2 — Tumour growth with attacking T cells

## Hypothesis

T cells seeded in a ring around a tumour migrate toward the tumour centre,
make contact with tumour cells, and deliver damage. The demo asks:

1. Does adding T cells reduce tumour burden compared with tumour-only growth?
2. How does the outcome depend on the **number of T cells** (10, 25, 50)?
3. At fixed T-cell number, how does the outcome depend on the **attack rate**
   (`0.01`, `0.03`, `0.15` /min)?

## Mechanism (XML + cell rule, no custom killing loop)

* **Seeding:** 25 tumour cells in a central cluster (radius 60 µm); T cells in
  a low-discrepancy spiral over an annulus 80–150 µm from the origin.
* **T-cell migration:** `custom.cpp` sets each live T cell's
  `migration_bias_direction` toward the origin at every phenotype update.
  XML motility: speed `4 µm/min`, persistence `10 min`, bias `0.8`. T cells
  have a non-dividing live cycle (`code="5"`, zero phase transition rate).
* **Attack:** defined in the `T cell` cell definition using PhysiCell's
  standard cell-cell interactions:
  * `attack_rate(tumor cell) = 0.03 /min` in the base config,
  * `attack_damage_rate = 1.0 /min`,
  * `attack_duration = 10 min`.
  Cell-cell interactions run every mechanics step (`dt = 0.1 min`), so an
  ongoing attack adds `attack_damage_rate * 0.1 min = 0.1` damage per step
  (1 damage per minute) while it persists; the attack ends stochastically with
  mean lifetime 10 min.
* **Damage repair:** tumour cells have `damage_repair_rate = 0.01 /min`
  (applied once per 6 min phenotype step as
  `damage /= 1 + dt * repair_rate`), so a single sustained attack can push
  damage toward the killing threshold while brief contacts do not.
* **Damage → apoptosis rule:** `config/cell_rules.csv` contains the same
  steep-Hill rule used by the bundled `immune_function` sample:

  ```csv
  tumor cell,damage,increases,apoptosis,9e9,30,100,0
  ```

  Once damage reaches roughly 30, the apoptosis rate becomes enormous
  (~9e9 /min), so the cell enters apoptosis at the next phenotype check.
* **T-cell clearance:** `other_dead_phagocytosis_rate = 0.01 /min` lets T cells
  ingest dead tumour cells slowly; this keeps the dead-cell population from
  dominating the final snapshots.
* **Oxygen:** present as a uniform neutral substrate (uptake 0, decay 0,
  tiny diffusion coefficient 1.0) so the microenvironment XML stays in the
  standard template form; it plays no role in this task. Because the field is
  uniform, `dt_diffusion` is raised to 0.1 min (equal to `dt_mechanics`) to
  make the demo run ~10x faster without changing cell mechanics or rules.
* **Setup:** 2-D domain `[-200, 200]` µm, 20 µm voxels, 72 h (4320 min),
  full snapshots every 60 min, `random_seed = 12345`.

## Conditions run by `run.py`

| Condition | T cells | Attack rate (/min) | Purpose |
| --- | --- | --- | --- |
| `tumor_only` | 0 | — | Negative control |
| `immune_n10` | 10 | 0.03 | Low T-cell dose |
| `immune_n25` | 25 | 0.03 | Reference dose |
| `immune_n50` | 50 | 0.03 | High T-cell dose |
| `immune_n25_low_attack` | 25 | 0.01 | Weak attack |
| `immune_n25_high_attack` | 25 | 0.15 | Strong attack |

`run.py` patches `n_immune_cells` in the shared base XML and replaces the
single T-cell `attack_rate` value for the attack sweep.

## Files and outputs

```
task2_immune/
├── config/PhysiCell_settings.xml   # two cell definitions + rules enabled
├── config/cell_rules.csv           # damage -> apoptosis CHBG rule
├── run.py
├── analyze.py
└── results/
    ├── task2_timeseries.csv        # live/dead tumour + T cells per snapshot
    ├── task2_summary.csv           # endpoints, nadir, reduction vs control
    └── figures/
        ├── task2_burden_curves.png
        └── task2_spatial_snapshots.png
```

Run from the repository root:

```bash
python3 tumor_demos/run_all.py --task 2
```

## Results (included run)

| Condition | Final live tumour | Final dead tumour | Live T cells | Reduction vs tumour-only | Lowest live tumour (time) |
| --- | ---: | ---: | ---: | ---: | ---: |
| tumour only | 266 | 0 | 0 | 0% | 25 (t = 0) |
| 10 T cells (attack 0.03) | 97 | 9 | 10 | 63.5% | 19 at 13 h (780 min) |
| 25 T cells (attack 0.03) | 9 | 4 | 25 | 96.6% | 9 at 70 h (4200 min) |
| 50 T cells (attack 0.03) | 0 | 0 | 50 | 100% | 0 at 20 h (1200 min) |
| 25 T cells (attack 0.01) | 110 | 15 | 25 | 58.7% | 21 at 13 h (780 min) |
| 25 T cells (attack 0.15) | 0 | 0 | 25 | 100% | 0 at 21 h (1260 min) |

The T-cell dose response is clear: at fixed attack rate (0.03 /min), 10 T cells
reduced the 72 h live tumour burden from 266 to 97 (63.5% reduction), 25 T cells
to 9 (96.6%), and 50 T cells eradicated the live tumour (100% reduction; the
lowest count of zero is reached at 20 h). At fixed T-cell number (25), lowering
the attack rate to 0.01 /min left 110 live tumour cells (58.7% reduction),
whereas raising it to 0.15 /min eradicated the tumour by 21 h.

The transient minimum in the 10-cell and low-attack arms (19–21 live cells
around 13 h) is followed by escape/regrowth as the remaining tumour cells
continue to divide; the 25-cell base arm stays controlled (9 live cells at 70 h),
and the 50-cell/high-attack arms clear the tumour early. These are discrete,
finite-size simulations with a deliberately steep damage → apoptosis rule, so
the exact percentages depend on the chosen attack/damage parameters; the
qualitative dose–response and the immune-escape window are the teaching points.

## How to read the analysis

* **`tumor_live`** counts tumour cells with `dead == 0`; **`tumor_dead`** counts
  tumour cells flagged dead (apoptotic, before lysis). `immune_live` counts
  live T cells.
* **Reduction vs control** is computed at the final time as
  `1 - final_tumor_live(condition) / final_tumor_live(tumor_only)`.
* **Nadir** is the minimum live tumour count over the run; if a treated tumour
  is controlled early, `min_tumor_live` and `time_of_min_tumor_live_min` show
  whether it later escapes.
* Spatial snapshots at 24 h and 72 h make the mechanism visible: T cells move
  from the outer ring into the tumour cluster, and dead (grey) tumour cells
  appear around attacked regions.

## Extending the demo

* Add T-cell exhaustion (e.g. a transformation rule or death rate after
  cumulative attack time) to study escape.
* Give tumour cells an immunogenicity or antigen-loss parameter by changing the
  `immunogenicity` values in the XML (or add a rule that lowers the attack
  effect over time).
* Replace the ring seeding with a vessel-like source or periodic T-cell influx
  via a custom rule; compare with the one-shot ring used here.
* This is a qualitative educational model: the steep Hill rule makes killing
  switch-like near damage = 30, and parameters are chosen for a clear demo
  rather than fitted to data.

## References and AI assistance

- A Ghaffarizadeh, R Heiland, SH Friedman, SM Mumenthaler, P Macklin,
  *PhysiCell: an Open Source Physics-Based Cell Simulator for Multicellular
  Systems*, PLoS Comput Biol 14(2): e1005991, 2018,
  DOI: [10.1371/journal.pcbi.1005991](https://doi.org/10.1371/journal.pcbi.1005991)
  (this demo uses PhysiCell 1.14.2).
- A Ghaffarizadeh, SH Friedman, P Macklin, *BioFVM: an efficient parallelized
  diffusive transport solver for 3-D biological simulations*, Bioinformatics
  32(8): 1256–1258, 2016,
  DOI: [10.1093/bioinformatics/btv730](https://doi.org/10.1093/bioinformatics/btv730).
- The damage → apoptosis rule follows the `immune_function` sample project
  bundled with the PhysiCell 1.14.2 release.
- Full citation and licence list:
  [`tutorial/docs/credits.md`](../../tutorial/docs/credits.md).

This write-up was drafted with assistance from OpenAI's GPT (ChatGPT) and
reviewed by the repository author; the configurations, figures and numbers come
from runs in this repository.

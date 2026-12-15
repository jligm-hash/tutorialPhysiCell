# Task 2 — Tumour growth with attacking T cells

## Hypothesis

A growing tumour cluster is surrounded by T cells. T cells migrate toward the
tumour centre, attack cells they contact, and deliver damage that triggers
apoptosis once a threshold is crossed. The demo tests two hypotheses:

1. **T-cell dose:** increasing the number of T cells (0, 10, 25, 50) reduces
   tumour burden relative to tumour-only growth.
2. **Attack strength:** at fixed T-cell number (25), increasing the per-cell
   attack rate (`0.01`, `0.03`, `0.15` /min) increases tumour control.

## Mechanism: XML phenotype + cell rule + small custom function

* **Initial condition (`custom.cpp` → `setup_tissue`):** 25 tumour cells in a
  central low-discrepancy spiral disk (radius 60 µm); T cells on a
  low-discrepancy spiral in an annulus 80–150 µm from the centre.
* **T-cell homing (`phenotype_function`, mode 2):** each live T cell points
  its `migration_bias_direction` toward the origin every phenotype step.
  Motility in XML: speed 4 µm/min, persistence 10 min, bias 0.8, 2-D.
* **T-cell cycle/death:** non-dividing live cycle (`cycle code="5"`, phase
  transition 0 → 0 rate 0); apoptosis death rate 0 so T cells persist for the
  72 h demo.
* **Attack (`T cell` cell definition → `<cell_interactions>`):**
  `attack_rate(tumor cell) = 0.03 /min`, `attack_damage_rate = 1.0 /min`,
  `attack_duration = 10 min`. Animations are not needed: PhysiCell's standard
  cell-cell interaction code runs every mechanics step (`dt = 0.1 min`), so an
  active attack adds `1.0 × 0.1 = 0.1` damage per mechanics step to the target;
  the attack ends stochastically with mean duration 10 min.
* **Damage repair:** tumour `damage_repair_rate = 0.01 /min` (applied once per
  6 min phenotype step as `damage /= 1 + dt × repair_rate`), so damage
  accumulates only under sustained attack.
* **Damage → apoptosis (`config/cell_rules.csv`):**

  ```csv
  tumor cell,damage,increases,apoptosis,9e9,30,100,0
  ```

  This is the same steep Hill rule pattern as the bundled `immune_function`
  sample project. Damage below 30 gives negligible apoptosis; near 30 the rate
  jumps to the max (9e9 /min), so the cell dies at the next phenotype check.
* **Other settings:** 2-D domain `[-200, 200]` µm, 20 µm voxels, 72 h
  (4320 min), snapshots every 60 min, `random_seed = 12345`. A uniform neutral
  oxygen substrate is kept only to retain the standard XML form; because it is
  uniform, `dt_diffusion = 0.1 min` for speed without changing mechanics.

## Conditions

| Condition | T cells | Attack rate (/min) |
| --- | ---: | ---: |
| `tumor_only` | 0 | n/a |
| `immune_n10` | 10 | 0.03 |
| `immune_n25` | 25 | 0.03 |
| `immune_n50` | 50 | 0.03 |
| `immune_n25_low_attack` | 25 | 0.01 |
| `immune_n25_high_attack` | 25 | 0.15 |

`run.py` patches `n_immune_cells` and the single `<attack_rate name="tumor cell">`
value in the base XML for each condition.

## How to run

```bash
python3 tumor_demos/run_all.py --task 2
```

Outputs: `results/task2_timeseries.csv`, `results/task2_summary.csv`, and
figures `task2_burden_curves.png` and `task2_spatial_snapshots.png`.

## Reference results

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

![Tumour burden and T-cell dynamics](../assets/tumor-demos/task2_burden_curves.png)

![Final spatial snapshots](../assets/tumor-demos/task2_spatial_snapshots.png)

## Reading the results

* `tumor_live` = tumour cells not flagged dead; `tumor_dead` = apoptotic dead
  cells before removal; `immune_live` = live T cells.
* `final_live_ratio_vs_tumor_only` and `tumor_reduction_pct_vs_tumor_only`
  compare each arm to the tumour-only control at 72 h.
* `min_tumor_live` / `time_of_min_tumor_live_min` show the lowest burden and
  whether the tumour later escapes.
* The spatial figure shows the mechanism: T cells start in the outer ring and
  migrate into the cluster; grey dead tumour cells appear where attacks succeed.
* The steep Hill rule makes killing threshold-like. That is useful for a clear
  demo but it is a qualitative model—if you fit to data, replace it with
  experimentally motivated damage/killing parameters.

## Try it

* Add T-cell exhaustion: a rule that converts long/stimulated T cells into a
  non-attacking state, or give T cells a death rate after a delay; compare
  whether the tumour escapes.
* Change `attack_damage_rate`, `attack_duration`, or tumour `damage_repair_rate`
  and see how the dose–response shifts.
* Replace the uniform T-cell ring with continuous recruitment from a boundary
  or vessel-like source in `custom_function`.

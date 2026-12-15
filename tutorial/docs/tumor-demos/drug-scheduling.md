# Task 3 — Drug scheduling at equal cumulative exposure

## Hypothesis

Give the same **total drug exposure** in three different time patterns:

* **continuous:** constant low apoptosis hazard after 6 h;
* **intermittent bolus:** short high-hazard daily pulses separated by long
  regrowth windows;
* **metronomic:** frequent, moderate pulses.

Question: at equal cumulative hazard (AUC = 4.0), how do schedule-dependent
differences appear in tumour burden, nadir depth, and time to regrowth or
recovery? Compared with a **no-treatment** control.

## Model set-up

The tumour cell definition is the stock template cell with baseline apoptosis
`5.31667e-5 /min`. The custom module (`custom.cpp`, mode 3) sets the tumour
apoptosis rate each phenotype step:

```text
apoptosis_rate(t) = baseline_apoptosis_rate
                  + drug_kill_rate  if drug is active at t
drug active  ⇔  t ≥ drug_start
                and (t − drug_start) mod drug_interval < drug_duration
```

For continuous dosing, setting `drug_interval == drug_duration` means active
whenever `t ≥ drug_start`. All arms start at `drug_start = 360 min` (6 h) and
run to 7200 min (120 h). `run.py` computes the peak rate for each schedule so
that

```text
AUC = ∫ drug_kill_rate(t) dt = 4.0
```

| Condition | Interval | Duration | Total active time | Peak kill rate (/min) | AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| `no_treatment` | 1440 min | 180 min | 0 min | 0 | 0 |
| `continuous` | 1440 | 1440 | 6840 min | 0.0005848 | 4.0 |
| `intermittent_bolus` | 1440 | 180 | 900 min | 0.0044444 | 4.0 |
| `metronomic` | 360 | 120 | 2280 min | 0.0017544 | 4.0 |

Other settings: 2-D domain `[-200, 200]` µm, 20 µm voxels, 25 initial tumour
cells (spiral disk radius 60 µm), snapshots every 60 min, `random_seed = 12345`.
Oxygen is a uniform neutral substrate (diffusion 1.0, uptake 0, decay 0) so
this task isolates scheduling from oxygen gradients; `dt_diffusion = 0.1 min`
is used for speed since diffusion is uniform. No cell rules are enabled—the
custom `phenotype_function()` is the only drug code.

## How to run

```bash
python3 tumor_demos/run_all.py --task 3
```

Outputs: `results/task3_timeseries.csv`, `results/task3_summary.csv`,
`task3_schedules.png` (hazard and cumulative exposure), and
`task3_growth_curves.png` (burden and final live/dead composition).

## Reference results

| Condition | Peak kill rate (/min) | Active time (min) | Final live | Final dead | Nadir (time) | Burden AUC (cells·min) | Regrowth to 2× nadir | Recovery to initial 25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no treatment | 0 | 0 | 1509 | 29 | 25 at t = 0 | 2,454,000 | — | — |
| continuous | 0.000585 | 6840 | 28 | 11 | 21 at 89 h (5340 min) | 194,190 | never | 96 h (5760 min) |
| intermittent bolus | 0.004444 | 900 | 8 | 0 | 4 at 57 h (3420 min) | 78,270 | 75 h (4500 min) | never |
| metronomic | 0.001754 | 2280 | 18 | 1 | 13 at 38 h (2280 min) | 131,190 | never | never |

All treated arms received the same cumulative exposure (AUC = 4.0) and were
compared with an untreated control that grew from 25 to 1509 live tumour cells
in 120 h. Every treated schedule strongly suppressed the tumour, but their
trajectories differed:

* **Intermittent bolus** produced the deepest nadir (4 live cells at 57 h) and
  a clear regrowth phase: live cells reached 2× the nadir at 75 h. It ended
  with the lowest final live burden (8 cells) and no dead cells left in this
  snapshot. The large pulses (peak hazard 0.00444 /min) rapidly reduce the
  population during each 180 min on-window, while long off-windows allow
  partial regrowth.
* **Continuous** dosing applied the smallest hazard (0.000585 /min) for the
  whole 6840 min treatment window. Burden declined slowly to a nadir of 21
  cells at 89 h, then crept back to 25 at 96 h and 28 at 120 h (no 2× regrowth
  was reached). The smooth hazard gives a much flatter trajectory than the
  daily pulses.
* **Metronomic** dosing (19 pulses of 120 min every 360 min) reached a nadir
  of 13 cells earlier (38 h) and ended with 18 live and 1 dead cell; it stayed
  below 2× nadir and below the initial count without a pronounced escape.
* **Equal AUC ≠ identical outcome.** All treated arms have the same integrated
  hazard, but timing, crowding and stochastic cell death make the trajectories
  and final burdens different in this finite-size demo. In particular,
  intermittent dosing shows the classic *deep nadir → regrowth* signature,
  while continuous dosing gives the smoothest suppression. These differences
  are model-specific (density-dependent growth, discrete cells, a single
  schedule choice) and should not be read as a clinical ranking.

![Dosing schedules and cumulative exposure](../assets/tumor-demos/task3_schedules.png)

![Tumour burden and final composition](../assets/tumor-demos/task3_growth_curves.png)

## Reading the metrics

| Column | Meaning |
| --- | --- |
| `peak_kill_rate_per_min` | Extra apoptosis hazard while drug is on |
| `total_active_time_min` | Total minutes drug is on in `[drug_start, max_time]` |
| `cumulative_exposure_auc` | `peak_kill_rate × total_active_time` (4.0 for every treated arm) |
| `final_live`, `final_dead`, `final_total` | Tumour composition at 120 h |
| `nadir_live`, `time_of_nadir_min` | Minimum live count and when it occurs |
| `live_tumor_auc_cells_min` | Time-integrated live burden (trapezoid rule) |
| `regrowth_time_min` | First post-nadir time live cells reach `2 × max(nadir, 1)`; `NaN` if never |
| `recovery_to_initial_time_min` | First post-nadir time live cells reach the initial 25; `NaN` if never |

## Try it

* Change `AUC` in `run.py` (for example to 2, 6, or 8). At lower exposure,
  intermittent arms may escape during off-periods; at higher exposure,
  continuous dosing may eradicate the tumour.
* Add a resistant subpopulation: define a second tumour cell type with a lower
  `drug_kill_rate` in its custom data and switch the schedule—does intermittent
  dosing accelerate resistance?
* Replace the direct hazard with a drug concentration field (diffusion, decay,
  uptake) plus a cell rule, which adds a pharmacokinetic layer to the same
  scheduling question.

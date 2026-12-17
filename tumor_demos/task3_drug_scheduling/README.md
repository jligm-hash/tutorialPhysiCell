# Task 3 — Drug scheduling at equal cumulative exposure

## Hypothesis

At the **same total drug exposure** (same AUC = integral of drug-induced
apoptosis hazard over time), schedule can still matter:

* **continuous** dosing exposes the tumour to a constant low hazard;
* **intermittent bolus** (daily) gives short very high hazards separated by
  long regrowth windows;
* **metronomic** dosing gives frequent moderate pulses.

Expected qualitative signatures: continuous suppresses the tumour steadily;
intermittent bolus produces an early nadir followed by regrowth between doses
(and possibly a second response); metronomic sits between them. Whether this
holds quantitatively is exactly what the demo measures.

## Model design

Only one cell type (`tumor cell`) is simulated. Its background apoptosis rate
is `baseline_apoptosis_rate = 5.31667e-5 /min` from the template. While the
drug is active, `custom.cpp` (mode 3) adds `drug_kill_rate`:

```text
apoptosis_rate(t) = baseline + drug_kill_rate * 1[ drug active at t ]
drug active when t >= drug_start and ((t - drug_start) mod drug_interval) < drug_duration
```

For continuous dosing, `drug_interval == drug_duration` makes the drug active
whenever `t >= drug_start`. All treated arms start at `drug_start = 360 min`
(6 h), run to 7200 min (120 h), and receive the same cumulative exposure:

```text
AUC = integral of drug_kill_rate(t) dt = 4.0   (dimensionless)
peak drug_kill_rate = AUC / total_active_time
```

| Condition | Interval (min) | Duration (min) | Active time (min) | Peak kill rate (/min) | Cumulative AUC |
| --- | --- | --- | --- | --- | --- |
| `no_treatment` | 1440 | 180 | 0 | 0 | 0 |
| `continuous` | 1440 | 1440 | 6840 | 0.0005848 | 4.0 |
| `intermittent_bolus` | 1440 | 180 | 900 | 0.0044444 | 4.0 |
| `metronomic` | 360 | 120 | 2280 | 0.0017544 | 4.0 |

Other settings: 2-D domain `[-200, 200]` µm, 20 µm voxels; 25 initial tumour
cells (spiral disk radius 60 µm); stock template cycle; full snapshots every
60 min; `random_seed = 12345`; oxygen is present as a neutral uniform substrate
(diffusion 1.0, uptake 0, decay 0) so drug effects are isolated from oxygen
gradients; `dt_diffusion = 0.1 min` for speed since the field is uniform. No
cell rules are enabled in this task; the drug effect is entirely in
`phenotype_function()`.

## Files and outputs

```
task3_drug_scheduling/
├── config/PhysiCell_settings.xml   # base config; drug user_parameters at bottom
├── run.py                          # computes peak kill rates for equal AUC
├── analyze.py
└── results/
    ├── task3_timeseries.csv        # live/dead/total tumour per snapshot
    ├── task3_summary.csv           # nadir, regrowth, AUC, final composition
    └── figures/
        ├── task3_schedules.png     # dosing hazard + cumulative exposure
        └── task3_growth_curves.png # burden curves + final composition
```

Run from the repository root:

```bash
python3 tumor_demos/run_all.py --task 3
```

## Results (included run)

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

## Metrics in `task3_summary.csv`

* `peak_kill_rate_per_min`: additional apoptosis hazard while drug is on.
* `total_active_time_min`: total minutes drug is on between `drug_start` and
  `max_time`.
* `cumulative_exposure_auc`: `peak_kill_rate * total_active_time`; exactly 4.0
  for each treated arm by construction.
* `final_live`, `final_dead`, `final_total`: tumour composition at 120 h.
* `nadir_live`, `time_of_nadir_min`: lowest live count and when it occurs.
* `live_tumor_auc_cells_min`: time-integrated live burden (trapezoid rule).
* `regrowth_time_min`: first snapshot after the nadir where live cells reach
  `2 * max(nadir, 1)`; `NaN` if never reached (sustained suppression).
* `recovery_to_initial_time_min`: first snapshot after the nadir where live
  cells return to the initial count of 25; `NaN` if not reached.

## Extending the demo

* Change `AUC` in `run.py` (e.g. 2, 6, 8) to see when continuous dosing
  eradicates the tumour or when intermittent escape occurs.
* Add a drug-resistant subpopulation (a second tumour cell definition with a
  lower kill rate or a mutation rule) to study schedule-dependent resistance.
* Add a pharmacokinetic profile (decay/gradient) using a microenvironment
  variable and a cell rule such as `tumor cell, drug, increases, apoptosis, ...`
  instead of the direct on/off hazard used here.
* Because this task applies a hazard directly to apoptosis, it is a clean
  scheduling demo, not a pharmacokinetic/pharmacodynamic model. Document any
  translation to a real drug carefully.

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
- Full citation and licence list:
  [`tutorial/docs/credits.md`](../../tutorial/docs/credits.md).

This write-up was drafted with assistance from OpenAI's GPT (ChatGPT) and
reviewed by the repository author; the configurations, figures and numbers come
from runs in this repository.

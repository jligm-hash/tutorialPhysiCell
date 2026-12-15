# 2. Build and run the default simulation

From `~/src/PhysiCell`:

```bash
make template     # load the stock "template" sample project
make -j8          # compile -> ./project  (use -j with your CPU count)
./project         # simulate 5 days with default settings
```

`make template` copies the sample project's `main.cpp`, `config/` and `custom_modules/`
over the working tree (originals are kept as `*-backup.*`). Together with the default
`config/PhysiCell_settings.xml` this is the simplest growth model: cells grow, divide and
push on each other in a 2-D domain, with **no user settings changed**.

## What the run produces

| Quantity | Reference value |
| --- | --- |
| Simulated time | 7200 min (5 days) |
| Snapshot interval | 60 min |
| MultiCellDS snapshots (`output/output*.xml` + `_cells.mat`) | 121 |
| Cells at t = 0 | 5 |
| Cells at t = 7200 min | 291 |
| Wall time (20-core x86_64 macOS, `g++-15`, OpenMP) | ≈ 2 min 33 s |

The console prints progress at every save interval and ends with
`Total simulation runtime`. Results are written to `output/`: `output00000000.xml` …
`output00000120.xml`, matching `*_cells.mat`, `*_microenvironment0.mat`, `final.svg`,
and the `snapshot*.svg` files.

## Optional: quick visual check

If ImageMagick and FFmpeg were installed in step 1:

```bash
make jpeg     # SVG snapshots -> JPG
make gif      # animated GIF -> output/out.gif
make movie    # MP4 movie      -> output/out.mp4
```

Useful Make targets: `make reset` returns to a clean PhysiCell tree, `make clean` removes
compiled objects, and `make data-cleanup` clears `output/`.

Next: turn `output/` into a [growth curve](growth-curve.md).

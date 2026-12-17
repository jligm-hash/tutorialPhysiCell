# PhysiCell 1.14.2 — local installation

Guided tutorial site: **<https://jligm-hash.github.io/tutorialPhysiCell/>**
(source in [`tutorial/`](tutorial/), docs for humans and AI agents).
The site also includes [three tumor simulation demos](https://jligm-hash.github.io/tutorialPhysiCell/tumor-demos/)
(2-D vs 3-D spatial growth, tumor + attacking T cells, and drug scheduling);
all demo code, configs and analysed results are in [`tumor_demos/`](tumor_demos/).

Installed following the PhysiCell workshop setup guide
(<https://github.com/physicell-training/ws2023/tree/main/setup>,
"Setup PhysiCell on Apple"), using the latest release
(<https://github.com/MathCancer/PhysiCell/releases/tag/1.14.2>).

## Layout

| Path | Purpose |
| --- | --- |
| `PhysiCell/` | PhysiCell source tree + compiled `project` executable (template sample loaded) |
| `PhysiCell/output/` | Simulation results from the verification run (`initial.svg`, `final.svg`, `out.gif`, `out.mp4`, ...) |
| `download/` | `PhysiCell.zip` (v1.14.2), `get_physicell.py`, macOS setup PDF |
| `tutorial/` | MkDocs Material tutorial site (published to GitHub Pages) |
| `tumor_demos/` | Three runnable PhysiCell tumor demos (configs, shared custom module, run/analysis scripts, figures) |

## Toolchain

* Homebrew GCC 15.2.0 (`g++-15`) — as recommended by the workshop guide.
* ImageMagick (`magick`) — `make jpeg`, `make gif`.
* FFmpeg (`ffmpeg`) — `make movie`.
* OpenMP via GCC's `libgomp` (linked and confirmed at runtime).

### macOS linker workaround

Homebrew GCC ships a linker that cannot parse the `!tapi-tbd` stubs in recent
macOS SDKs, which breaks linking against `libSystem`. A thin wrapper makes GCC
use Apple's `/usr/bin/ld` instead:

* `~/.local/bin/g++-15-physicell` → `g++-15 -B$HOME/.local/lib/physicell-ld`
* `~/.local/lib/physicell-ld/ld` → symlink to `/usr/bin/ld`

`~/.zshenv` contains the variable expected by the PhysiCell Makefile:

```sh
export PHYSICELL_CPP=g++-15-physicell
```

## Usage

```sh
cd PhysiCell

make reset            # return to a clean PhysiCell state
make template         # load a sample project (or: make cancer-immune-sample)
make -j8              # compile -> ./project
./project             # run the simulation

make jpeg             # SVG snapshots -> JPG
make gif              # -> output/out.gif
make movie            # -> output/out.mp4
```

`make clean` removes objects/executable, `make data-cleanup` clears `output/`.

Newer releases can be fetched with `python3 download/get_physicell.py`, or via
`make upgrade` inside the PhysiCell tree.

## Tumor simulation demos

From the repository root, install the Python analysis packages once and run all
three demos:

```sh
python3 -m pip install -r tumor_demos/requirements.txt
python3 tumor_demos/run_all.py            # or --task 1 / 2 / 3
```

Each task has a `README.md` with its hypothesis, parameter setup, how to run,
and reference results; raw simulation output is written to
`tumor_demos/<task>/results/runs/` (gitignored) and summary CSVs/figures to
`tumor_demos/<task>/results/`. See the published walkthrough at
<https://jligm-hash.github.io/tutorialPhysiCell/tumor-demos/>.

## Citations

This repository uses PhysiCell 1.14.2 and its tutorial/tooling resources. If you
use PhysiCell or results produced with it, cite the original work:

1. **PhysiCell** — A Ghaffarizadeh, R Heiland, SH Friedman, SM Mumenthaler,
   P Macklin. *PhysiCell: an Open Source Physics-Based Cell Simulator for
   Multicellular Systems.* PLoS Comput Biol 14(2): e1005991, 2018.
   DOI: [10.1371/journal.pcbi.1005991](https://doi.org/10.1371/journal.pcbi.1005991).
   Version 1.14.2: <https://github.com/MathCancer/PhysiCell/releases/tag/1.14.2>;
   project website: <http://physicell.org>.
2. **BioFVM** (diffusive transport solver bundled with PhysiCell) —
   A Ghaffarizadeh, SH Friedman, P Macklin. *BioFVM: an efficient parallelized
   diffusive transport solver for 3-D biological simulations.* Bioinformatics
   32(8): 1256–1258, 2016.
   DOI: [10.1093/bioinformatics/btv730](https://doi.org/10.1093/bioinformatics/btv730).
3. **PhysiCell Data Loader (`pcdl`)** — E Bucher et al. *pcdl:
   platform-independent, pip-installable interface to load PhysiCell output into
   python3.* Zenodo, 2023.
   DOI: [10.5281/zenodo.8176399](https://doi.org/10.5281/zenodo.8176399);
   source: <https://github.com/elmbeech/physicelldataloader>.
4. **PhysiCell training and citing guidance** — project site:
   <http://physicell.org>; training:
   <https://physicell.org/Training.html>; how to cite:
   <https://physicell.org/Citing_PhysiCell.html>. The installation procedure
   follows the `physicell-training/ws2023` setup guide:
   <https://github.com/physicell-training/ws2023/tree/main/setup>.

Full citation wording, version numbers and licence texts for all upstream
projects and tools are collected in
[`tutorial/docs/credits.md`](tutorial/docs/credits.md) (published at
<https://jligm-hash.github.io/tutorialPhysiCell/credits/>).

## AI-assisted writing

Parts of the documentation in this repository — these README files, the
tutorial pages, and the tumor-demo write-ups — were drafted with assistance from
OpenAI's GPT (ChatGPT) and reviewed and edited by the repository author. All
code, configurations, simulations, figures and numerical results were generated
and checked by running the models in this repository. AI-assisted text is not a
substitute for the cited primary sources.

# PhysiCell 1.14.2 — local installation

Guided tutorial site: **<https://jligm-hash.github.io/tutorialPhysiCell/>**
(source in [`tutorial/`](tutorial/), docs for humans and AI agents).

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

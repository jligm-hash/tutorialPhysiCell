# Citations & licences

PhysiCell and this tutorial build on open-source work. If you publish results obtained
with PhysiCell, cite the original papers. Licence texts ship inside the PhysiCell release
under `licenses/` (in the unpacked tree: `~/src/PhysiCell/licenses/`).

## PhysiCell — BSD 3-Clause

- **Source**: [github.com/MathCancer/PhysiCell](https://github.com/MathCancer/PhysiCell) —
  release **1.14.2**, <https://github.com/MathCancer/PhysiCell/releases/tag/1.14.2>
- **Licence**: BSD 3-Clause. Licence text: `licenses/PhysiCell.txt` in the release
  (Copyright © 2016–2021, Paul Macklin and the PhysiCell Project).
- **Citation** (from the release's `CITATION.txt`):

    > A Ghaffarizadeh, R Heiland, SH Friedman, SM Mumenthaler, and P Macklin, PhysiCell:
    > an Open Source Physics-Based Cell Simulator for Multicellular Systems, PLoS Comput.
    > Biol. 14(2): e1005991, 2018. DOI: [10.1371/journal.pcbi.1005991](https://doi.org/10.1371/journal.pcbi.1005991)

  Suggested wording: *"We implemented and solved the model using PhysiCell (Version 1.14.2) [1]."*

## BioFVM — BSD 3-Clause

- Bundled with PhysiCell in `BioFVM/`; licence text: `licenses/BioFVM.txt` (BSD 3-Clause).
- **Citation** (from `CITATION.txt`):

    > A Ghaffarizadeh, SH Friedman, and P Macklin, BioFVM: an efficient parallelized
    > diffusive transport solver for 3-D biological simulations, Bioinformatics 32(8):
    > 1256–8, 2016. DOI: [10.1093/bioinformatics/btv730](https://doi.org/10.1093/bioinformatics/btv730)

## Bundled third-party code in the PhysiCell release

| Component | Licence | Licence text in the release |
| --- | --- | --- |
| pugixml (XML parser, `BioFVM/pugixml.*`) | MIT | `licenses/pugixml.txt` |
| MaBoSS (used by the PhysiBoSS add-on) | BSD 3-Clause | `licenses/MaBoSS.txt` |

## PhysiCell project resources — training and citing

- Project website: <http://physicell.org>
- How to cite PhysiCell: <https://physicell.org/Citing_PhysiCell.html>
- Training material: <https://physicell.org/Training.html>

## Workshop setup material — MIT

- [github.com/physicell-training/ws2023](https://github.com/physicell-training/ws2023),
  directory [`setup/`](https://github.com/physicell-training/ws2023/tree/main/setup) —
  MIT License. Source of the download procedure used in step 1:
  `setup/get_physicell.py` and `setup/physicell_setup_poweruser_apple_v20250227a.pdf`.

## PhysiCell Data Loader (`pcdl`) — BSD 3-Clause

- [github.com/elmbeech/physicelldataloader](https://github.com/elmbeech/physicelldataloader)
  by Elmar Bucher and contributors; PyPI package `pcdl` (used here: 4.0.5,
  `License-Expression: BSD-3-Clause` in the wheel metadata).
- **Citation** (from the project's `README`):

    > E Bucher, P Wall, H Rocha, F Kurtoglu, J Eng, A Sundus, J Metzcar, R Arroya,
    > R Heiland, and P Macklin, elmbeech/physicelldataloader: pcdl
    > platform-independent, pip-installable interface to load PhysiCell
    > agent-based modeling framework output into python3, Zenodo, 2023.
    > DOI: [10.5281/zenodo.8176399](https://doi.org/10.5281/zenodo.8176399)

- Python dependencies installed alongside it: pandas (BSD 3-Clause), NumPy
  (BSD 3-Clause), matplotlib (Matplotlib License, PSF-based).

## Site and optional tools

- **Material for MkDocs** — MIT — [github.com/squidfunk/mkdocs-material](https://github.com/squidfunk/mkdocs-material) (v9.7.7)
- **MkDocs** — BSD 2-Clause — [github.com/mkdocs/mkdocs](https://github.com/mkdocs/mkdocs)
- **GNU GCC** (Homebrew `gcc`) — GPL-3.0 with the GCC Runtime Library Exception — <https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html>
- **ImageMagick** (optional, `make jpeg`/`make gif`) — ImageMagick License (Apache-2.0 based) — <https://imagemagick.org/script/license.php>
- **FFmpeg** (optional, `make movie`) — LGPL-2.1+ / GPL-2.0+ depending on build — <https://ffmpeg.org/legal.html>

## Citing this tutorial

If you reference the tutorial itself, link the repository and the published
site, and note which PhysiCell version you used:

- Repository: <https://github.com/jligm-hash/tutorialPhysiCell>
- Tutorial site: <https://jligm-hash.github.io/tutorialPhysiCell/>
- PhysiCell version used here: **1.14.2**

## AI-assisted writing

Parts of this tutorial — including the README files, the page text and the
tumor-demo write-ups — were drafted with assistance from OpenAI's GPT (ChatGPT)
and reviewed and edited by the repository author. All commands, code, simulation
outputs and figures were generated and checked by running them locally. The
AI-assisted text is intended to explain and point to the cited primary sources,
not to replace them.

## Tutorial content

Unless noted otherwise, the tutorial text on this site is licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and its code snippets
(the scripts and shell commands) under the [MIT License](https://opensource.org/license/mit).
You are free to reuse and adapt them with attribution to this tutorial and to the
upstream projects listed above.

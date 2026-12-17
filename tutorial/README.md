# PhysiCell Tutorial

Documentation site (MkDocs Material) that walks a human or an AI agent from installing
PhysiCell **1.14.2** to a first **growth curve**, using the stock `template` project with
default settings.

## Pages

| Page | Content |
| --- | --- |
| `docs/index.md` | Overview, prerequisites, roadmap |
| `docs/install.md` | Download release 1.14.2, compiler setup (macOS / Linux / Windows tabs) |
| `docs/run.md` | `make template && make -j8 && ./project` and what the run produces |
| `docs/growth-curve.md` | `pcdl` + matplotlib growth-curve script and result figure |
| `docs/for-ai.md` | Entry points for AI agents and a copyable agent checklist |
| `docs/credits.md` | Citations and licence paths (PhysiCell, BioFVM, pcdl, tooling) |

## AI-friendly features

- **Copy button on every code block** (Material for MkDocs `content.code.copy`).
- **Copy page for AI** button under each title: copies the page's raw Markdown.
  `hooks.py` writes `<page>/index.md` next to every rendered `index.html`.
- **`docs/llms.txt`** (index, llmstxt.org convention) and **`docs/llms-full.txt`**
  (entire tutorial as plain Markdown), served at the site root.

Regenerate the llms files after editing any page:

```bash
python3 tools/build_llms.py
```

## Build locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs build --strict          # output in site/
mkdocs serve                   # http://127.0.0.1:8000
```

## Publish to GitHub Pages

This repository deploys the site automatically:

1. Repository **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. The root workflow `.github/workflows/pages.yml` builds `tutorial/` with
   `mkdocs build --strict` and deploys it on every push to `main`.
3. Live site: <https://jligm-hash.github.io/tutorialPhysiCell/> (matching `site_url` in
   `mkdocs.yml`).

## Citations

The tutorial is built on PhysiCell and its ecosystem. Cite the primary sources
when you publish work that uses them:

- **PhysiCell** — A Ghaffarizadeh, R Heiland, SH Friedman, SM Mumenthaler,
  P Macklin. *PhysiCell: an Open Source Physics-Based Cell Simulator for
  Multicellular Systems.* PLoS Comput Biol 14(2): e1005991, 2018.
  DOI: [10.1371/journal.pcbi.1005991](https://doi.org/10.1371/journal.pcbi.1005991)
  (this tutorial uses version 1.14.2; <http://physicell.org>).
- **BioFVM** — A Ghaffarizadeh, SH Friedman, P Macklin. *BioFVM: an efficient
  parallelized diffusive transport solver for 3-D biological simulations.*
  Bioinformatics 32(8): 1256–1258, 2016.
  DOI: [10.1093/bioinformatics/btv730](https://doi.org/10.1093/bioinformatics/btv730).
- **PhysiCell Data Loader (`pcdl`)** — E Bucher et al., Zenodo, 2023.
  DOI: [10.5281/zenodo.8176399](https://doi.org/10.5281/zenodo.8176399).
- **PhysiCell training and citing guidance** — <https://physicell.org/Training.html>
  and <https://physicell.org/Citing_PhysiCell.html>. The download and compiler
  procedure in step 1 follows the workshop setup guide
  <https://github.com/physicell-training/ws2023/tree/main/setup>.

See [`docs/credits.md`](docs/credits.md) for full citation wording, licence
texts and the licences of the site tooling. To cite *this tutorial*, reference
the repository <https://github.com/jligm-hash/tutorialPhysiCell> and the
published site <https://jligm-hash.github.io/tutorialPhysiCell/>.

## AI-assisted writing

The tutorial pages, demo write-ups and README files were drafted with assistance
from OpenAI's GPT (ChatGPT) and reviewed and edited by the repository author.
All commands, code, simulation outputs and figures were produced and verified by
running them locally. AI-assisted text should be read alongside the cited
primary sources, not as a replacement for them.

## Licences

Tutorial text: CC BY 4.0; code snippets: MIT. Upstream projects and their licences are
listed in `docs/credits.md`.

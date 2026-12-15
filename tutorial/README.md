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

## Licences

Tutorial text: CC BY 4.0; code snippets: MIT. Upstream projects and their licences are
listed in `docs/credits.md`.

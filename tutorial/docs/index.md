# PhysiCell Tutorial: install and first growth curve

This tutorial takes you from a clean machine to a **first PhysiCell growth curve** using
the official **PhysiCell 1.14.2** release — with the default settings and no configuration
changes.

It is written for two kinds of readers:

- **Humans** — follow the three steps in order. Every code block has a copy button.
- **AI agents** — every page can be copied as raw Markdown with the *Copy page for AI*
  button below the title, and the whole tutorial is published as plain text at
  [`llms-full.txt`](llms-full.txt). See [For AI agents](for-ai.md).

## What you will do

| Step | Page | Outcome |
| --- | --- | --- |
| 1 | [Install PhysiCell](install.md) | Release 1.14.2 unpacked, GNU C++ compiler ready |
| 2 | [Build and run](run.md) | `./project` simulates 5 days → 291 cells |
| 3 | [Plot the growth curve](growth-curve.md) | `growth-curve.png` drawn from `output/` |

## Going further: three tumor simulation demos

Once the default growth curve works, the [tumor simulation demos](tumor-demos/index.md)
show how to turn a hypothesis into parameters, run sweeps, and analyse results:

| Task | Question | Comparison |
| --- | --- | --- |
| [Task 1 — Spatial growth](tumor-demos/spatial-growth.md) | How do 2-D vs 3-D geometry and oxygen transport shape growth and morphology? | 2-D monolayer vs 3-D spheroid |
| [Task 2 — Tumour + immune](tumor-demos/immune.md) | How do T-cell number and attack rate affect tumour control? | Tumour only vs 10/25/50 T cells; low/base/high attack |
| [Task 3 — Drug scheduling](tumor-demos/drug-scheduling.md) | At equal total exposure, does dosing schedule matter? | Continuous vs daily bolus vs metronomic (same AUC) |

All demo code, configs, summaries and figures live in
[`tumor_demos/`](https://github.com/jligm-hash/tutorialPhysiCell/tree/main/tumor_demos)
in the repository.

## Before you start

- macOS, Linux, or Windows with WSL2, a terminal, and about 1 GB of free disk space
- Python 3.9+ for step 3
- 10–20 minutes; the reference simulation takes about 2.5 minutes on 20 cores

!!! note "No settings to change"
    This tutorial deliberately uses the stock `template` project and its default
    `config/PhysiCell_settings.xml` (7200 simulated minutes, snapshots every 60 minutes).
    No file is edited by hand.

## Acknowledgements

PhysiCell is developed by Paul Macklin and the PhysiCell Project and is released under
the BSD 3-Clause License. The tutorial also builds on BioFVM, the PhysiCell workshop
setup guide, and the PhysiCell Data Loader (`pcdl`); citations and licence texts for
every upstream project and tool used here are listed in
[Citations & licences](credits.md).

Parts of this tutorial's text and the companion README files were drafted with
assistance from OpenAI's GPT (ChatGPT) and reviewed and edited by the repository
author. All commands, code and results were verified by running them locally.

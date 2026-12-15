# For AI agents

This tutorial is designed to be read by an AI agent as well as by a human.

## Machine-readable entry points

| Resource | What it is |
| --- | --- |
| [`llms.txt`](llms.txt) | Short index of the tutorial ([llmstxt.org](https://llmstxt.org) convention) |
| [`llms-full.txt`](llms-full.txt) | The complete tutorial in one Markdown file |
| *Copy page for AI* button | On every page, under the title: copies that page's raw Markdown (code fences included) |
| Copy button on code blocks | Copies the exact command or script |

Each page is also served as raw Markdown next to its HTML (`index.md`, `install/index.md`,
`run/index.md`, `growth-curve/index.md`, `tumor-demos/index.md`,
`tumor-demos/spatial-growth/index.md`, `tumor-demos/immune/index.md`,
`tumor-demos/drug-scheduling/index.md`, `for-ai/index.md`, `credits/index.md`).

To pull the whole tutorial into an agent session:

```bash
curl -fsSL "https://<site>/llms-full.txt"
```

## Agent checklist

```text
Goal: install PhysiCell 1.14.2 and reproduce the template growth curve.
Constraint: do NOT edit config/PhysiCell_settings.xml or any model setting.

1. Download (see "Install PhysiCell"):
   curl -L -o PhysiCell_V.1.14.2.zip \
     https://github.com/MathCancer/PhysiCell/releases/download/1.14.2/PhysiCell_V.1.14.2.zip
   unzip -q PhysiCell_V.1.14.2.zip && cd PhysiCell
   Check: `cat VERSION.txt` prints 1.14.2.

2. Compiler: GNU g++ with OpenMP.
   - Linux: apt-get install build-essential
   - macOS: brew install gcc; set PHYSICELL_CPP to the Homebrew g++ binary
     (see the macOS tab in "Install PhysiCell"; use the linker wrapper if
     `ld: unsupported tapi file type '!tapi-tbd'` appears).

3. Build and run:
   make template
   make -j"$(nproc 2>/dev/null || sysctl -n hw.ncpu)"
   ./project
   Check: output/output00000120.xml exists; console reports "total agents: 291";
   there are 121 output/outputNNNNNNNN.xml snapshots (t = 0 .. 7200 min).

4. Growth curve:
   python3 -m venv .venv && source .venv/bin/activate
   pip install pcdl matplotlib
   # write growth_curve.py from the "Growth curve" page, then:
   python growth_curve.py
   Check: prints "saved growth-curve.png - 7200 min, 291 cells" and writes growth-curve.png.

Reference environment: macOS 20-core x86_64, Homebrew GCC 15.2.0, pcdl 4.0.5,
matplotlib 3.9.2; ./project wall time approx. 2 min 33 s; pcdl load approx. 30 s.
```

## Tumor simulation demos

The repository also contains three auto-driven demos under `tumor_demos/`:
2-D vs 3-D spatial growth with oxygen (Task 1), tumour + attacking T cells
(Task 2), and drug scheduling at equal cumulative exposure (Task 3). Each has a
base XML config, `run.py`, `analyze.py`, and committed CSVs/figures. Run them
from the repository root with:

```bash
python3 -m pip install -r tumor_demos/requirements.txt
python3 tumor_demos/run_all.py            # or --task 1 / 2 / 3
```

Read `tumor_demos/<task>/README.md` or the site pages under `tumor-demos/` for
hypotheses, parameter tables, generated results, and the mapping between XML
settings, cell rules, and the shared `custom.cpp` module.

## Using this site responsibly as an agent

- Report the PhysiCell version (1.14.2) and cite the original projects — see
  [Citations & licences](credits.md).
- Commands assume a POSIX shell (macOS, Linux, or WSL2 on Windows).
- If a step fails, distinguish a toolchain problem from a model problem: the model and
  its settings are fixed here, so failures are almost always compiler, linker, or
  Python-environment issues.

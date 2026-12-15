#!/usr/bin/env python3
"""Run one or all three tumor simulation demos and regenerate results.

Usage (from repository root):
    python3 tumor_demos/run_all.py            # all three tasks
    python3 tumor_demos/run_all.py --task 1   # only Task 1 (2-D + 3-D)
    python3 tumor_demos/run_all.py --task 2   # only Task 2 (tumour + T cells)
    python3 tumor_demos/run_all.py --task 3   # only Task 3 (drug schedules)

Requires numpy, scipy, matplotlib, pandas and a working PhysiCell compiler
(set PHYSICELL_CPP if needed).  Raw outputs are written to
tumor_demos/<task>/results/runs/ (gitignored); summary CSVs and figures are
written to tumor_demos/<task>/results/.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS = {
    "1": ROOT / "task1_spatial_growth" / "run.py",
    "2": ROOT / "task2_immune" / "run.py",
    "3": ROOT / "task3_drug_scheduling" / "run.py",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=["all", "1", "2", "3"], default="all")
    args = parser.parse_args()
    selected = ["1", "2", "3"] if args.task == "all" else [args.task]
    for task in selected:
        print(f"\n===== Running Task {task} =====", flush=True)
        subprocess.run([sys.executable, str(TASKS[task])], check=True)


if __name__ == "__main__":
    main()

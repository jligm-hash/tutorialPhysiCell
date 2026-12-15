#!/usr/bin/env python3
"""Run Task 2: tumour-only control, T-cell dose sweep, attack-rate sweep."""
from pathlib import Path
import sys

TASK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK_DIR.parent))
import common  # noqa: E402
from analyze import main as analyze_main  # noqa: E402

TASK = "task2_immune"
BASE = TASK_DIR / "config" / "PhysiCell_settings.xml"
ATTACK_BASE = '<attack_rate name="tumor cell" units="1/min">0.03</attack_rate>'

CONDITIONS = [
    ("tumor_only", {"n_immune_cells": 0}, {}),
    ("immune_n10", {"n_immune_cells": 10}, {}),
    ("immune_n25", {"n_immune_cells": 25}, {}),
    ("immune_n50", {"n_immune_cells": 50}, {}),
    (
        "immune_n25_low_attack",
        {"n_immune_cells": 25},
        {ATTACK_BASE: '<attack_rate name="tumor cell" units="1/min">0.01</attack_rate>'},
    ),
    (
        "immune_n25_high_attack",
        {"n_immune_cells": 25},
        {ATTACK_BASE: '<attack_rate name="tumor cell" units="1/min">0.15</attack_rate>'},
    ),
]


def main() -> None:
    common.build_demo_binary()
    for condition, params, literals in CONDITIONS:
        common.run_condition(
            TASK, condition, BASE, param_updates=params, literal_updates=literals
        )
    analyze_main()


if __name__ == "__main__":
    main()

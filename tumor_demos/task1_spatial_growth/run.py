#!/usr/bin/env python3
"""Run both Task 1 simulations (2-D and 3-D) and regenerate its figures/CSVs."""
from pathlib import Path
import sys

TASK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK_DIR.parent))
import common  # noqa: E402
from analyze import main as analyze_main  # noqa: E402

TASK = "task1_spatial_growth"


def main() -> None:
    common.build_demo_binary()
    common.run_condition(
        TASK, "2d", TASK_DIR / "config" / "2d" / "PhysiCell_settings.xml"
    )
    common.run_condition(
        TASK, "3d", TASK_DIR / "config" / "3d" / "PhysiCell_settings.xml"
    )
    analyze_main()


if __name__ == "__main__":
    main()

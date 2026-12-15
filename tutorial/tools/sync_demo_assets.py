#!/usr/bin/env python3
"""Copy demo figures into tutorial/docs/assets/tumor-demos/ for the website.

Run after `python3 tumor_demos/run_all.py` and before `mkdocs build`:

    python3 tutorial/tools/sync_demo_assets.py
"""
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEST = REPO / "tutorial" / "docs" / "assets" / "tumor-demos"
SOURCES = [
    REPO / "tumor_demos" / "task1_spatial_growth" / "results" / "figures",
    REPO / "tumor_demos" / "task2_immune" / "results" / "figures",
    REPO / "tumor_demos" / "task3_drug_scheduling" / "results" / "figures",
]


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    for src in SOURCES:
        for png in sorted(src.glob("*.png")):
            target = DEST / png.name
            shutil.copy2(png, target)
            print(f"copied {png.relative_to(REPO)} -> {target.relative_to(REPO)}")


if __name__ == "__main__":
    main()

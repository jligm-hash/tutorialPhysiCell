#!/usr/bin/env python3
"""Shared helpers for building/running/reading the PhysiCell tumor demos.

The demos reuse the PhysiCell 1.14.2 source tree already in this repository.
To keep the repository clean, the shared C++ module is compiled once in
`.build/tumor_demos/` (gitignored) using symlinks to PhysiCell's core source
directories.  Raw simulation output goes to `results/runs/` (also gitignored);
summary CSVs and figures in `results/` are the committed deliverables.

Requires: numpy, scipy, matplotlib, pandas (see requirements.txt).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import scipy.io as sio

DEMOS_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMOS_DIR.parent
PHYSICELL_DIR = REPO_ROOT / "PhysiCell"
BUILD_DIR = REPO_ROOT / ".build" / "tumor_demos"
RUN_CONFIG_DIR = REPO_ROOT / ".build" / "run_configs"


def _ensure_symlink(target: Path, link: Path) -> None:
    if link.is_symlink() or link.exists():
        if link.is_symlink() and link.resolve() == target.resolve():
            return
        if link.is_symlink() or link.is_file():
            link.unlink()
        else:
            shutil.rmtree(link)
    link.symlink_to(target)


def _select_compiler() -> str:
    if os.environ.get("PHYSICELL_CPP"):
        return os.environ["PHYSICELL_CPP"]
    candidates = (
        "g++-15-physicell",
        str(Path.home() / ".local" / "bin" / "g++-15-physicell"),
    )
    for candidate in candidates:
        if shutil.which(candidate) or Path(candidate).exists():
            return candidate
    return "g++"


def build_demo_binary(force: bool = False) -> Path:
    """Compile the shared demo module once and return the `project` path."""
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("BioFVM", "core", "modules"):
        _ensure_symlink(PHYSICELL_DIR / name, BUILD_DIR / name)
    for name in ("Makefile", "main.cpp", "VERSION.txt"):
        _ensure_symlink(PHYSICELL_DIR / name, BUILD_DIR / name)
    custom_link = BUILD_DIR / "custom_modules"
    if custom_link.is_symlink():
        custom_link.unlink()
    custom_link.mkdir(parents=True, exist_ok=True)
    for name in ("custom.cpp", "custom.h"):
        shutil.copy2(DEMOS_DIR / "custom_modules" / name, custom_link / name)

    binary = BUILD_DIR / "project"
    custom_cpp = DEMOS_DIR / "custom_modules" / "custom.cpp"
    custom_h = DEMOS_DIR / "custom_modules" / "custom.h"
    needs_build = (
        force
        or not binary.exists()
        or custom_cpp.stat().st_mtime > binary.stat().st_mtime
        or custom_h.stat().st_mtime > binary.stat().st_mtime
    )
    if needs_build:
        compiler = _select_compiler()
        env = os.environ.copy()
        env["PHYSICELL_CPP"] = compiler
        print(f"[build] compiling shared demo module with CC={compiler} ...")
        cmd = ["make", "-j8"]
        proc = subprocess.run(
            cmd, cwd=BUILD_DIR, env=env, text=True, capture_output=True
        )
        if proc.returncode != 0:
            sys.stderr.write(proc.stdout)
            sys.stderr.write(proc.stderr)
            raise RuntimeError("PhysiCell demo build failed")
        print(f"[build] built {binary.relative_to(REPO_ROOT)}")
    return binary


def _set_user_parameter(xml_text: str, name: str, value) -> str:
    pattern = re.compile(rf"(<{re.escape(name)}\b[^>]*>)([^<]*)(</{re.escape(name)}>)")
    matches = list(pattern.finditer(xml_text))
    if len(matches) != 1:
        raise ValueError(f"expected exactly one user parameter <{name}>, found {len(matches)}")
    if isinstance(value, float):
        text_value = f"{value:.12g}"
    else:
        text_value = str(value)
    return pattern.sub(lambda m: m.group(1) + text_value + m.group(3), xml_text, count=1)


def _set_output_folder(xml_text: str, folder: str) -> str:
    save_match = re.search(r"(<save>.*?</save>)", xml_text, re.S)
    if not save_match:
        raise ValueError("no <save> block in config")
    save_block = save_match.group(1)
    new_block, n = re.subn(
        r"(<folder>).*?(</folder>)", rf"\g<1>{folder}\g<2>", save_block, count=1, flags=re.S
    )
    if n != 1:
        raise ValueError("no <folder> inside <save> block")
    return xml_text[: save_match.start(1)] + new_block + xml_text[save_match.end(1) :]


def run_condition(
    task: str,
    condition: str,
    base_config: Path,
    param_updates: dict | None = None,
    literal_updates: dict | None = None,
    clean: bool = True,
) -> dict:
    """Generate a run config, run PhysiCell, and record timing metadata."""
    base_config = Path(base_config).resolve()
    binary = build_demo_binary()
    xml_text = base_config.read_text(encoding="utf-8")
    for old, new in (literal_updates or {}).items():
        if old not in xml_text:
            raise ValueError(f"[{task}/{condition}] literal not found in config: {old[:60]}")
        xml_text = xml_text.replace(old, str(new))
    for name, value in (param_updates or {}).items():
        xml_text = _set_user_parameter(xml_text, name, value)

    results_dir = DEMOS_DIR / task / "results"
    run_dir = results_dir / "runs" / condition
    rel_run_dir = run_dir.relative_to(REPO_ROOT).as_posix() + "/"
    xml_text = _set_output_folder(xml_text, f"./{rel_run_dir}")

    if clean and run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)

    RUN_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    config_path = RUN_CONFIG_DIR / f"{task}__{condition}.xml"
    config_path.write_text(xml_text, encoding="utf-8")

    print(f"[run] {task}/{condition}")
    tic = time.time()
    proc = subprocess.run(
        [str(binary), str(config_path)],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
    )
    wall_seconds = time.time() - tic
    log_text = proc.stdout + ("\n--- STDERR ---\n" + proc.stderr if proc.stderr else "")
    (run_dir / "run.log").write_text(log_text, encoding="utf-8")
    meta = {
        "task": task,
        "condition": condition,
        "base_config": base_config.relative_to(REPO_ROOT).as_posix(),
        "param_updates": param_updates or {},
        "literal_updates": literal_updates or {},
        "wall_seconds": round(wall_seconds, 2),
        "returncode": proc.returncode,
    }
    (run_dir / "run_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    if proc.returncode != 0:
        sys.stderr.write(log_text[-4000:])
        raise RuntimeError(f"PhysiCell failed for {task}/{condition}")
    print(f"[done] {task}/{condition} in {wall_seconds:.1f} s -> {rel_run_dir}")
    return meta


# ---------------------------------------------------------------------------
# Reading MultiCellDS output directly (no pcdl dependency)
# ---------------------------------------------------------------------------

def _snapshot_metadata(initial_xml: Path) -> dict:
    root = ET.parse(initial_xml).getroot()
    labels = {}
    for elem in root.iter("label"):
        labels[elem.text.strip()] = {
            "index": int(elem.attrib["index"]),
            "size": int(elem.attrib.get("size", "1")),
        }
    types = {}
    for elem in root.iter("type"):
        if "ID" in elem.attrib and elem.text and elem.text.strip():
            types[int(elem.attrib["ID"])] = elem.text.strip()
    return {"labels": labels, "types": types}


def snapshot_times_and_files(run_dir: Path) -> list[tuple[float, Path]]:
    out = []
    for xml_path in sorted(run_dir.glob("output*.xml")):
        head = xml_path.read_text(encoding="utf-8", errors="ignore")[:4000]
        m = re.search(r"<current_time[^>]*>([^<]+)</current_time>", head)
        if not m:
            continue
        t = float(m.group(1))
        out.append((t, xml_path))
    return out


def read_cells(run_dir: Path, stem: str, meta: dict) -> dict:
    """Read `{stem}_cells.mat` using label indices parsed from initial.xml."""
    mat_path = run_dir / f"{stem}_cells.mat"
    labels = meta["labels"]
    n_rows = max(item["index"] + item["size"] for item in labels.values())
    raw = sio.loadmat(mat_path)
    arr = raw["cells"]
    arr = np.asarray(arr)
    if arr.ndim == 1:
        arr = arr.reshape(-1, 1)
    if arr.shape[0] != n_rows and arr.shape[1] == n_rows:
        arr = arr.T
    if arr.shape[0] != n_rows:
        # Empty snapshots can be saved with a different shape.
        arr = arr.reshape(n_rows, -1)

    def row(name, offset=0):
        return arr[labels[name]["index"] + offset]

    pos_idx = labels["position"]["index"]
    type_ids = row("cell_type").astype(int)
    type_names = np.array([meta["types"].get(int(i), f"type_{i}") for i in type_ids])
    return {
        "n": arr.shape[1],
        "id": row("ID"),
        "x": arr[pos_idx],
        "y": arr[pos_idx + 1],
        "z": arr[pos_idx + 2],
        "type_id": type_ids,
        "type_name": type_names,
        "cycle_model": row("cycle_model").astype(int),
        "current_phase": row("current_phase").astype(int),
        "dead": row("dead") > 0.5,
        "damage": row("damage"),
    }


def read_oxygen(run_dir: Path, stem: str) -> dict:
    """Read the BioFVM microenvironment .mat file.

    BioFVM stores rows x, y, z, voxel volume, then one row per substrate.
    The demos define a single substrate (oxygen), so density is row 4.
    """
    raw = sio.loadmat(run_dir / f"{stem}_microenvironment0.mat")
    arr = raw["multiscale_microenvironment"]
    return {"x": arr[0], "y": arr[1], "z": arr[2], "oxygen": arr[4]}


def load_time_series(run_dir: Path) -> list[dict]:
    meta = _snapshot_metadata(run_dir / "initial.xml")
    rows = []
    for t, xml_path in snapshot_times_and_files(run_dir):
        stem = xml_path.stem
        cells = read_cells(run_dir, stem, meta)
        rows.append({"time": t, "stem": stem, "cells": cells})
    return rows


def ensure_results_dirs(task_results: Path) -> tuple[Path, Path]:
    fig_dir = task_results / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    return task_results, fig_dir


def save_figure(fig, path: Path, dpi: int = 160) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    print(f"[figure] wrote {path.relative_to(REPO_ROOT)}")

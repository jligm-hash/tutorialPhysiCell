#!/usr/bin/env python3
"""Run Task 3: no treatment, continuous, daily bolus, metronomic schedules.

All three treated arms receive the same cumulative drug exposure (AUC):
    AUC = integral of drug_kill_rate(t) dt over the simulation, units min^-1 * min.
The peak kill rate in each arm is therefore AUC / total_active_time.
"""
from pathlib import Path
import sys

TASK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK_DIR.parent))
import common  # noqa: E402
from analyze import main as analyze_main  # noqa: E402

TASK = "task3_drug_scheduling"
BASE = TASK_DIR / "config" / "PhysiCell_settings.xml"
MAX_TIME = 7200.0
DRUG_START = 360.0
AUC = 4.0  # dimensionless cumulative hazard (same for all treated arms)


def active_time_min(start: float, end: float, interval: float, duration: float) -> float:
    if duration <= 0 or interval <= 0 or start >= end:
        return 0.0
    if duration >= interval:
        return max(0.0, end - start)
    total = 0.0
    pulse_start = start
    while pulse_start < end:
        total += min(duration, end - pulse_start)
        pulse_start += interval
    return total


SCHEDULES = [
    ("no_treatment", 1440.0, 180.0, 0.0),
    ("continuous", 1440.0, 1440.0, None),
    ("intermittent_bolus", 1440.0, 180.0, None),
    ("metronomic", 360.0, 120.0, None),
]


def build_conditions() -> list[tuple[str, dict]]:
    out = []
    for name, interval, duration, fixed_rate in SCHEDULES:
        if fixed_rate is not None:
            kill_rate = fixed_rate
        else:
            active = active_time_min(DRUG_START, MAX_TIME, interval, duration)
            kill_rate = AUC / active
        out.append((
            name,
            {
                "drug_start": DRUG_START,
                "drug_interval": interval,
                "drug_duration": duration,
                "drug_kill_rate": kill_rate,
            },
        ))
    return out


def main() -> None:
    common.build_demo_binary()
    for condition, params in build_conditions():
        common.run_condition(TASK, condition, BASE, param_updates=params)
    analyze_main()


if __name__ == "__main__":
    main()

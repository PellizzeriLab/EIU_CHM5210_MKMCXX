#!/usr/bin/env python3
"""Analyze a CSV trajectory produced by mkmcxx."""

import argparse
import csv
import json
import math
from pathlib import Path


def load_trajectory(path):
    with Path(path).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError("trajectory contains no observations")
    if "time" not in rows[0]:
        raise ValueError("trajectory must contain a time column")
    species = [name for name in rows[0] if name != "time"]
    if not species:
        raise ValueError("trajectory contains no species columns")
    return rows, species


def summarize(path):
    rows, species = load_trajectory(path)
    final = rows[-1]
    return {
        "observations": len(rows),
        "events": len(rows) - 1,
        "final_time": float(final["time"]),
        "final_counts": {name: int(float(final[name])) for name in species},
        "mean_counts": {
            name: sum(float(row[name]) for row in rows) / len(rows)
            for name in species
        },
    }


def analyze(path):
    rows, species = load_trajectory(path)
    times = [float(row["time"]) for row in rows]
    if any(not math.isfinite(time) for time in times):
        raise ValueError("trajectory contains a non-finite time")
    if any(right < left for left, right in zip(times, times[1:])):
        raise ValueError("trajectory times must be nondecreasing")

    duration = times[-1] - times[0]
    result = summarize(path)
    result["time_span"] = duration
    result["species"] = species
    result["min_counts"] = {
        name: min(float(row[name]) for row in rows) for name in species
    }
    result["max_counts"] = {
        name: max(float(row[name]) for row in rows) for name in species
    }
    if duration > 0:
        result["time_weighted_mean_counts"] = {
            name: sum(
                (float(left[name]) + float(right[name])) / 2 * (right_time - left_time)
                for left, right, left_time, right_time in zip(
                    rows, rows[1:], times, times[1:]
                )
            )
            / duration
            for name in species
        }
    else:
        result["time_weighted_mean_counts"] = result["mean_counts"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="write JSON instead of stdout")
    parser.add_argument(
        "--summary",
        action="store_true",
        help="report only the compact final and arithmetic mean summary",
    )
    args = parser.parse_args()
    analysis = summarize(args.trajectory) if args.summary else analyze(args.trajectory)
    result = json.dumps(analysis, indent=2, sort_keys=True)
    if args.output:
        args.output.write_text(result + "\n")
    else:
        print(result)


if __name__ == "__main__":
    main()

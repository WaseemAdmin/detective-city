"""Summarize two calibrated motion.csv files from the same native route."""
import argparse
import csv
import json
from math import dist, isfinite
from pathlib import Path
from statistics import median, quantiles


FEET = (("l_heel", "l_toe"), ("r_heel", "r_toe"))


def samples(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for index, row in enumerate(csv.DictReader(stream)):
            clip = row.pop("clip")
            values = {key: float(value) for key, value in row.items()}
            if (values["sample"] != index or values["calibrated"] != 1
                    or not 0 < values["dt"] <= .100001 or not all(map(isfinite, values.values()))):
                raise ValueError(f"{path} invalid sample {index}")
            yield values | {"clip": clip}


def point(row, name):
    return tuple(row[name + "_" + axis] for axis in "xy")


def stats(values):
    if len(values) < 2:
        return {"samples": len(values)}
    return {"samples": len(values), "median": round(median(values), 3),
            "p95": round(quantiles(values, n=20, method="inclusive")[18], 3),
            "min": round(min(values), 3), "max": round(max(values), 3)}


def summarize(rows, include):
    gaps, slip = [], []
    cropped = projected = 0
    longest = elapsed = 0.
    previous = None
    for row in rows:
        if not include(row) or row["inspect"] or row["hidden"] or row["speed"] < 10:
            previous = None
            elapsed = 0.
            continue
        projections = [row[name + "_y01"] for pair in FEET for name in pair]
        if all(height != -1. for height in projections):
            projected += 1
            if max(projections) >= 1.:
                cropped += 1
                elapsed += row["dt"]
                longest = max(elapsed, longest)
            else:
                elapsed = 0.
        else:
            elapsed = 0.
        for pair in FEET:
            mark = min(pair, key=lambda n: row[n + "_gap"])
            gap = row[mark + "_gap"]
            gaps.append(gap)
            if previous is None or min(pair, key=lambda n: previous[n + "_gap"]) != mark:
                continue
            old_gap = previous[mark + "_gap"]
            # Keep the same tread point so heel-to-toe roll cannot look like horizontal slide.
            if max(abs(gap), abs(old_gap)) <= 2. and abs(gap - old_gap) <= 35.*row["dt"]:
                slip.append(dist(point(row, mark), point(previous, mark)) / row["dt"])
        previous = row
    return {"lowest_point_gap_cm": stats(gaps), "potential_stance_slip_cm_s": stats(slip),
            "below_lower_edge": cropped, "projected_samples": projected,
            "longest_below_lower_edge_s": round(longest, 3)}


def compare(folder):
    rows = list(samples(folder/"motion.csv"))
    if not rows:
        raise ValueError(f"{folder} has no calibrated motion samples")
    with (folder/"route.csv").open(encoding="utf-8-sig", newline="") as stream:
        steps = [int(row["step"]) for row in csv.DictReader(stream)]

    def doorway(row):
        frame = int(row["route_frame"])
        return row["run_trial"] < 0 and 0 <= frame < len(steps) and steps[frame] in (15, 16, 24)

    return {"samples": len(rows),
            "sprint": summarize(rows, lambda row: row["clip"].endswith("Run_Loop_F")),
            "doorway_legs": summarize(rows, doorway)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    print(json.dumps({"A": compare(args.baseline), "B": compare(args.candidate)}, indent=2))

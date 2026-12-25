"""Summarize corresponding render windows and disclose texture residency."""
import csv
import json
import math
import statistics
import sys

from isolate import ROOT

COUNTERS = ("FrameTime", "GPUTime", "GPUMem/LocalUsedMB")


def metrics(path, count):
    with path.open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))[:count]
    if len(rows) != count:
        raise ValueError(f"{path} lacks the requested {count} samples")
    settled = [float(row["TextureStreaming/DesiredDataLoadedPercent"]) >= 99.999
               and float(row["TextureStreaming/PendingStreamInData"]) == 0 for row in rows]
    result = {"samples": count, "settled_frames": sum(settled)}
    for key in COUNTERS:
        samples = sorted(float(row[key]) for row in rows)
        if not all(math.isfinite(sample) for sample in samples):
            raise ValueError(key)
        result[key] = {"median": statistics.median(samples),
                       "p95": samples[math.ceil(.95 * count)-1], "peak": samples[-1]}
        if key == "FrameTime":
            result.update(mean_fps=1000 / statistics.mean(samples),
                          frames_over_33_33ms=sum(value > 1000 / 30 for value in samples))
    return result


if __name__ == "__main__":
    review = ROOT / "Review"
    mode = sys.argv[1]
    groups = {"standing": ("A-Street", "B-Street", 180), "traversal": ("RouteA", "RouteB", 900)}
    a, b, count = groups[mode]
    results = {label:metrics(review/label/"Profile.csv", count) for label in (a,b)}
    print(json.dumps(results, indent=2))

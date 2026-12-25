"""Verify and publish native workshop comparisons from two fixed-step route runs."""

import argparse
import csv
import hashlib
import math
import re
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS / "DC025/Movement"))

from check_passage import images, route, verify_stops


CAMERA_FIELDS = ("eye_x", "eye_y", "eye_z", "yaw", "pitch", "hfov")
BASELINE = "LivingSutherlandPassage"
CANDIDATES = ("WorkshopSutherlandPassage", "WorkshopFinishSutherlandPassage")
PAIRS = ("Threshold", "Workshop", "Bench", "Watch")
ROW_BYTES = 1920 * 3


def source(log, level, validate_stills=True):
    report = log.read_text(encoding="utf-8", errors="replace")
    for required in ("DC025 test=PASS", f"DC025 map={level} year=1890 tagged_solids=31 adult_actor=BP_Daniel030",
                     "DC030 motion=1 wardrobe=1 calibrated=1", "Ray tracing is disabled."):
        if required not in report:
            raise ValueError(f"{log.name}: missing {required}")
    for failure in ("Fatal error:", "Failed to compile Material", "Default Material will be used in game"):
        if failure in report:
            raise ValueError(f"{log.name}: {failure}")
    folder, = re.findall(r"DC025 output=(.+)", report)
    events = re.findall(r"DC025 shot=(\w+) step=\d+ frame=(\d+)", report)
    photos = {name: int(frame) for name, frame in events}
    if len(photos) != len(events):
        raise ValueError(f"{log.name}: duplicate screenshot event")
    root = Path(folder)
    table = root / "route.csv"
    verify_stops(route(table))
    if validate_stills:
        images(root)
    with table.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    cameras = {name: tuple(float(rows[photos[name]][field]) for field in CAMERA_FIELDS)
               for name in PAIRS}
    return root, cameras


def pixels(file):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(file),
                                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])


def pair(left, right, destination):
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-i", str(left), "-i", str(right),
                    "-filter_complex", "hstack=inputs=2", "-frames:v", "1",
                    str(destination)], check=True)
    a, b = map(pixels, (left, right))
    expected = b"".join(a[pos:pos + ROW_BYTES] + b[pos:pos + ROW_BYTES]
                        for pos in range(0, len(a), ROW_BYTES))
    if len(a) != len(b) or len(a) != ROW_BYTES * 1080 or pixels(destination) != expected:
        raise ValueError(f"Native pixels changed in {destination.name}")
    with destination.open("rb") as stream:
        print(hashlib.file_digest(stream, "sha256").hexdigest(), destination.name)


def collect(baseline, candidate, level, destination):
    old, old_views = source(baseline, BASELINE)
    new, new_views = source(candidate, level)
    for name in PAIRS:
        if math.dist(old_views[name], new_views[name]) > .02:
            raise ValueError(f"Unmatched gameplay camera {name}: {old_views[name]} vs {new_views[name]}")
        print(name, old_views[name])
    destination.mkdir(parents=True, exist_ok=True)
    for name in PAIRS:
        pair(old / (name + ".png"), new / (name + ".png"), destination / (name + "Pair.png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--candidate-level", choices=CANDIDATES, default=CANDIDATES[-1])
    args = parser.parse_args()
    collect(args.baseline, args.candidate, args.candidate_level, args.destination)

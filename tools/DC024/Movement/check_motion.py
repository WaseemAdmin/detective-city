"""Verify the staged sources and, after Art's run, inspect native route evidence."""
from collections import defaultdict
import csv
from hashlib import sha256
from math import dist, isfinite
from pathlib import Path
import struct
import sys

from build import HERE, STAGE


VIEWS = ("Street", "StreetWalk", "StreetStop", "StreetTurn",
         "Workshop", "RoomWalk", "RoomStop", "Watch")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def staging():
    files = [HERE/"MuirPreview.uproject", *sorted((HERE/"Source").rglob("*"))]
    for path in files:
        if path.is_file():
            peer = STAGE/path.relative_to(HERE)
            require(path.read_bytes() == peer.read_bytes(), f"Stage mismatch {peer}")
    fit = Path("Content/DC023WearFit/BP_DanielFit.uasset")
    require(sha256((STAGE/fit).read_bytes()).hexdigest() ==
            "a5d6c8117e5cd237ce5491e956d2616046fc04c570f8677349f6b425171b2157", "Fit mismatch")
    binary = STAGE/"Binaries/Win64/UnrealEditor-MuirPreview.dll"
    print("Stage and Fit matched. DLL SHA256", sha256(binary.read_bytes()).hexdigest())


def route(path):
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for values in csv.DictReader(stream):
            row = {k:float(v) for k,v in values.items()}
            require(all(map(isfinite, row.values())), "Nonfinite route value")
            groups[int(row["step"])].append(row)
    require(set(groups) >= set(range(11)), "Missing movement phase")
    require(abs(groups[4][-1]["yaw"]-90) < 1., "Turn incomplete")
    for step, axis, low, high, name in ((1,"x",400,500,"Street"), (6,"y",2500,2600,"Workshop")):
        moving = groups[step] + groups[step+1]
        stopped = groups[step+2]
        foot = [(r["foot_l_x"],r["foot_l_y"],r["foot_l_z"]) for r in moving]
        excursion = max(dist(foot[0], p) for p in foot)
        finish = stopped[-1][axis]
        drift = max(abs(r[axis]-finish) for r in stopped if r["elapsed_s"] > .4)
        travel = abs(finish - moving[0][axis])
        require(excursion > 10 and travel > 400, f"{name} gait or travel missing")
        require(low < finish < high and any(r["blocked"] for r in stopped), f"{name} collision failed")
        require(drift < .5, f"{name} stop drift")
        print(f"{name} travel {travel:.2f} cm, left foot excursion {excursion:.2f} cm, "
              f"stop {axis}={finish:.2f} cm, final drift {drift:.2f} cm")


def captures(root):
    for name in VIEWS:
        with (root/(name+".png")).open("rb") as stream:
            data = stream.read(24)
        require(data.startswith(b"\x89PNG\r\n\x1a\n") and struct.unpack(">II", data[16:]) == (1920,1080),
                f"Bad capture header or dimensions {name}")
    print("Eight 1080p PNG headers matched. Inspect motion and garment appearance separately.")


if __name__ == "__main__":
    staging()
    if "--stage-only" not in sys.argv:
        output = STAGE/"Saved/MuirTest"
        route(output/"route.csv")
        captures(output)

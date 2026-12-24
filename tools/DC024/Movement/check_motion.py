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


def captures(root, names=VIEWS):
    for name in names:
        with (root/(name+".png")).open("rb") as stream:
            data = stream.read(24)
        require(data.startswith(b"\x89PNG\r\n\x1a\n") and struct.unpack(">II", data[16:]) == (1920,1080),
                f"Bad capture header or dimensions {name}")
    print(f"{len(names)} 1080p PNG headers matched. Inspect motion and garment appearance separately.")


def controls(root):
    trials = defaultdict(list)
    with (root/"inputs.csv").open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            trials[row["trial"]].append(row)
    require(len(trials) == 22, "Missing input trials")
    reversals(trials)
    for key, sign in (("A",-1), ("D",1)):
        rows = trials[key]
        photos = [r["photo"] for r in rows if r["photo"]]
        expected = [f"{key}_{i:02}" for i in range(1,7)]
        require(photos == [name+".png" for name in expected], "Missing lateral frames")
        captures(root, expected)
        require(len({sha256((root/p).read_bytes()).digest() for p in photos}) == 6, "Duplicate images")
        travel = float(rows[-1]["actor_y"]) - float(rows[0]["actor_y"])
        yaw = float(rows[-1]["body_yaw"])
        require(sign*travel > 120 and abs(yaw-90*sign) < 1, "Body movement failed")
        require(all(abs(float(r["yaw"])) < .001 for r in rows), "Camera turned with key")
        moving = [r for r in rows if float(r["t"]) > .25]
        require(all(r["clip"].endswith("Walk_Loop_F") for r in moving), "Forward clip missing")
        print(f"{key} actor travel {travel:.2f} cm, body yaw {yaw:.2f}, camera yaw 0")
        for bone in ("pelvis","spine_05","upperarm_l","upperarm_r","hand_l","hand_r","foot_l","foot_r"):
            points = [tuple(float(r[bone+"_"+axis]) for axis in "xyz") for r in moving]
            excursion = max(dist(a,b) for a in points for b in points)
            print(f"  {bone} excursion {excursion:.2f} cm")
            require(excursion > (10 if bone.startswith(("foot","hand")) else 1), f"Frozen {bone}")
    for key, gain in (("Mouse",.10), ("FastMouse",.12)):
        rows = trials[key]
        first = next(r for r in rows if float(r["raw_x"]))
        for axis, angle, count, start in (("x","yaw",600,0), ("y","pitch",240,-6)):
            raw = sum(float(r["raw_"+axis]) for r in rows)
            scaled = sum(float(r["scaled_"+axis]) for r in rows)
            final = float(rows[-1][angle])-start
            require(raw == count and abs(final-count*gain)<.02, f"Bad {angle} gain")
            print(f"{key} {angle} raw {raw}, scaled {scaled:.3f}, final {final:.3f} degrees")
        print(f"  first response {first['yaw']} degrees in dt {first['dt']} s")
        for row in rows:
            if float(row["yaw"]) >= 600*gain*.9:
                delay = float(row["t"])-float(first["t"])+float(first["dt"])
                print(f"  sampled 90% by {delay*1000:.1f} ms of simulation")
                break


def reversals(trials):
    rows = trials["PivotAD"]
    steps = [float(b["actor_y"])-float(a["actor_y"]) for a,b in zip(rows,rows[1:])]
    first_right = next(i for i,d in enumerate(steps) if d > .001)
    last_left = max(i for i,d in enumerate(steps) if d < -.001)
    require(first_right > last_left+1, "No brake through pivot")
    require(all(float(r["body_yaw"]) >= 0 and abs(float(r["yaw"])) < .001
                for r in rows[first_right+1:]), "Rightward slide while facing left")
    print(f"Pivot held for {first_right-last_left-1} samples, first rightward yaw {rows[first_right+1]['body_yaw']}")
    rows = trials["WalkWSW"]
    reverse = [i for i,r in enumerate(rows) if r["clip"].endswith("Walk_Loop_B")]
    require(len(reverse) == 1, "Expected a single reverse pose")
    i = reverse[0]
    before, after = float(rows[i-1]["phase"]), float(rows[i+1]["phase"])
    require(.3 < before < after <= before+.101, "Forward pose rewound")
    print(f"WSW phase {before:.4f} to {after:.4f}")
    for bone in ("foot_l","foot_r"):
        points = [tuple(float(r[bone+"_"+axis]) for axis in "xyz") for r in rows]
        changes = [dist(a,b) for a,b in zip(points[i-1:],points[i:])]
        print(f"  {bone} largest consecutive change {max(changes):.2f} cm")
    for name in ("ResetHeld","TabHeld"):
        require(any(float(r["raw_x"]) == 120 and float(r["raw_y"]) == 80 for r in trials[name]),
                f"Missing mouse input for {name}")


if __name__ == "__main__":
    staging()
    if "--stage-only" not in sys.argv:
        output = Path(sys.argv[2]) if sys.argv[1:2] == ["--controls"] else STAGE/"Saved/MuirTest"
        route(output/"route.csv")
        captures(output)
        if "--controls" in sys.argv:
            controls(output)

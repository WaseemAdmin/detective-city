"""Verify the native run trials and compare the same freight clearance on both routes."""
from collections import defaultdict
import csv
from math import cos, dist, radians, sin
from pathlib import Path
import sys

from check_passage import STAGE, digest, require, samples


BASE = STAGE/"Saved/MuirPassage-C5200EF043E8A5762F518BA26E0CC803/route.csv"


def eye(r):
    return tuple(r["eye_"+axis] for axis in "xyz")


def arm(r):
    return dist(eye(r), (r["x"],r["y"],r["z"]+118))


def compare(path, corrected):
    rows = list(samples(path))
    recovery, lane = [], []
    contractions = 0
    for a,b in zip(rows,rows[1:]):
        if not a["step"] or a["inspect"] or b["inspect"]:
            continue
        expansion = arm(b)-arm(a)
        if corrected:
            require(abs(b["boom"]-arm(b)) < .005, "Recorded boom differs from eye")
            require(b["boom"] <= b["safe_boom"]+.001, "Boom crossed sweep limit")
            require(expansion <= min(10,300*b["dt"])+.005, "Expansion exceeded limit")
            if b["safe_boom"] < a["boom"]-.01:
                contractions += 1
                require(abs(b["boom"]-b["safe_boom"]) < .001, "Retraction lag")
        if abs(a["yaw"]-b["yaw"])>.001 or abs(a["pitch"]-b["pitch"])>.001:
            continue
        if expansion > 0:
            recovery.append((expansion, int(b["frame"])))
        if a["step"] == b["step"] == 4 and 45 <= b["y"] <= 120:
            lane.append((dist(eye(a),eye(b)),int(b["frame"]),b["dt"],expansion))
    if corrected:
        require(contractions, "No obstruction measured")
    print("Fixed-angle peak boom expansion (cm, frame)",max(recovery))
    print("Freight peak eye step (cm, frame, dt, boom change)",max(lane),"immediate contractions",contractions)
    return max(lane)[0]


def reversal(trials):
    lead = trials["LeadIn"][-1]
    turn = trials["MouseReverse"]
    require(lead["speed"]==320 and all(r["keys"]==17 for r in [lead]+turn), "Interrupted W + left Shift")
    stop = next(i for i,r in enumerate(turn) if r["speed"]==0)
    rows = [lead]+turn
    drift = max(abs(r["y"]-lead["y"]) for r in turn)
    require(drift < .01, "Mouse impulse redirected braking velocity")
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        dx = b["x"]-a["x"]
        expected = b["speed"]*b["dt"]*(1 if i<=stop else -1)
        require(abs(dx-expected)<.003, "Wrong displacement sign through pivot")
        require(abs(b["body_yaw"])<=90 if dx>0 else dx==0 or abs(b["body_yaw"])>=90, "Body crossed travel")
    require(abs(turn[-1]["body_yaw"])>179 and turn[-1]["speed"]==320, "Reversal incomplete")
    print(f"Mouse reversal braked {turn[stop]['x']-lead['x']:.2f} cm in {turn[stop]['t']:.3f}s, "
          f"lateral drift {drift:.4f} cm, final body yaw {turn[-1]['body_yaw']:.2f}")


def running(root):
    trials = defaultdict(list)
    with (root/"run.csv").open(encoding="utf-8-sig",newline="") as stream:
        for item in csv.DictReader(stream):
            trial, clip = item.pop("trial"),item.pop("clip")
            row = {k:float(v) for k,v in item.items()}
            require(not row["blocked"] and row["boom"] <= row["safe_boom"]+.002, trial)
            trials[trial].append(dict(row,clip=clip))
    require(len(trials)==35, "Incomplete native input run")
    reversal(trials)
    # Bit order matches the observed digital keys W, A, S, D, LeftShift, RightShift.
    cases = {"Walk":(1,142), "LeftRun":(17,320), "LeftRelease":(1,142),
             "RightRun":(33,320), "RightRelease":(1,142), "WA":(19,320), "WD":(41,320),
             "SideA":(18,142), "SideD":(40,142), "Backward":(20,93),
             "SA":(38,93), "SD":(28,93), "Cancel":(37,0)}
    for label,(keys,expected) in cases.items():
        rows = trials[label]
        a,b = rows[-2:]
        require(b["keys"]==keys and abs(b["speed"]-expected)<.01, label)
        speed = dist((a["x"],a["y"]),(b["x"],b["y"]))/b["dt"]
        require(abs(speed-expected)<.1, f"{label} displacement")
        run = expected==320
        require(b["clip"].endswith("Run_Loop_F")==run,label+" clip")
        if run:
            require(not b["hidden"],label+" visibility")
        if label in ("SideA","SideD","Backward","SA","SD","Cancel"):
            require(all("Run_Loop_F" not in r["clip"] for r in rows),label+" leaked run")
        if label in ("WA","WD"):
            dx,dy = b["x"]-a["x"],b["y"]-a["y"]
            yaw = radians(b["yaw"])
            f = (dx*cos(yaw)+dy*sin(yaw))/b["dt"]
            s = (dy*cos(yaw)-dx*sin(yaw))/b["dt"]
            require(abs(f-320/2**.5)<.1 and abs(s-(f if label=="WD" else -f))<.1,label+" diagonal")
            print(label,"forward/side",round(f,2),round(s,2))
        print(label,"measured",round(speed,2),b["clip"])
    for label in ("LeftRelease","RightRelease"):
        require(all(int(r["keys"])&1 for r in trials[label]),label+" lost W")
    poses = [r for r in trials["LeftRun"] if r["speed"]==320 and not r["hidden"]]
    for bone in ("foot","hand"):
        xyz = [tuple(r[bone+"_"+k] for k in "xyz") for r in poses]
        span = max(dist(a,b) for a in xyz for b in xyz)
        require(span>10, bone+" frozen")
        print(bone,"component-space excursion",round(span,2))
    hashes = set()
    for i in range(1,5):
        image = root/f"Run_{i:02}.png"
        with image.open("rb") as f:
            require(f.read(24).endswith(bytes.fromhex("0000078000000438")), "Run resolution")
        hashes.add(digest(image))
    require(len(hashes)==4, "Duplicate run poses")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    require(digest(BASE).startswith("b8ece87d3227"), "Wrong benchmark route")
    old = compare(BASE,False)
    new = compare(root/"route.csv",True)
    require(new < old, "Freight clearance failed to improve")
    running(root)
    protected = []
    for folder in ("BeforeRun-cf0a40a","BeforePivot-05492336"):
        with (STAGE/"Saved"/folder/"hashes.csv").open(encoding="utf-8-sig") as f:
            protected.extend(csv.DictReader(f))
    require(protected and all(digest(Path(r["Path"]))==r["Hash"].lower() for r in protected),"Backup drift")
    print("Protected hashes matched",len(protected))

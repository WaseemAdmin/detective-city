"""Verify the private Stage and one reopened SutherlandPassage run."""
from collections import defaultdict
import csv
from hashlib import sha256
from math import dist, isfinite
from pathlib import Path
import struct
import sys

from build import HERE, STAGE
from check_camera import check_boom


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def staged():
    for path in [HERE/"MuirPreview.uproject", *sorted((HERE/"Source").rglob("*"))]:
        if path.is_file():
            peer = STAGE/path.relative_to(HERE)
            require(path.read_bytes() == peer.read_bytes(), f"Stage mismatch {peer}")
    fit = STAGE/"Content/DC023WearFit/BP_DanielFit.uasset"
    require(digest(fit) == "a5d6c8117e5cd237ce5491e956d2616046fc04c570f8677349f6b425171b2157", "Fit mismatch")
    print("Source and Fit matched. DLL SHA256", digest(STAGE/"Binaries/Win64/UnrealEditor-MuirPreview.dll"))


def floor(x, y):
    if y <= 300:
        return .04*x-.015*abs(y)
    if y < 318:
        return .04*x-(318-y)*.25
    ratio = min(1.,max(0.,(y-440.)/40.))
    return .04*x*(1.-ratio)+2.*ratio


def samples(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        for item in csv.DictReader(stream):
            row = {k:float(v) for k,v in item.items() if k != "obstacle"}
            require(all(map(isfinite,row.values())), "Nonfinite measurement")
            yield dict(row,obstacle=item["obstacle"])


def route(path):
    rows = list(samples(path))
    groups = defaultdict(list)
    require(rows and len({r["actor"] for r in rows}) == 1, "Missing or replaced actor")
    length = 0.
    crossings = []
    for i,r in enumerate(rows):
        require(r["frame"] == i and 0 < r["dt"] <= .100001, f"Frame {i}")
        require(abs(r["z"]-floor(r["x"],r["y"])) < .003, f"Height {i}")
        groups[r["step"]].append(r)
        if 480 <= r["y"] <= 618:
            require(9 <= r["x"] <= 91 and not r["blocked"] and not r["hidden"], f"Opening {i}")
        if not i:
            continue
        last = rows[i-1]
        delta = dist((last["x"],last["y"]),(r["x"],r["y"]))
        require(delta <= 142*r["dt"]+.01, f"Position jump {i}")
        require(abs(r["t"]-last["t"]-r["dt"]) < .00002, f"Time jump {i}")
        length += delta
        if (last["y"] < 540) != (r["y"] < 540):
            crossings.append((int(r["step"]),round(r["x"],2)))
    require(list(groups) == list(range(27)), "Incomplete sequence")
    require([step for step,_ in crossings] == [16,24], f"Crossings {crossings}")
    for label, steps, direction in (("Inbound",(15,16),1),("Outbound",(24,25),-1)):
        passage = [r for s in steps for r in groups[s] if 480 <= r["y"] <= 618]
        require(passage and min(r["y"] for r in passage) <= 495 and max(r["y"] for r in passage) >= 603,
                f"{label} missing threshold or folded leaves")
        require(all(direction*(b["y"]-a["y"]) >= -.01 for a,b in zip(passage,passage[1:])),
                f"{label} reversed inside opening")
        margin = min(min(r["x"]-9,91-r["x"]) for r in passage)
        print(f"{label} {len(passage)} visible samples through Y618, capsule margin {margin:.2f} cm")
    require(dist((rows[0]["x"],rows[0]["y"]),(-165,-47)) < .01, "Wrong spawn")
    require(abs(rows[-1]["y"]+47) <= 4.1 and rows[-1]["speed"] == 0, "Street return")
    print(f"{len(rows)} samples, {length:.1f} cm. In/out at (step, X) {crossings}")
    return groups


def verify_stops(groups):
    hits = set()
    for step, x in ((9,160),(12,-60)):
        r = groups[step][-1]
        require(r["blocked"] and abs(r["x"]-x) < 6 and abs(r["y"]-446) < 3, f"Jamb {step}")
        require(r["obstacle"] != "None", f"Missing solid {step}")
        hits.add(r["obstacle"])
        print(f"Jamb {r['obstacle']} at {r['x']:.2f}, {r['y']:.2f}")
    require(len(hits) == 2, "Same blocker")
    for step, expected in ((1,False),(20,True),(21,False)):
        require(bool(groups[step][-1]["inspect"]) == expected, f"Inspection {step}")
    for step, pose in ((0,(-465,85,113,0,-1.5,84.342)),(20,(405,640,123,-90,-53,28))):
        r = groups[step][-1]
        actual = tuple(r[k] for k in ("eye_x","eye_y","eye_z","yaw","pitch","hfov"))
        require(dist(actual,pose) < .02, f"Lens {step}")
    for step in (16,24):
        feet = [(r["foot_x"],r["foot_y"],r["foot_z"]) for r in groups[step]]
        require(max(dist(foot,feet[0]) for foot in feet)>10, "Frozen gait")
    print("Both jambs, matched street, watch lens, F and foot motion passed")


def images(root):
    names = "Street Entry JambHigh JambLow Threshold Workshop Bench Watch Exit Return".split()
    hashes = set()
    for name in names:
        image = root/(name+".png")
        with image.open("rb") as stream:
            data = stream.read(24)
        require(data.startswith(b"\x89PNG\r\n\x1a\n") and struct.unpack(">II",data[16:])==(1920,1080), name)
        hashes.add(digest(image))
    require(len(hashes)==len(names), "Repeated capture")
    print("Ten distinct 1080p PNGs. Check framing and materials separately.")


if __name__ == "__main__":
    staged()
    if sys.argv[1] != "--stage-only":
        root = Path(sys.argv[1])
        groups = route(root/"route.csv")
        verify_stops(groups)
        check_boom(groups, STAGE.parent/"Evidence/Map.json")
        images(root)
        print("Reopened map SHA256", digest(STAGE/"Content/SutherlandPassage.umap"))

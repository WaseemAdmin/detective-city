"""Reconstruct the native 13 cm camera probe from recorded gameplay samples."""
import json
from math import dist


def clearance(start, end, bounds):
    """Exact segment-to-box distance. Squared distance is quadratic between face crossings."""
    axes = [(s,e-s,lo,hi) for s,e,(lo,hi) in zip(start,end,bounds)]
    cuts = {0.,1.}
    for s,d,lo,hi in axes:
        if d:
            cuts.update(t for t in ((lo-s)/d,(hi-s)/d) if 0 < t < 1)
    cuts = sorted(cuts)
    best = float("inf")
    for a,b in zip(cuts,cuts[1:]):
        terms = []
        for s,d,lo,hi in axes:
            mid = s+d*(a+b)/2
            if mid < lo or mid > hi:
                terms.append((s-(lo if mid < lo else hi),d))
        denom = sum(d*d for _,d in terms)
        t = min(b,max(a,-sum(v*d for v,d in terms)/denom)) if denom else a
        best = min(best,sum((v+d*t)**2 for v,d in terms))
    return best**.5


def check_boom(groups, manifest):
    names = {"Low jamb","High jamb","Hinge left","Hinge right","Fanlight"}
    boxes = {}
    for name,x,y,z,w,d,h in json.loads(manifest.read_bytes())["solids"]:
        if name in names:
            boxes[name] = [(c-r/2,c+r/2) for c,r in zip((x,y,z),(w,d,h))]
    if set(boxes) != names:
        raise ValueError("Incomplete doorway collision manifest")

    previous = None
    booms, chords, crossing = [], [], []
    for step, rows in groups.items():
        for r in rows:
            # Street match and watch are fixed views, with deliberate cuts.
            if step == 0 or r["inspect"]:
                previous = None
                continue
            eye = tuple(r["eye_"+axis] for axis in "xyz")
            pivot = (r["x"],r["y"],r["z"]+118)
            for name,box in boxes.items():
                gap = clearance(pivot,eye,box)-13
                booms.append((gap,int(r["frame"]),name))
                if 480 <= r["y"] <= 618:
                    crossing.append((gap,r["yaw"],r["pitch"],dist(eye,pivot)))
                if previous:
                    chords.append((clearance(previous,eye,box)-13,int(r["frame"]),name))
            previous = eye
    if not crossing or not chords:
        raise ValueError("Missing camera sweep data")
    print("Minimum boom probe margin (cm, frame, solid)",min(booms))
    print("Minimum straight eye-to-eye margin (cm, frame, solid)",min(chords))
    print(f"Crossing probe margin {min(crossing)[0]:.2f} cm, shortest boom {min(v[3] for v in crossing):.2f} cm")
    print("Crossing yaw / pitch",sorted({(v[1],v[2]) for v in crossing}))
    # Allow submillimetre rounding at contact with a collision proxy.
    if min(booms)[0] < -.05:
        raise ValueError(f"Recorded boom penetrated doorway {min(booms)}")
    if min(chords)[0] < -.05:
        print("Review interpolated path between samples. These chords are not rendered frames.")

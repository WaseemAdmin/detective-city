"""Summarize like-for-like frames before capture, checking each CSV for residency."""
import csv
import json
import math
import re
import statistics
import sys
from isolate import ROOT, digest
from capture import QUERIES

VIEW = ["View/"+kind+axis for kind in ("Pos","Forward","Up") for axis in "XYZ"]
LOADED = "TextureStreaming/DesiredDataLoadedPercent"
PENDING = "TextureStreaming/PendingStreamInData"


def settings(path):
    log = path.with_suffix(".log").read_text(encoding="utf-8",errors="replace")
    values = dict(re.findall(r'\]([\w.]+) = "([^"]+)"\s+LastSetBy:',log))
    result = {key:values[key] for key in QUERIES}
    hardware = path.parent.name=="C"
    if result["r.RayTracing"] != str(int(hardware)):
        raise ValueError("Unexpected tracing setting")
    expected = "enabled." if hardware else "disabled."
    if "LogRendererCore: Ray tracing is "+expected not in log:
        raise ValueError("Renderer path unconfirmed")
    if path.stem!="Route":
        if '[641]LogCsvProfiler: Display: Capture Starting' not in log or (
            f'[101]LogCore: Display: Tracing Screenshot "{path.stem}" taken with size: 1920 x 1080' not in log):
            raise ValueError("Capture timing changed: "+str(path))
    return result


def lens():
    project = ROOT/"Stage"
    source = project/"Source/MuirPreview"
    if not digest(project/"Binaries/Win64/UnrealEditor-MuirPreview.dll").startswith("087e6b9a3818"):
        raise ValueError("Controller changed")
    code = "".join(p.read_text() for p in source.glob("*.cpp"))
    if "Lens->SetFieldOfView(bInspect ? 28.f : 84.342018f)" not in code or "Post.AutoExposureBias = -10;" not in code:
        raise ValueError("Check projection or exposure")


def sample(path):
    moving = path.stem == "Route"
    count = 900 if moving else 520
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))[:count]
    if len(rows) != count:
        raise ValueError(path)
    def settled(row):
        return float(row[LOADED]) >= 99.999 and float(row[PENDING]) == 0
    # CSV begins around frame 641. Keep screenshot readback at frame 1101 out of timing.
    window = rows if moving else rows[40:440]
    pose = [float(rows[459][k]) for k in VIEW]
    if not moving and any(abs(float(r[k])-v) > .001 for r in window for k,v in zip(VIEW,pose)):
        raise ValueError("Camera moved: "+str(path))
    result = dict(frames=len(window), settled_frames=sum(map(settled,window)))
    if not moving:
        result.update(camera=pose,settled_at_shot=all(map(settled,rows[450:470])))
    for key in ("FrameTime","GPUTime","GPUMem/LocalUsedMB","RayTracingGeometry/TotalResidentSizeMB"):
        data = sorted(float(row[key]) for row in window)
        if not all(map(math.isfinite,data)):
            raise ValueError(key)
        result[key] = dict(median=round(statistics.median(data),3),p95=data[math.ceil(.95*len(data))-1],peak=data[-1])
        if key == "FrameTime":
            result["over_33ms"] = sum(x>1000/30 for x in data)
            result["mean_fps"] = round(1000/statistics.mean(data),2)
    return result


if __name__ == "__main__":
    lens()
    baseline = settings(ROOT/"Review/A/Play.csv")
    for variant in sys.argv[1:]:
        folder = ROOT/"Review"/variant
        expected = dict(baseline)
        if variant=="C":
            expected["r.RayTracing"]="1"
        for path in folder.glob("*.csv"):
            actual = settings(path)
            if actual != expected:
                raise ValueError((path,actual.items()-expected.items()))
        (folder/"Renderer.json").write_text(json.dumps(expected,indent=2))
        profiles = {p.stem:sample(p) for p in sorted(folder.glob("*.csv"))}
        for name, row in profiles.items():
            if name == "Route":
                print(variant,name,row)
                continue
            if row["camera"] != sample(ROOT/"Review/A"/(name+".csv"))["camera"]:
                raise ValueError("Unmatched view "+name)
            print(variant,name,row["settled_frames"],row["settled_at_shot"],row["FrameTime"],row["mean_fps"],row["camera"][:3])
        (folder/"Summary.json").write_text(json.dumps(profiles,indent=2))

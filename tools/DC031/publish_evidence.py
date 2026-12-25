"""Verify three lossless comparisons and gather the one reviewed gameplay clip."""
import csv
import json
import math
import statistics
import subprocess
from pathlib import Path

from capture import CAMERAS
from isolate import EVIDENCE, digest

PUBLIC = Path(__file__).resolve().parents[2]/"docs/DC031"


def pixels(file):
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(file),
                                    "-f","rawvideo","-pix_fmt","rgb24","-"])


def pair(name):
    a,b = (EVIDENCE/variant/(name+".png") for variant in "AB")
    target = PUBLIC/(name+"Pair.png")
    if not target.is_file():
        subprocess.run(["ffmpeg","-v","error","-n","-i",str(a),"-i",str(b),"-filter_complex",
                        "hstack=inputs=2","-frames:v","1",str(target)],check=True)
    left,right = map(pixels,(a,b))
    stride = 1920*3
    expected = b"".join(left[i:i+stride]+right[i:i+stride] for i in range(0,len(left),stride))
    if len(left)!=len(right) or len(left)!=stride*1080 or pixels(target)!=expected:
        raise ValueError(f"Pixels changed in {name}")


def performance(file):
    with file.open(newline="", encoding="utf-8-sig") as stream:
        frames = list(csv.DictReader(stream))[:900]
    if len(frames)!=900:
        raise ValueError("Unexpected profile sample count")
    result = {"samples":len(frames),"settled_frames":sum(
        float(f["TextureStreaming/DesiredDataLoadedPercent"])>=99.999
        and float(f["TextureStreaming/PendingStreamInData"])==0 for f in frames)}
    for key in ("FrameTime","GPUTime","GPUMem/LocalUsedMB"):
        values = sorted(float(f[key]) for f in frames)
        if not all(map(math.isfinite,values)):
            raise ValueError(key)
        result[key] = {"median":statistics.median(values),"p95":values[854],"peak":values[-1]}
        if key=="FrameTime":
            result.update(mean_fps=1000/statistics.mean(values),
                          frames_over_33_33ms=sum(v>1000/30 for v in values))
    return result


def collect():
    PUBLIC.mkdir(parents=True,exist_ok=True)
    for name in CAMERAS:
        pair(name)
    folder = EVIDENCE/"Recording"
    result = json.loads((folder/"Result.json").read_bytes())
    if not result["passed"]:
        raise ValueError("Route failed")
    result["performance"] = performance(folder/"Profile.csv")
    video = folder/"Gameplay.mp4"
    target = PUBLIC/video.name
    if not target.exists():
        with video.open("rb") as source, target.open("xb") as file:
            while block:=source.read(1048576):
                file.write(block)
    if digest(target)!=digest(video) or target.stat().st_size>=100_000_000:
        raise ValueError("Unexpected public video")
    (PUBLIC/"Results.json").write_bytes((json.dumps(result,indent=2)+"\n").encode())
    files = [*(PUBLIC/(name+"Pair.png") for name in CAMERAS),target,PUBLIC/"Results.json"]
    (PUBLIC/"SHA256.txt").write_bytes("".join(
        f"{digest(f)}  {f.name}\n" for f in files).encode())
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    collect()

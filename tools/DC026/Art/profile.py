"""Parse the private CSV profiler samples and active component dumps from one matched pair."""
import csv
from datetime import datetime
import json
from math import ceil,isfinite
import re
from statistics import median
import sys
from private_stage import REPORT,sha
from run import target

METRICS=("FrameTime","GPUTime","RenderThreadTime","GameThreadTime","GPUMem/LocalUsedMB",
         "RayTracingGeometry/TotalResidentSizeMB","TextureStreaming/DesiredDataLoadedPercent",
         "TextureStreaming/PendingStreamInData")
STAMP=r"^\[([\d.\-:]+)\]\[\s*(\d+)\]"


def stats(rows,key):
    values=sorted(float(r[key]) for r in rows)
    if not all(map(isfinite,values)):
        raise ValueError(key)
    return dict(median=round(median(values),3),p95=values[ceil(.95*len(values))-1],
                min=values[0],max=values[-1])


def sample(label):
    files=list((REPORT/label).glob("*.csv"))
    path,=files
    with path.open(encoding="utf-8-sig",newline="") as file:
        rows=[]
        for row in csv.DictReader(file):
            # The footer repeats the header and can place a numeric flag under FrameTime.
            if row["FrameTime"]=="FrameTime":
                break
            rows.append(row)
    if len(rows)!=100:
        raise ValueError(f"{label} {len(rows)} samples")
    log=(REPORT/(label+".log")).read_text(encoding="utf8",errors="replace")
    profile={k:stats(rows,k) for k in METRICS}
    variables=dict(re.findall(r"^\[[\d.\-:]+\]\[\s*\d+\]"+r'([rt]\.[\w.]+) = "([^"]+)"',log,re.M))
    ray="LogRendererCore: Ray tracing is enabled." in log
    if ray!=label.endswith("HWRT") or int(variables["r.RayTracing"])!=int(ray):
        raise ValueError("Hardware state")
    if ray and profile[METRICS[5]]["max"]<=0:
        raise ValueError("No ray tracing geometry")
    shots=re.findall(STAMP+r'LogCore: Display: Tracing Screenshot "(Street|RainLater)" taken with size: 1920 x 1080',log,re.M)
    active=re.findall(STAMP+r"LogNiagara: Component '(.+?)' Asset 'NS_DuskRain' Actor '(.+?)' is Active",log,re.M)
    if len(shots)!=2 or len(active)!=2 or any(int(a[1])-int(b[1])!=2 for a,b in zip(shots,active)):
        raise ValueError("Activation not confirmed")
    wall=[datetime.strptime(s[0],"%Y.%m.%d-%H.%M.%S:%f") for s in shots]
    shots_s=(int(shots[1][1])-int(shots[0][1]))/(240 if label.startswith(("Final","Aligned")) else 144)
    return dict(csv=path.as_posix(),sha=sha(path),n=len(rows),variables=variables,hwrt=ray,
                sample=profile,shots=shots,rain=active,wall_s=(wall[1]-wall[0]).total_seconds(),
                fixed_simulation_s=shots_s,reported_counts=re.findall(r"NumParticles\((\d+)\)",log),
                vsm_warning=log.count("Non-Nanite Marking Job Queue overflow"))


if __name__=="__main__":
    name=sys.argv[1]
    result=dict(map=sha(target(name)[0]),off=sample(name),on=sample(name+"HWRT"))
    if result["off"]["shots"][0][1]!=result["on"]["shots"][0][1]:
        raise ValueError("Unmatched frames")
    with (REPORT/(name+"Profile.json")).open("x") as f:
        json.dump(result,f,indent=2)
    for k in ("off","on"):
        print(k,result[k]["sample"])

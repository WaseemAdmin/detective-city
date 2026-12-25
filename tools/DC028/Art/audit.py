"""Parse the private CSV profiler samples and active component dumps from one matched pair."""
import csv
import json
from datetime import datetime
from pathlib import Path
from math import ceil,isfinite
import re
from statistics import median
import sys
from private28 import sha,STAGE,ART,HERE,DLL,verify,write
from selected import DEST as REPORT, WORLD as MAP, previous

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
    files=list(REPORT.glob(label+"Profile.csv"))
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
    if ray or int(variables["r.RayTracing"])!=int(ray):
        raise ValueError("Hardware state")
    if label=="Normal":
        return dict(csv=path.as_posix(),sha=sha(path),n=len(rows),variables=variables,hwrt=ray,sample=profile)
    shots=re.findall(STAMP+r'LogCore: Display: Tracing Screenshot "(Street|RainLater)" taken with size: 1920 x 1080',log,re.M)
    active=re.findall(STAMP+r"LogNiagara: Component '(.+?)' Asset 'NS_DuskRain' Actor '(.+?)' is Active",log,re.M)
    if len(shots)!=2 or len(active)!=2 or any(int(a[1])-int(b[1])!=2 for a,b in zip(shots,active)):
        raise ValueError("Activation not confirmed")
    wall=[datetime.strptime(s[0],"%Y.%m.%d-%H.%M.%S:%f") for s in shots]
    shots_s=(int(shots[1][1])-int(shots[0][1]))/240
    return dict(csv=path.as_posix(),sha=sha(path),n=len(rows),variables=variables,hwrt=ray,
                sample=profile,shots=shots,rain=active,wall_s=(wall[1]-wall[0]).total_seconds(),
                fixed_simulation_s=shots_s,reported_counts=re.findall(r"NumParticles\((\d+)\)",log),
                vsm_warning=log.count("Non-Nanite Marking Job Queue overflow"))



def diagnose():
    details={}
    world="/Game/"+MAP.stem+"."+MAP.stem
    for name in ("Run","Street","Normal","Angles","Detail"):
        data=(REPORT/(name+".log")).read_text(encoding="utf-8",errors="replace")
        worlds=re.findall(r"LogWorld: Bringing World (\S+)",data)
        if worlds!=[world] or "D3D12 with Feature Level SM6 is supported and will be used" not in data:
            raise RuntimeError(name+" world or shader model")
        details[name]=dict(errors=data.count(": Error:"),material=data.count("Failed to compile Material"),
                           fallback=data.count("missing usage flag Nanite!"),vsm=data.count("Non-Nanite Marking Job Queue overflow"),
                           shots=re.findall(STAMP+r'LogCore: Display: Tracing Screenshot "(.+?)" taken with size: 1920 x 1080',data,re.M))
        if name=="Run":
            if "DC025 test=PASS" not in data:
                raise RuntimeError("Movement")
            folder=Path(re.search(r"DC025 output=(.+)",data).group(1).strip()).resolve()
            if folder.parent!=STAGE/"Saved" or len(list(folder.glob("*.png")))!=14:
                raise ValueError(folder)
    return details,folder


def main():
    report=dict(matched=sample("Street"),ordinary=sample("Normal"),map=sha(MAP),dll=sha(STAGE/DLL))
    report["diagnosis"],folder=diagnose()
    for label in ("matched","ordinary"):
        print(label,report[label]["sample"])
    for k,v in report["diagnosis"].items():
        print(k,{name:count for name,count in v.items() if name!="shots"})
    if "freeze" not in sys.argv:
        return
    verify()
    if previous()!=json.loads((REPORT/"First.json").read_bytes()):
        raise RuntimeError("First changed")
    if any(v["errors"] or v["material"] or v["fallback"] for v in report["diagnosis"].values()):
        raise RuntimeError("Check log diagnostics before freeze")
    write(REPORT/"Profile.json",report)
    inventory={MAP,STAGE/DLL,STAGE/"MuirPreview.uproject",STAGE.parent/"Protected.json"}
    for root in (ART,REPORT,folder,STAGE/"Content/BenchmarkArtB",STAGE/"Content/DC028Edges",
                 STAGE/"Content/BenchmarkArt",STAGE/"Content/DC028Road",STAGE/"Source",STAGE/"Config",HERE,
                 HERE.parent/"Road",HERE.parent/"Stage"):
        inventory.update(p for p in root.rglob("*") if p.is_file() and p.suffix!=".pyc")
    manifest={**previous(),**{path.as_posix():sha(path) for path in sorted(inventory)}}
    write(REPORT/"Manifest.json",manifest)
    if any(sha(Path(key))!=value for key,value in manifest.items()):
        raise RuntimeError("Drift")
    print(folder,len(manifest),sha(REPORT/"Manifest.json"))


if __name__=="__main__":
    main()

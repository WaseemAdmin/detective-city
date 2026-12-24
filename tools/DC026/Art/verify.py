"""Run the original route tests against this level, retaining the historic movement reference."""
import contextlib
import csv
import json
from pathlib import Path
import sys
from private_stage import STAGE,BASE,REPORT,TOOLS,HERE,ROOT,sha,verify
from run import MAP,CORRECTED,ALIGNED,target

sys.path.insert(0,str(TOOLS/"DC025/Movement"))
import check_passage as passage
import check_run as sprint


def check_run_log(folder,label):
    passage.require(label in ("","Final","Aligned"),"Unknown capture label")
    world=target(label)[1]
    log=(REPORT/(label+"Run.log")).read_text(encoding="utf-8-sig").splitlines()
    worlds=[line.split("Bringing World ")[1].split()[0] for line in log if "LogWorld: Bringing World " in line]
    outputs=[Path(line.split("DC025 output=")[1]) for line in log if "DC025 output=" in line]
    results=[line for line in log if "DC025 test=" in line]
    passage.require(worlds==[world+"."+Path(world).name],"Wrong test world")
    passage.require(outputs==[folder],"Wrong test folder")
    passage.require(len(results)==1 and "test=PASS " in results[0] and "saved=1" in results[0],"Missing saved PASS")


def regression(folder,label):
    check_run_log(folder,label)
    passage.STAGE=STAGE
    passage.staged()
    route=folder/"route.csv"
    groups=passage.route(route)
    passage.verify_stops(groups)
    passage.check_boom(groups,REPORT/(label+"Map.json"))
    passage.images(folder)
    passage.require(sprint.BASE.is_relative_to(BASE) and sha(sprint.BASE).startswith("b8ece87d3227"),
                    "Wrong freight benchmark")
    old=sprint.compare(sprint.BASE,False)
    new=sprint.compare(route,True)
    passage.require(new<old,"Freight clearance")
    sprint.running(folder)
    protected=[]
    for group in ("BeforeRun-cf0a40a","BeforePivot-05492336"):
        with (BASE/"Saved"/group/"hashes.csv").open(encoding="utf-8-sig") as f:
            protected.extend(csv.DictReader(f))
    passage.require(protected and all(sha(Path(r["Path"]))==r["Hash"].lower() for r in protected),"Backup drift")
    print("DC025 backup records",len(protected))
    path=target(label)[0]
    print("DC026",path,sha(path),folder)
    verify()


def manifest(name):
    verify()
    files=[MAP]
    if ALIGNED.exists():
        files.append(ALIGNED)
        files.extend(p for p in (STAGE/"Content/AlignedBedding").rglob("*") if p.is_file())
        old=json.loads((REPORT/"RejectedManifest.json").read_bytes())
        frozen={p:h for p,h in old.items() if Path(p).is_relative_to(ROOT)}
        passage.require(all(sha(Path(p))==h for p,h in frozen.items()),"Rejected evidence drift")
        print("Rejected and prior records retained",len(frozen))
    if CORRECTED.exists():
        old=json.loads((REPORT/"FirstManifest.json").read_bytes())
        frozen={p:h for p,h in old.items() if Path(p).is_relative_to(ROOT)}
        passage.require(all(sha(Path(p))==h for p,h in frozen.items()),"First drift")
        print("First private records retained",len(frozen))
        files.append(CORRECTED)
        files.extend(p for p in (STAGE/"Content/SettsAssets").rglob("*") if p.is_file())
    for folder in (STAGE/"Content/DuskAssets",ROOT/"Models",REPORT,HERE):
        files.extend(p for p in folder.rglob("*") if p.is_file())
    for folder in (STAGE/"Saved").glob("MuirPassage-*"):
        files.extend(p for p in folder.iterdir() if p.is_file())
    index={p.as_posix():sha(p) for p in sorted(files)}
    path=REPORT/(name+".json")
    with path.open("x") as f:
        json.dump(index,f,indent=2)
    print(path,sha(path),len(index))


if __name__=="__main__":
    if sys.argv[1]=="manifest":
        manifest(sys.argv[2])
    else:
        folder=STAGE/"Saved"/sys.argv[1]
        if folder.parent!=STAGE/"Saved" or not folder.name.startswith("MuirPassage-"):
            raise ValueError(folder)
        with (REPORT/(folder.name+".txt")).open("x") as out,contextlib.redirect_stdout(out):
            regression(folder,sys.argv[2] if len(sys.argv)>2 else "")
        print((REPORT/(folder.name+".txt")).read_text())

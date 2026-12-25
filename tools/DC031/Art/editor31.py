"""Run one guarded offscreen editor operation in DC031 Stage."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from paths31 import HERE,OUT,STAGE,ROOT,digest,verify,write

UE=ROOT.parents[1]/"Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe"
MAP=STAGE/"Content/LivingSutherlandPassage.umap"
BEFORE_COLLISION="11b6bee700572418a7b0ba79dff78a0937e27b3405bd9b914feaf6ab8eb5120b"
BEFORE_MATERIAL="2e4d7c8a1034c084e504f569783a59ee44f5d44cb8d3710ee69ef604ff861044"

def preserve_material_baseline():
    if digest(MAP)!=BEFORE_MATERIAL:
        raise RuntimeError("Unexpected pre-material map")
    previous=OUT/"Manifest.json"
    records=json.loads(previous.read_bytes())
    if any(digest(Path(p))!=h for p,h in records.items()):
        raise RuntimeError("Previous manifest drift")
    backup=OUT/"PreMaterial"
    backup.mkdir(exist_ok=True)
    files=[MAP,*sorted((STAGE/"Content/DC031").rglob("*.uasset"))]
    copy={}
    for path in files:
        target=backup/"Content"/path.relative_to(STAGE/"Content")
        target.parent.mkdir(exist_ok=True,parents=True)
        copy[target]=records[path.as_posix()]
        if not target.exists():
            shutil.copyfile(path,target)
    review=ROOT/"Review/RejectedMaterials-B"
    if not review.exists():
        review=ROOT/"Review/B"
    for path in review.iterdir():
        if path.is_file() and path.suffix in (".log",".png"):
            target=backup/"ReviewB"/path.name
            target.parent.mkdir(exist_ok=True)
            if not target.exists():
                shutil.copyfile(path,target)
            copy[target]=digest(path)
    if not (backup/"Manifest.json").exists():
        shutil.copyfile(previous,backup/"Manifest.json")
    copy[backup/"Manifest.json"]=digest(previous)
    if any(digest(p)!=h for p,h in copy.items()):
        raise RuntimeError("Material backup failed")
    return copy

def main(step):
    script,success={"survey":("survey31","survey verified"),"build":("build31","living map reopened"),
                    "reopen":("reopen31","living map reopened"),"freeze":("reopen31","living map reopened"),
                    "fittings":("fittings31","living map reopened"),
                    "material":("material31","material recovery verified")}[step]
    OUT.mkdir(exist_ok=True,parents=True)
    file=OUT/(step+".log")
    read_only=step in ("reopen","freeze")
    if file.exists() or MAP.exists()!=(read_only or step in ("fittings","material")):
        raise FileExistsError(file)
    verify()
    before={p:digest(p) for p in (MAP,*sorted((STAGE/"Content/DC031").rglob("*.uasset")))} if read_only else {}
    if step=="fittings":
        if digest(MAP)!=BEFORE_COLLISION:
            raise RuntimeError("Unexpected map revision")
        backup=OUT/"BeforeFittings.umap"
        with backup.open("xb") as f:
            f.write(MAP.read_bytes())
        before={p:digest(p) for p in (STAGE/"Content/DC031").rglob("*.uasset")}
        before[backup]=BEFORE_COLLISION
        before[OUT/"build.log"]=digest(OUT/"build.log")
    if step=="material":
        before=preserve_material_baseline()
    hide=subprocess.STARTUPINFO()
    hide.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    hide.wShowWindow=subprocess.SW_HIDE
    args=[str(UE),str(STAGE/"MuirPreview.uproject"),"/Engine/Maps/Entry","-RenderOffscreen","-dx12","-sm6",
          "-NoLiveCoding","-unattended","-nop4","-nosplash","-NoAnalytics","-NoSound","-corelimit=5",
          "-abslog="+str(file),"-ExecutePythonScript="+str(HERE/(script+".py"))]
    result=subprocess.run(args,startupinfo=hide,timeout=900,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    data=file.read_text(encoding="utf-8",errors="replace")
    for line in data.splitlines():
        if "LogPython: DC031" in line or "LogPython: Error:" in line:
            print(line[:280])
    result.check_returncode()
    if "DC031 "+success not in data:
        raise RuntimeError(file)
    verify()
    if any(digest(p)!=sha for p,sha in before.items()):
        raise RuntimeError("Read-only verification changed an integrated package")
    if read_only or step in ("build","fittings","material"):
        paths=[MAP]+[p for p in (STAGE/"Content/DC031").rglob("*") if p.is_file()]
        paths += [p for p in OUT.iterdir() if p.is_file() and p.suffix in (".json",".log",".fbx",".glb",".umap")
                  and p.name!="Lore.log"]
        name="MaterialManifest.json" if step=="material" else "Manifest.json"
        pins={p.as_posix():digest(p) for p in sorted(paths)}
        if step=="material":
            pins.update((p.as_posix(),h) for p,h in before.items())
        write(name,pins)
        print("DC031 manifest",digest(OUT/name))

if __name__=="__main__":
    main(sys.argv[1])

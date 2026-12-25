"""Bounded noninteractive editor operations. No play or game command."""
import json
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT=Path("C:/Hackathon/DC029")
STAGE=ROOT/"Stage"
OUT=STAGE/"Saved/Art"
UE=Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
HERE=Path(__file__).resolve().parent
MAP=STAGE/"Content/LightingBSutherlandPassage.umap"
FINAL=STAGE/"Content/LightingFinalSutherlandPassage.umap"
B_HASH="af60eed540e3de4ea607ec7cb9b96ba1b01357c1e61ad59596dc1e9ed903c439"
CLONE_HASH="221660f196b8fd389627a16bd5fa25abf18f51549489ebfe03e8bb386f8f9f75"

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def verify():
    hashes=json.loads((ROOT/"Protected.json").read_bytes())
    if len(hashes)!=3975:
        raise ValueError(len(hashes))
    for p,h in hashes.items():
        if digest(Path(p))!=h.lower():
            raise ValueError(p)
    print("DC029 protected",len(hashes),flush=True)

def baseline():
    files=list((STAGE/"Content/Lighting29").rglob("*.uasset"))
    if len(files)!=8 or digest(MAP)!=B_HASH:
        raise ValueError("B or its material library changed")
    return {p.as_posix():digest(p) for p in [MAP,OUT/"Map.json",*files]}

def main(task):
    name,success={"audit":("survey29","audit saved"),"build":("light29","map saved"),
                  "final":("correct29","final saved")}[task]
    OUT.mkdir(exist_ok=True,parents=True)
    log=OUT/("final-recovery.log" if task=="final" else task+".log")
    target=FINAL if task=="final" else MAP
    if log.exists() or (task!="final" and target.exists()):
        raise FileExistsError(task)
    if task=="final":
        from freight29 import measure
        print(measure()["bounds"],flush=True)
        preserved=baseline()
        if (OUT/"Final.json").exists():
            raise FileExistsError("Final evidence")
        # UE persisted the unmodified template before the original collision guard.
        if digest(FINAL)!=CLONE_HASH or not (OUT/"final.log").exists():
            raise RuntimeError("Unexpected partial template")
        backup=OUT/"TemplateBeforeCorrection.umap"
        with backup.open("xb") as f:
            f.write(FINAL.read_bytes())
        if digest(backup)!=CLONE_HASH:
            raise RuntimeError("Backup failed")
        preserved[backup.as_posix()]=CLONE_HASH
        preserved[(OUT/"final.log").as_posix()]=digest(OUT/"final.log")
    verify()
    info=subprocess.STARTUPINFO()
    info.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow=subprocess.SW_HIDE
    args=[str(UE),str(STAGE/"MuirPreview.uproject"),"/Engine/Maps/Entry","-RenderOffscreen","-dx12","-sm6",
          "-NoLiveCoding","-unattended","-nop4","-nosplash","-NoAnalytics","-NoSound","-corelimit=5",
          "-abslog="+str(log),"-ExecutePythonScript="+str(HERE/(name+".py"))]
    result=subprocess.run(args,startupinfo=info,timeout=900,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    data=log.read_text(encoding="utf-8",errors="replace")
    for line in data.splitlines():
        if "LogPython: DC029" in line or ": Error:" in line:
            print(line[:260])
    result.check_returncode()
    if "DC029 "+success not in data:
        raise RuntimeError("Review log")
    if task in ("build","final"):
        verify()
        if task=="final":
            if any(digest(Path(path))!=sha for path,sha in preserved.items()) or len(baseline())!=10:
                raise RuntimeError("B preservation")
            with (OUT/"FinalHashes.json").open("x",encoding="utf-8") as f:
                json.dump({**preserved,target.as_posix():digest(target)},f,indent=2)
        print("saved",digest(target))

if __name__=="__main__":
    main(sys.argv[1])

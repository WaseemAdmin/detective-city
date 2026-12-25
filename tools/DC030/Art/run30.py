"""Run one guarded Blender export or one unattended editor operation."""
import subprocess
import sys
from paths30 import HERE,OUT,STAGE,ROOT,digest,verify,write

UE=ROOT.parents[1]/"Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe"
BLENDER=ROOT.parents[1]/"Program Files/Blender Foundation/Blender 5.3/blender.exe"

def main(step):
    suffix={"audit":"baseline audited","fit":"garment validated","refit":"garment validated",
            "integrate":"studio reopened","recover":"studio reopened"}[step]
    OUT.mkdir(exist_ok=True,parents=True)
    file=OUT/(step+".log")
    if file.exists():
        raise FileExistsError(file)
    verify()
    hide=subprocess.STARTUPINFO()
    hide.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    hide.wShowWindow=subprocess.SW_HIDE
    if step in ("fit","refit"):
        args=[str(BLENDER),"--background","--factory-startup","--python-exit-code","1","--python",str(HERE/"tailor30.py")]
    else:
        script={"audit":"audit30.py","integrate":"integrate30.py","recover":"recover30.py"}[step]
        args=[str(UE),str(STAGE/"MuirPreview.uproject"),"/Engine/Maps/Entry","-RenderOffscreen","-dx12","-sm6",
              "-NoLiveCoding","-unattended","-nop4","-nosplash","-NoAnalytics","-NoSound","-corelimit=5",
              "-abslog="+str(file),"-ExecutePythonScript="+str(HERE/script)]
    if step in ("fit","refit"):
        with file.open("xb") as stream:
            result=subprocess.run(args,startupinfo=hide,timeout=900,stdout=stream,stderr=subprocess.STDOUT)
    else:
        result=subprocess.run(args,startupinfo=hide,timeout=900,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    data=file.read_text(encoding="utf-8",errors="replace")
    for line in data.splitlines():
        if "LogPython: DC030" in line or line.startswith("DC030 ") or "LogPython: Error:" in line or "Error:" in line and step in ("fit","refit"):
            print(line[:280])
    result.check_returncode()
    if "DC030 "+suffix not in data:
        raise RuntimeError(file)
    verify()
    if step in ("integrate","recover"):
        paths=[p for p in (STAGE/"Content/DC030").rglob("*") if p.is_file()]
        paths += [p for p in OUT.iterdir() if p.is_file() and p.suffix in (".json",".fbx",".log")]
        write("Manifest.json",{p.as_posix():digest(p) for p in sorted(paths)})

if __name__=="__main__":
    main(sys.argv[1])

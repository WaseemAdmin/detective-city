"""Only hidden editor integration and finite 1890 test. No interactive launch."""
from pathlib import Path
import subprocess
import sys
from isolate import PROJECT, REPORT, STAGE, verify, sha

EDITOR=Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
HERE=Path(__file__).resolve().parent
MAP=STAGE/"Content/SutherlandPassage.umap"



def run(mode):
    verify()
    log=REPORT/(mode+".log")
    if log.exists():
        raise FileExistsError(log)
    if mode=="Setup":
        if MAP.exists() or (STAGE/"Content/PassageAssets").exists():
            raise FileExistsError("New project content required")
        args=["/Engine/Maps/Entry","-ExecutePythonScript="+str(HERE/"integrate.py")]
    elif mode in ("Test","WarmStreet") and MAP.is_file() and (REPORT/"Map.json").exists():
        args=["/Game/SutherlandPassage","-game","-windowed","-ResX=1920","-ResY=1080",
              "-ForceRes","-Muir1890","-MuirPassageTest"]
        if mode=="WarmStreet":
            # Give asset compilation 720 frames at the matched lens. Exit before the second shot.
            if sha(MAP)!="62e48186a97039add0d8dad3b70643d874b2c3607cfd4841fdd33e855924edff":
                raise ValueError("Map changed")
            args+=["-UseFixedTimeStep","-FPS=240","-Seconds=4.1"]
    else:
        raise ValueError("Check test preconditions")
    info=subprocess.STARTUPINFO()
    info.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow=subprocess.SW_HIDE
    print("DC025",mode,flush=True)
    job=subprocess.run([str(EDITOR),str(PROJECT),*args,"-sm6","-dx12","-unattended","-NoAnalytics",
                        "-NoLiveCoding","-nosplash","-corelimit=4","-nop4","-NoSound","-abslog="+str(log)],
                       timeout=600,startupinfo=info,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    verify()
    lines=log.read_text("utf-8",errors="replace").splitlines()
    for i,line in enumerate(lines,1):
        if any(tag in line for tag in ("LogPython: DC025","LogTemp: Display: DC025","LogPython: Error:","Fatal error:")):
            print(i,line[29:215])
    print("Errors",sum(": Error:" in s for s in lines),"shader failures",sum("Failed to compile Material" in s for s in lines))
    job.check_returncode()
    if not any("D3D12 with Feature Level SM6 is supported and will be used" in line for line in lines):
        raise RuntimeError("SM6 not confirmed")
    print("Map",sha(MAP))
    if mode=="Test":
        if not any("DC025 test=PASS" in s for s in lines):
            raise RuntimeError("Movement test failed")
        folder=max((STAGE/"Saved").glob("MuirPassage-*"),key=lambda path:path.stat().st_mtime)
        print(folder)
        subprocess.run([sys.executable,"-B",str(HERE.parent/"Movement/check_passage.py"),str(folder)], check=True)


if __name__=="__main__":
    run(sys.argv[1])

"""Guarded finite UE processes. No interactive editor or game."""
import subprocess
import sys
from private_stage import REPORT,STAGE,PROJECT,HERE,DLL,sha,verify
from pathlib import Path

UE=Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
LEVEL="/Game/DuskSutherlandPassage"
MAP=STAGE/"Content/DuskSutherlandPassage.umap"
FINAL="/Game/SettsSutherlandPassage"
CORRECTED=STAGE/"Content/SettsSutherlandPassage.umap"
READY="/Game/ClockSutherlandPassage"
ALIGNED=STAGE/"Content/ClockSutherlandPassage.umap"


def target(name):
    if name.startswith("Aligned"):
        return ALIGNED,READY
    if name.startswith("Final"):
        return CORRECTED,FINAL
    return MAP,LEVEL


def launch(name,extra,commands=()):
    log=REPORT/(name+".log")
    if log.exists() or not sha(STAGE/DLL).startswith("087e6b9a3818"):
        raise ValueError("Check run destination or DLL")
    start=subprocess.STARTUPINFO()
    start.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    start.wShowWindow=subprocess.SW_HIDE
    args=[str(UE),str(PROJECT),*extra,"-dx12","-sm6","-NoLiveCoding","-unattended","-nop4",
          "-nosplash","-NoAnalytics","-NoSound","-corelimit=5","-abslog="+str(log)]
    cmd=subprocess.list2cmdline(args)
    if commands:
        cmd+=' -ExecCmds="'+",".join(commands)+'"'
    if len(cmd)>16300:
        raise ValueError(len(cmd))
    (REPORT/(name+".txt")).write_text(cmd)
    print("DC026",name,"start",flush=True)
    job=subprocess.run(cmd,startupinfo=start,timeout=1050,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    data=log.read_text("utf-8",errors="replace")
    for line in data.splitlines():
        if any(s in line for s in ("LogPython: DC026","LogPython: Error:","DC025 test=","DC025 output=",
                                    "Failed to compile Material","Fatal error:","LogRendererCore: Ray tracing")):
            print(line[:235])
    job.check_returncode()
    if "D3D12 with Feature Level SM6 is supported and will be used" not in data:
        raise RuntimeError("SM6 not confirmed")
    print("errors",data.count(": Error:"),"map",sha(target(name)[0]),flush=True)
    return data


def game(name,flags,commands=()):
    path,level=target(name)
    before=sha(path)
    data=launch(name,[level,"-game","-RenderOffscreen","-windowed","-ResX=1920","-ResY=1080",
                      "-ForceRes","-Muir1890",*flags],commands)
    if sha(path)!=before or "DC025 map="+level.split("/")[-1] not in data:
        raise ValueError("Reopen check")
    return data


if __name__=="__main__":
    if sys.argv[1]=="Setup":
        if MAP.exists():
            raise FileExistsError(MAP)
        data=launch("Setup",["/Engine/Maps/Entry","-ExecutePythonScript="+str(HERE/"stage.py")])
        if "DC026 saved "+LEVEL not in data:
            raise RuntimeError("Map was not saved")
        verify()
    elif sys.argv[1]=="Seat":
        if CORRECTED.exists() or not sha(MAP).startswith("14d67d61cfac"):
            raise ValueError("Check first map")
        data=launch("Seat",["/Engine/Maps/Entry","-ExecutePythonScript="+str(HERE/"seat.py")])
        if "DC026 saved "+FINAL not in data:
            raise RuntimeError("Correction was not saved")
        verify()
    elif sys.argv[1]=="Align":
        if ALIGNED.exists() or not sha(CORRECTED).startswith("1c4eb3252c3f"):
            raise ValueError("Check input map")
        data=launch("AlignedSetup",["/Engine/Maps/Entry","-ExecutePythonScript="+str(HERE/"align.py")])
        if "DC026 saved "+READY not in data:
            raise RuntimeError("Alignment was not saved")
        verify()
    elif sys.argv[1] in ("Run","FinalRun","AlignedRun"):
        game(sys.argv[1],["-MuirRunTest"])
        verify()

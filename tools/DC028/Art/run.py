"""Guarded finite UE processes. No interactive editor or game."""
import subprocess
import sys
from private28 import REPORT,STAGE,PROJECT,HERE,DLL,sha,verify,LEVEL,MAP
from pathlib import Path

UE=Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")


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
    print("DC028",name,"start",flush=True)
    job=subprocess.run(cmd,startupinfo=start,timeout=1050,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    data=log.read_text("utf-8",errors="replace")
    for line in data.splitlines():
        if any(s in line for s in ("LogPython: DC028","LogPython: Error:","DC025 test=","DC025 output=",
                                    "Failed to compile Material","Fatal error:","LogRendererCore: Ray tracing")):
            print(line[:235])
    job.check_returncode()
    if "D3D12 with Feature Level SM6 is supported and will be used" not in data:
        raise RuntimeError("SM6 not confirmed")
    print("errors",data.count(": Error:"),"map",sha(MAP),flush=True)
    return data


def game(name,flags,commands=()):
    path,level=MAP,LEVEL
    before=sha(path)
    data=launch(name,[level,"-game","-RenderOffscreen","-windowed","-ResX=1920","-ResY=1080",
                      "-ForceRes","-Muir1890",*flags],commands)
    if sha(path)!=before or "DC025 map="+level.split("/")[-1] not in data:
        raise ValueError("Reopen check")
    return data


if __name__=="__main__":
    if sys.argv[1]=="Setup":
        verify()
        if MAP.exists():
            raise FileExistsError(MAP)
        data=launch("Setup",["/Engine/Maps/Entry","-RenderOffscreen","-ExecutePythonScript="+str(HERE/"stage.py")])
        if "DC028 saved "+LEVEL not in data:
            raise RuntimeError("Map was not saved")
        verify()
    elif sys.argv[1]=="Run":
        data=game("Run",["-MuirRunTest"])
        if "DC025 test=PASS" not in data:
            raise RuntimeError("Inspect route")
        verify()

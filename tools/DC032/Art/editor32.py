"""Run the isolated workshop editor build and freeze the private handoff."""
from pathlib import Path
import subprocess
from paths32 import HERE,OUT,STAGE,TEMPLATE,TOOLS,digest,preserve,write

UE=Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
MAP=STAGE/"Content/WorkshopSutherlandPassage.umap"
ART=STAGE/"Content/DC032"


def listed(root):
    return {p for p in root.rglob("*") if p.is_file()}


def build():
    log=OUT/"build.log"
    if ART.exists() or (OUT/"Manifest.json").exists():
        raise FileExistsError("Expected a fresh DC032 asset namespace")
    if MAP.exists():
        if digest(MAP)!=TEMPLATE or not log.is_file():
            raise RuntimeError("Unexpected candidate state")
        with (OUT/"Template.umap").open("xb") as f:
            f.write(MAP.read_bytes())
        log=OUT/"build-recovery.log"
    if log.exists():
        raise FileExistsError(log)
    protected=preserve()
    before=listed(STAGE/"Content")
    hide=subprocess.STARTUPINFO()
    hide.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    hide.wShowWindow=subprocess.SW_HIDE
    args=[str(UE),str(STAGE/"MuirPreview.uproject"),"/Engine/Maps/Entry","-RenderOffscreen","-dx12","-sm6",
          "-NoLiveCoding","-unattended","-nop4","-nosplash","-NoAnalytics","-NoSound","-corelimit=5",
          "-abslog="+str(log),"-ExecutePythonScript="+str(HERE/"stage32.py")]
    proc=subprocess.run(args,startupinfo=hide,timeout=900,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    output=log.read_text(encoding="utf-8",errors="replace")
    for line in output.splitlines():
        if "LogPython: DC032" in line or "LogPython: Error:" in line:
            print(line[:420])
    proc.check_returncode()
    if "DC032 workshop reopened " not in output or "LogPython: Error:" in output:
        raise RuntimeError(f"Unverified integration. See {log}")
    if any("Failed to compile Material" in row and "/Game/DC032" in row for row in output.splitlines()):
        raise RuntimeError("New material failed shader compilation")
    assert preserve()==protected,"Inherited packages changed"
    after=listed(STAGE/"Content")
    additions=after-before
    if before-after or not MAP.is_file() or any(p!=MAP and not p.is_relative_to(ART) for p in additions):
        raise RuntimeError("Changes escaped the candidate map and DC032 namespace")
    entries={MAP} | additions | listed(OUT/"Geometry") | set(HERE.glob("*.py"))
    entries.update(OUT/n for n in ("Before.json","Geometry.json","Workshop.json","build.log"))
    entries.add(log)
    if (OUT/"Template.umap").is_file():
        entries.add(OUT/"Template.umap")
    register=TOOLS/"DC032/Scans/coverage.json"
    if register.is_file():
        entries.add(register)
    write("Manifest.json",{p.as_posix():digest(p) for p in sorted(entries)})
    print(f"DC032 protected {len(protected)}, manifest {len(entries)}",flush=True)
    print("DC032 map",digest(MAP),flush=True)
    print("DC032 manifest",digest(OUT/"Manifest.json"),flush=True)


if __name__=="__main__":
    build()

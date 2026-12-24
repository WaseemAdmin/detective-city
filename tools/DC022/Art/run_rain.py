"""RainCourt UE 5.9 integration. Run with the engine Python interpreter and -B."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rain_basis import (APPLIED, ASSETS, BASE, CONTENT, FRAMES, LEVEL, MAP, MODULES,
                        PROJECT, TOOLS, digest, module, read, record)
from rain_evidence import SHOTS, sequence, timing, verify_rain

EDITOR = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
PRIOR = FRAMES/"originals.json"
TIMING = FRAMES/"Timing.json"
MANIFEST = FRAMES/"SHA256.txt"


def inputs():
    files = [*HERE.glob("*.py"), TOOLS/"DC021/Art/court_basis.py", HERE.parent/"Scans/coverage.json"]
    for group in MODULES:
        main = module(group)
        if not main.is_file():
            raise FileNotFoundError(main)
        files.extend(p for p in main.parent.rglob("*") if p.suffix in (".py", ".glb", ".json"))
    return sorted(files)


def originals():
    files = [p for p in CONTENT.rglob("*") if p.suffix in (".umap", ".uasset")
             and p != MAP and ASSETS not in p.parents]
    for folder in ("Config", "Source"):
        files.extend(p for p in (PROJECT.parent/folder).rglob("*") if p.is_file())
    return {f.relative_to(PROJECT.parent).as_posix(): digest(f) for f in [PROJECT, *files]}


def check_originals():
    expected = read(PRIOR)
    if expected["Content/ClockmakerCourt.umap"] != BASE or originals() != expected:
        raise RuntimeError("Pre-existing content, settings or sources changed")
    print(f"Verified {len(expected)} original files", flush=True)


def preview():
    # Observe only existing editor IDs and creation times, without reading user command lines.
    script = ("Get-Process -Name UnrealEditor,CityStudy -ErrorAction SilentlyContinue | "
              "Select-Object Id,ProcessName,@{Name='Created';Expression={$_.StartTime.ToUniversalTime().Ticks}} "
              "| ConvertTo-Json -Compress")
    result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                            capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
    data = json.loads(result.stdout.strip() or "[]")
    return data if isinstance(data, list) else [data]


def preflight():
    for path in (FRAMES, MAP, ASSETS):
        if path.exists():
            raise FileExistsError(path)
    for path in inputs():
        if path.suffix == ".py":
            compile(path.read_bytes(), str(path), "exec")
        print(digest(path)[:12], path.name)
    before = originals()
    if before.get("Content/ClockmakerCourt.umap") != BASE:
        raise ValueError("ClockmakerCourt revision mismatch")
    print(f"Ready. {len(before)} originals", flush=True)
    return before


def launch(name, args, commands=()):
    log = FRAMES/(name+".log")
    if log.exists():
        raise FileExistsError(log)
    base = [str(EDITOR), str(PROJECT), *args, "-dx12", "-sm6", "-NoLiveCoding", "-unattended",
            "-nosplash", "-nop4", "-NoSound", f"-abslog={log}"]
    command = subprocess.list2cmdline(base)
    if commands:
        command += ' -ExecCmds="' + ",".join(commands) + '"'
    if len(command) >= 16384:
        raise ValueError("Command exceeds UE 5.9 limit")
    record(FRAMES/(name+"Command.json"), dict(command=command, events=commands))
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    print(subprocess.list2cmdline(base), flush=True)
    subprocess.run(command, startupinfo=info, check=True, timeout=600)
    return log.read_text(encoding="utf-8", errors="replace")


def build():
    before = preflight()
    FRAMES.mkdir()
    record(PRIOR, before)
    record(FRAMES/"PreviewBefore.json", preview())
    record(FRAMES/"Inputs.json", {str(f): digest(f) for f in inputs()})
    log = launch("Stage", [f"-ExecutePythonScript={HERE/'RainCourt.py'}"])
    if "DC022 saved RainCourt" not in log:
        raise RuntimeError("\n".join(line for line in log.splitlines() if "LogPython:" in line)[-2000:])
    capture()


def capture():
    if not MAP.is_file() or any((FRAMES/(k+".png")).exists() for k in SHOTS):
        raise RuntimeError("Expected saved map and fresh captures")
    check_originals()
    before = digest(MAP)
    log = launch("Capture", [LEVEL, "-game", "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes"],
                 sequence(read(APPLIED)["rig"]))
    record(FRAMES/"PreviewAfter.json", preview())
    if before != digest(MAP):
        raise RuntimeError("Map changed during game session")
    record(TIMING, timing(log))
    files = [MAP, *sorted(ASSETS.rglob("*.uasset")), *sorted(FRAMES.glob("*.png")),
             *sorted(FRAMES.glob("*.json")), FRAMES/"Stage.log", FRAMES/"Capture.log"]
    with MANIFEST.open("x", encoding="utf-8") as file:
        for path in files:
            file.write(f"{digest(path)}  {path}\n")
        for path, sha in read(FRAMES/"Inputs.json").items():
            file.write(f"{sha}  {path}\n")
    verify()


def verify():
    check_originals()
    log = (FRAMES/"Capture.log").read_text(encoding="utf-8", errors="replace")
    if "FindPlayerStart:" in log:
        raise RuntimeError("Blocked pawn start")
    for marker in ("LoadMap: /Game/RainCourt", "D3D12 with Feature Level SM6 is supported and will be used",
                   "Game class is 'GameModeBase'"):
        if marker not in log:
            raise RuntimeError(f"Missing evidence {marker}")
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        expected, path = line.split("  ", 1)
        if digest(Path(path)) != expected:
            raise RuntimeError(f"Changed file {path}")
    print(digest(MAP), MAP.name)
    hashes = set()
    for name in SHOTS:
        path = FRAMES/(name+".png")
        header = path.read_bytes()[:24]
        if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack_from(">II", header, 16) != (1920, 1080):
            raise ValueError(f"Bad capture {path}")
        sha = digest(path)
        if sha in hashes:
            raise ValueError(f"Duplicate capture {path}")
        print(sha, path.name)
        hashes.add(sha)
    for name in ("Stage", "Capture"):
        lines = (FRAMES/(name+".log")).read_text(encoding="utf-8", errors="replace").splitlines()
        failures = [line for line in lines if "Failed to compile Material" in line or ": Error:" in line]
        if failures:
            raise RuntimeError("\n".join(failures[:5]))
    verify_rain(read(TIMING), read(APPLIED))
    print("Observed editors", read(FRAMES/"PreviewBefore.json"), "then", read(FRAMES/"PreviewAfter.json"))


if __name__ == "__main__":
    actions = {fn.__name__: fn for fn in (preflight, build, capture, verify)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    actions[parser.parse_args().action]()

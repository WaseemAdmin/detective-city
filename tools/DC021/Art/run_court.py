"""Guarded first integration and one native DX12 game session. Use UE 5.9 Python -B."""
import argparse
from pathlib import Path
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"DC016/Art")]
from court_basis import (ASSETS, BASE, CONTENT, FRAMES, LEVEL, MAP, PARTS, PROJECT,
                         ROAD, SCANS, SHOP, checked_scans, digest, part_bounds, read, record)
from court_wall import ARCHIVE, ZIP_HASH, PRIVATE, private_inputs
from run_oldtown import EDITOR

INPUTS = {SCANS: "fd5153bc2654", ROAD: "bc02b2a3a284", ROAD.with_name("granite.py"): "9aac86f20932",
          SHOP/"Joinery.glb": "15ba996c8a58", SHOP/"Display.glb": "b13984e72fde",
          SHOP/"Lantern.glb": "fc272cc0a115", SHOP/"shop.json": "39fc144f6326"}
PRIOR = FRAMES/"originals.json"
APPLIED = FRAMES/"Applied.json"
MANIFEST = FRAMES/"SHA256.txt"
SHOTS = ("Hero", "Ground", "Shop", "Masonry")
QUERIES = ("r.AntiAliasingMethod", "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod",
           "r.VolumetricFog", "r.SkyAtmosphere", "r.Substrate", "r.Nanite", "r.Shadow.Virtual.Enable")


def originals():
    files = [p for p in CONTENT.rglob("*") if p.suffix in (".umap", ".uasset")
             and p != MAP and ASSETS not in p.parents]
    for folder in ("Config", "Source"):
        files.extend(p for p in (PROJECT.parent/folder).rglob("*") if p.is_file())
    return {f.relative_to(PROJECT.parent).as_posix(): digest(f) for f in [PROJECT, *files]}


def check_originals():
    expected = read(PRIOR)
    if expected["Content/WatchClose.umap"] != BASE or originals() != expected:
        raise RuntimeError("Pre-existing content, settings or sources changed")
    print(f"Verified {len(expected)} original files", flush=True)


def preflight():
    for path in (FRAMES, MAP, ASSETS, PRIVATE):
        if path.exists():
            raise FileExistsError(path)
    for path, prefix in INPUTS.items():
        if not digest(path).startswith(prefix):
            raise RuntimeError(f"Unverified input {path.name}")
    for path in [*HERE.glob("*.py"), ROAD, ROAD.with_name("granite.py")]:
        compile(path.read_bytes(), str(path), "exec")
    for name in PARTS:
        print(name, part_bounds(SHOP/(name+".glb")))
    if digest(ARCHIVE) != ZIP_HASH or not all(checked_scans()[key] for key in ("paving", "timber")):
        raise RuntimeError("Missing or unexpected scans")
    before = originals()
    if before.get("Content/WatchClose.umap") != BASE:
        raise ValueError("WatchClose revision mismatch")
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
    record(FRAMES/(name+"Command.json"), dict(command=command, events=commands))
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    print(subprocess.list2cmdline(base), flush=True)
    subprocess.run(command, startupinfo=info, check=True, timeout=540)
    return log.read_text(encoding="utf-8", errors="replace")


def sequence(evidence):
    # The auto camera keeps the same exposure and lens. Only its running instance moves.
    hero = evidence["rig"]["camera"]
    if not hero.startswith("CameraActor_") or not hero.removeprefix("CameraActor_").isdigit():
        raise ValueError("Unexpected camera name")
    events = list(QUERIES)

    def shot(frame, name):
        path = (FRAMES/(name+".png")).as_posix()
        events.append("DEFER "*frame+f"Shot filename={path} -nosuffix")

    def angle(frame, x, y, z, pitch, yaw):
        pose = f"'(X={x},Y={y},Z={z})' '(Pitch={pitch},Yaw={yaw},Roll=0)'"
        events.append("DEFER "*frame+f"KE {hero} K2_TeleportTo {pose}")

    shot(108, "Hero")
    angle(116, -217, 126, 56, -22, 13)
    shot(163, "Ground")
    x, y, z = evidence["shop"]["display_cm"]
    angle(171, x+103, y-182, z+18, 1, 116)
    shot(226, "Shop")
    angle(234, 635, 333, 268, 24, 44)
    shot(281, "Masonry")
    events.append("DEFER "*291+"Quit")
    return events


def capture():
    if not MAP.is_file() or any((FRAMES/(k+".png")).exists() for k in SHOTS):
        raise RuntimeError("Expected saved map and fresh captures")
    check_originals()
    before = digest(MAP)
    launch("Capture", [LEVEL, "-game", "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes"],
           sequence(read(APPLIED)))
    if before != digest(MAP):
        raise RuntimeError("Map changed during game session")
    files = [MAP, *sorted(ASSETS.rglob("*.uasset")), *sorted(FRAMES.glob("*.png")),
             *sorted(FRAMES.glob("*.json")), FRAMES/"Stage.log", FRAMES/"Capture.log",
             *sorted(HERE.glob("*.py")), *INPUTS]
    with MANIFEST.open("x", encoding="utf-8") as record_file:
        for path in files:
            record_file.write(f"{digest(path)}  {path}\n")
    verify()


def build():
    before = preflight()
    FRAMES.mkdir()
    record(PRIOR, before)
    private_inputs()
    log = launch("Stage", [f"-ExecutePythonScript={HERE/'ClockmakerCourt.py'}"])
    if "DC021 saved ClockmakerCourt" not in log:
        raise RuntimeError("\n".join(line for line in log.splitlines() if "LogPython:" in line)[-1800:])
    capture()


def verify():
    check_originals()
    log = (FRAMES/"Capture.log").read_text(encoding="utf-8", errors="replace")
    if "FindPlayerStart:" in log:
        raise RuntimeError("Blocked pawn start")
    for marker in ("LoadMap: /Game/ClockmakerCourt", "D3D12 with Feature Level SM6 is supported and will be used",
                   "Game class is 'GameModeBase'"):
        if marker not in log:
            raise RuntimeError(f"Missing evidence {marker}")
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        expected, path = line.split("  ", 1)
        if digest(Path(path)) != expected:
            raise RuntimeError(f"Changed file {path}")
    print(digest(MAP), MAP.name)
    for name in SHOTS:
        path = FRAMES/(name+".png")
        header = path.read_bytes()[:24]
        if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack_from(">II", header, 16) != (1920, 1080):
            raise ValueError(f"Bad capture {path}")
        print(digest(path), path.name)
    for name in ("Stage", "Capture"):
        lines = (FRAMES/(name+".log")).read_text(encoding="utf-8", errors="replace").splitlines()
        failures = [line for line in lines if "Failed to compile Material" in line or ": Error:" in line]
        if failures:
            raise RuntimeError("\n".join(failures[:5]))


if __name__ == "__main__":
    actions = {fn.__name__: fn for fn in (preflight, build, capture, verify)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    actions[parser.parse_args().action]()

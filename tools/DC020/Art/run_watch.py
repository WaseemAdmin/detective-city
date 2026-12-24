"""Guard the first build, reopen with the local hero camera, and verify preservation."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "DC016/Art"))
from run_oldtown import ROOT, CONTENT, PROJECT, EDITOR, digest, launch

FRAMES = ROOT / "WatchCloseFrames"
MAP = CONTENT / "WatchClose.umap"
ASSETS = CONTENT / "WatchCloseAssets"
PRIOR = FRAMES / "originals.json"
PNG = FRAMES / "Hero.png"
MANIFEST = FRAMES / "SHA256.txt"
BASE = "1a228574260692afff03fb78cfbfcdec849859231ccace33c8b9f12952394c2e"
INPUTS = {
    "Frontage/HeroFront.glb": "8ecb1d60ca04abb0d7f293ad2d3157cf940a9d7120b26f78e871748765a67322",
    "Life/WatchMarket.glb": "ca63defecf94b8ead89b9e187fdc7b9e29b94fc8fe895fd3c744dc7d02195cd5",
    "Life/life.py": "d9e5c889fd96fdc9bdc99a35fd3bce109316a93877a4c48fe7d23bc3b8ee3671",
    "Hero/WatchDetective.glb": "0e4b274b1d5be089192ddf7fcb2145d1bffa2d6b29d59f4d09bff74398c9ca14",
    "Hero/hero.py": "0d7a8fce923467aa15c52be2d820ec4756207733e3f62218ea4d8b7d2416ca28",
}


def originals():
    files = [p for p in CONTENT.rglob("*") if p.suffix in (".umap", ".uasset")
             and p != MAP and ASSETS not in p.parents]
    for folder in ("Config", "Source"):
        files.extend(p for p in (PROJECT.parent/folder).rglob("*") if p.is_file())
    return {f.relative_to(PROJECT.parent).as_posix(): digest(f) for f in [PROJECT, *files]}


def check_originals():
    expected = json.loads(PRIOR.read_text(encoding="utf-8"))
    if expected["Content/GaslightClose.umap"] != BASE or originals() != expected:
        raise RuntimeError("Pre-existing content, settings or source changed")
    print(f"Verified {len(expected)} original files")


def preflight():
    for path in (FRAMES, MAP, ASSETS):
        if path.exists():
            raise FileExistsError(path)
    for name, sha in INPUTS.items():
        if digest(HERE.parent/name) != sha:
            raise RuntimeError(f"Unverified input {name}")
    for path in [*HERE.glob("*.py"), HERE.parent/"Hero/hero.py", HERE.parent/"Life/life.py"]:
        compile(path.read_bytes(), str(path), "exec")
    before = originals()
    if before.get("Content/GaslightClose.umap") != BASE:
        raise ValueError("GaslightClose revision mismatch")
    print(f"Ready. {len(before)} original files and {len(INPUTS)} verified inputs", flush=True)
    return before


def build():
    before = preflight()
    FRAMES.mkdir()
    PRIOR.write_text(json.dumps(before, sort_keys=True, indent=2), encoding="utf-8")
    log = launch(FRAMES, "Stage", f"-ExecutePythonScript={HERE / 'WatchClose.py'}")
    if "DC020 saved WatchClose" not in log:
        raise RuntimeError("\n".join(line for line in log.splitlines() if "LogPython:" in line)[-1800:])
    capture()


def capture():
    log = FRAMES/"Capture.log"
    if not MAP.is_file() or any(p.exists() for p in (PNG, log, MANIFEST)):
        raise RuntimeError("Expected saved map and fresh output paths")
    check_originals()
    # Each DEFER goes to the next tick in UEngine::TickDeferredCommands.
    commands = ["r.AntiAliasingMethod", "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod",
                "DEFER "*120 + f"Shot filename={PNG.as_posix()} -nosuffix", "DEFER "*132 + "Quit"]
    args = [str(EDITOR), str(PROJECT), "/Game/WatchClose", "-game", "-dx12", "-sm6",
            "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes", "-NoLiveCoding",
            "-unattended", "-nosplash", "-nop4", "-NoSound", f"-abslog={log}"]
    command = subprocess.list2cmdline(args) + ' -ExecCmds="' + ",".join(commands) + '"'
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    print(subprocess.list2cmdline(args), flush=True)
    subprocess.run(command, startupinfo=info, check=True, timeout=240)
    files = [MAP, *sorted(ASSETS.rglob("*.uasset")), PNG, FRAMES/"Stage.log", log, PRIOR,
             *sorted(HERE.glob("*.py")), *(HERE.parent/name for name in INPUTS)]
    with MANIFEST.open("x", encoding="utf-8") as record:
        for path in files:
            record.write(f"{digest(path)}  {path}\n")
    verify()


def verify():
    check_originals()
    log = (FRAMES/"Capture.log").read_text(encoding="utf-8", errors="replace")
    for marker in ("LoadMap: /Game/WatchClose", "D3D12 with Feature Level SM6 is supported and will be used",
                   "Game class is 'GameModeBase'"):
        if marker not in log:
            raise RuntimeError(f"No capture evidence for {marker}")
    header = PNG.read_bytes()[:24]
    if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack_from(">II", header, 16) != (1920, 1080):
        raise ValueError(f"Bad capture {PNG}")
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        expected, path = line.split("  ", 1)
        if digest(Path(path)) != expected:
            raise RuntimeError(f"Changed file {path}")
    for path in (MAP, PNG):
        print(digest(path), path.name)


if __name__ == "__main__":
    actions = {fn.__name__: fn for fn in (preflight, build, capture, verify)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    actions[parser.parse_args().action]()

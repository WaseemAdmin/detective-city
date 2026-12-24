"""Use the existing UE 5.9 Python interpreter to stage and capture the isolated map."""
import argparse
import hashlib
from pathlib import Path
import struct
import subprocess

from block import FRAMES, GEOMETRY, ROOT, derive


EDITOR = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
PROJECT = ROOT / "Unreal/CityStudy.uproject"
CONTENT = PROJECT.parent / "Content"
MAP = CONTENT / "OldTown.umap"
ASSETS = CONTENT / "OldTownAssets"
ENTRY = Path(__file__).with_name("OldTown.py").resolve()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def baseline():
    if digest(CONTENT / "MorningLightPaved.umap") != (
            "899fec99ab95d9f95e71cdbe6f411e2b1c272127e251f21c34953d6f3d2d65d5"):
        raise RuntimeError("MorningLightPaved changed")
    return {f: digest(f) for f in (CONTENT / "PavedBlock").rglob("*.uasset")}


def launch(folder, name, *args):
    log = folder / (name + ".log")
    if log.exists():
        raise FileExistsError(log)
    command = [str(EDITOR), str(PROJECT), *args, "-NoLiveCoding", "-unattended", "-nosplash",
               "-nop4", "-NoSound", "-dx12", "-sm6", f"-abslog={log}"]
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    print(subprocess.list2cmdline(command), flush=True)
    subprocess.run(command, startupinfo=info, check=True)
    return log.read_text(encoding="utf-8", errors="replace")


def verify(folder):
    print(digest(MAP), MAP)
    for label in ("Approach", "Threshold", "Portrait"):
        path = folder / (label + ".png")
        header = path.read_bytes()[:24]
        if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack_from(">II", header, 16) != (1920, 1080):
            raise RuntimeError(f"Bad capture {path}")
        print(digest(path), path)


def build(refine=False):
    prior = baseline()
    folder = FRAMES / "Final"
    if refine:
        if digest(MAP) != "70b5cc9a6d4affa5471e6be8c8b7d79fa042a3dd6e772d95b731c7279104855d":
            raise RuntimeError("Only the initial OldTown revision may be refined")
        entry = ENTRY.with_name("terrace.py")
    else:
        for path in (FRAMES, MAP, ASSETS):
            if path.exists():
                raise FileExistsError(path)
        street = derive()
        FRAMES.mkdir()
        with GEOMETRY.open("xb") as out:
            out.write(street)
        entry = ENTRY
    folder.mkdir()
    result = launch(folder, "Stage", f"-ExecutePythonScript={entry}")
    if "DC016 saved OldTown" not in result or not MAP.is_file():
        errors = [line for line in result.splitlines() if "LogPython:" in line]
        raise RuntimeError("\n".join(errors[-18:]))
    if prior != baseline():
        raise RuntimeError("Original material or mesh files changed")
    launch(folder, "Capture", "/Game/OldTown", "-game", "-windowed", "-ResX=1920", "-ResY=1080",
           "-ForceRes", "-dc015Capture", f"-dc015Output={folder}")
    verify(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "refine", "verify"))
    args = parser.parse_args()
    if args.action == "verify":
        verify(FRAMES / "Final")
    else:
        build(args.action == "refine")

"""Stage, reopen via CityStudy -game and verify the four matched PNGs."""
import argparse
import json
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "DC016/Art")]
from run_oldtown import ROOT, CONTENT, digest, launch
import setts


FRAMES = ROOT / "RainyCloseFrames"
MAP = CONTENT / "RainyClose.umap"
ASSETS = CONTENT / "RainyCloseAssets"
PRIOR = FRAMES / "originals.json"
SHOTS = ("Approach", "Threshold", "Portrait", "GreyCard")
FIRST = FRAMES / "First"
FINAL = FRAMES / "Final"


def originals():
    return {p.relative_to(CONTENT).as_posix(): digest(p) for p in CONTENT.rglob("*")
            if p.suffix in (".umap", ".uasset") and p != MAP and ASSETS not in p.parents}


def verify(folder):
    expected = json.loads(PRIOR.read_text(encoding="utf-8"))
    if originals() != expected:
        raise RuntimeError("Original package set or content changed")
    print(f"Preserved {len(expected)} original map and asset hashes")
    print(digest(MAP), MAP)
    for label in SHOTS:
        path = folder / (label + ".png")
        with path.open("rb") as file:
            data = file.read(24)
        if data[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack_from(">II", data, 16) != (1920, 1080):
            raise RuntimeError(f"Bad capture {path}")
        print(digest(path), path)
    if digest(folder/"Approach.png") == digest(folder/"GreyCard.png"):
        raise RuntimeError("Identical fixed views. Check time-driven effects.")


def capture(folder=FRAMES):
    if not MAP.is_file() or any((folder/(s + ".png")).exists() for s in SHOTS):
        raise RuntimeError("Expected saved RainyClose and fresh frame paths")
    log = launch(folder, "Capture", "/Game/RainyClose", "-game", "-windowed",
                 "-ResX=1920", "-ResY=1080", "-ForceRes", "-dc015Capture", f"-dc015Output={folder}")
    if "LoadMap: /Game/RainyClose" not in log or "D3D12 with Feature Level SM6" not in log:
        raise RuntimeError("Missing RainyClose DX12 SM6 load evidence")
    verify(folder)


def check_first(finished):
    manifest = FIRST / "SHA256.txt"
    if digest(manifest) != "3e21f9f76b79ff24155797fff845c7f38a54aa132cdd5c55940e6c0d1a743683":
        raise RuntimeError("Backup manifest changed")
    for line in manifest.read_text("ascii").splitlines():
        expected, relative = line.split("  ", 1)
        if digest(FIRST / relative) != expected.lower():
            raise RuntimeError(f"Backup mismatch {relative}")
        if relative.startswith("Content/") and not (finished and relative.endswith(".umap")):
            if digest(CONTENT.parent / relative) != expected.lower():
                raise RuntimeError(f"Changed first package {relative}")
    print("Verified first-pass backup and retained packages", flush=True)


def refine():
    check_first(False)
    verify(FRAMES)
    for source in HERE.glob("*.py"):
        compile(source.read_bytes(), str(source), "exec")
    FINAL.mkdir()
    log = launch(FINAL, "Stage", f"-ExecutePythonScript={HERE / 'scatter.py'}")
    if "DC017 saved finished RainyClose" not in log:
        raise RuntimeError("\n".join(line for line in log.splitlines() if "LogPython:" in line)[-1700:])
    check_first(True)
    capture(FINAL)
    files = [MAP, *ASSETS.rglob("*.uasset"), *FINAL.glob("*.png"), *FINAL.glob("*.log"),
             *HERE.parent.rglob("*.py"), HERE.parent/"Life/Delivery.glb"]
    (FINAL/"SHA256.txt").write_text("".join(f"{digest(p)}  {p}\n" for p in files), encoding="utf-8")


def selected():
    if FIRST.exists():
        finished = digest(MAP) != digest(FIRST/"Content/RainyClose.umap")
        check_first(finished)
        if finished:
            for line in (FINAL/"SHA256.txt").read_text(encoding="utf-8").splitlines():
                expected, name = line.split("  ", 1)
                if digest(Path(name)) != expected:
                    raise RuntimeError(f"Final mismatch {name}")
            return verify(FINAL)
    verify(FRAMES)


def build():
    for path in (FRAMES, MAP, ASSETS):
        if path.exists():
            raise FileExistsError(path)
    for source in (HERE.parent/"Rain/rain.py", HERE.parent/"Life/life.py", *HERE.glob("*.py")):
        compile(source.read_bytes(), str(source), "exec")
    if digest(HERE.parent/"Life/Delivery.glb") != (
            "deeb8f44195f6b1d0bd9e4e66e9ed785791d856aca603b5a8e4be65bf0f5f313"):
        raise ValueError("Unexpected delivery revision")
    FRAMES.mkdir()
    PRIOR.write_text(json.dumps(originals(), sort_keys=True, indent=2), encoding="utf-8")
    setts.write(FRAMES / "Courses.glb")
    result = launch(FRAMES, "Stage", f"-ExecutePythonScript={HERE / 'RainyClose.py'}")
    if "DC017 saved RainyClose" not in result:
        raise RuntimeError("Check Stage.log for the editor failure")
    capture()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "capture", "verify", "refine"))
    {"build": build, "capture": capture, "verify": selected, "refine": refine}[parser.parse_args().action]()

"""Build only into unused paths, reopen the saved map and pin the evidence."""
import argparse
import json
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "DC016/Art")]
from run_oldtown import ROOT, CONTENT, digest, launch
from stair_clearance import derive


FRAMES = ROOT / "BellCloseFrames"
MAP = CONTENT / "BellClose.umap"
ASSETS = CONTENT / "BellCloseAssets"
PRIOR = FRAMES / "originals.json"
SHOTS = ("Approach", "Threshold", "Portrait", "GreyCard")
BASE = "44bc4162d352be5a297a54f353f90af5db1b23b81ed70186670d875e4a9572e0"


def originals():
    return {f.relative_to(CONTENT).as_posix(): digest(f) for f in CONTENT.rglob("*")
            if f.suffix in (".umap", ".uasset") and f != MAP and ASSETS not in f.parents}


def integrity():
    expected = json.loads(PRIOR.read_text(encoding="utf-8"))
    if expected["RainyClose.umap"] != BASE or originals() != expected:
        raise RuntimeError("Pre-existing content changed")
    print(f"Verified {len(expected)} original packages")


def verify():
    integrity()
    log = (FRAMES / "Capture.log").read_text(encoding="utf-8", errors="replace")
    for token in ("LoadMap: /Game/BellClose", "D3D12 with Feature Level SM6 is supported and will be used"):
        if token not in log:
            raise RuntimeError(f"No capture evidence for {token}")
    for path in [MAP, *(FRAMES / (label + ".png") for label in SHOTS)]:
        if path.suffix == ".png":
            header = path.read_bytes()[:24]
            if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack_from(">II", header, 16) != (1920, 1080):
                raise ValueError(f"Bad capture {path}")
        print(digest(path), path.name)
    if digest(FRAMES/"Approach.png") == digest(FRAMES/"GreyCard.png"):
        raise ValueError("Identical fixed views, check rain")
    for line in (FRAMES/"SHA256.txt").read_text(encoding="utf-8").splitlines():
        expected, path = line.split("  ", 1)
        if digest(Path(path)) != expected:
            raise RuntimeError(f"Changed file {path}")


def capture():
    if not MAP.is_file() or any((FRAMES/(s + ".png")).exists() for s in SHOTS):
        raise RuntimeError("Expected saved map and fresh capture paths")
    integrity()
    launch(FRAMES, "Capture", "/Game/BellClose", "-game", "-windowed", "-ResX=1920",
           "-ResY=1080", "-ForceRes", "-dc015Capture", f"-dc015Output={FRAMES}",
           "-ExecCmds=r.AntiAliasingMethod,r.DynamicGlobalIlluminationMethod,r.ReflectionMethod")
    files = [MAP, *ASSETS.rglob("*.uasset"), *FRAMES.glob("*.png"), *FRAMES.glob("*.log"),
             FRAMES/"StairStreet.glb", PRIOR, *HERE.parent.rglob("*.py"),
             HERE.parent/"Bridge/Bridge.glb", HERE.parent/"Bridge/lights.json"]
    with (FRAMES/"SHA256.txt").open("x", encoding="utf-8") as record:
        for path in files:
            record.write(f"{digest(path)}  {path}\n")
    verify()


def build():
    for path in (FRAMES, MAP, ASSETS):
        if path.exists():
            raise FileExistsError(path)
    for source in (*HERE.glob("*.py"), HERE.parent/"Details/details.py"):
        compile(source.read_bytes(), str(source), "exec")
    inputs = {
        "Bridge/Bridge.glb": "550422d59bd129624693bd27366fd2e4f130519d7509498a628c38894a60b6a2",
        "Bridge/lights.json": "f484104afd5b4608a7b69e2434a92a54874d8aa6643794088f8a31c3d5671bc5",
        "Details/details.py": "1ad2f7d3d1bb27238068e063c662f30d19fcc1576a1642a8893bf5da24c38fa0",
    }
    for path, expected in inputs.items():
        if digest(HERE.parent/path) != expected:
            raise RuntimeError(f"Unverified input {path}")
    before = originals()
    if before.get("RainyClose.umap") != BASE:
        raise ValueError("RainyClose revision mismatch")
    street = derive()
    FRAMES.mkdir()
    PRIOR.write_text(json.dumps(before, sort_keys=True, indent=2), encoding="utf-8")
    (FRAMES/"StairStreet.glb").write_bytes(street)
    log = launch(FRAMES, "Stage", f"-ExecutePythonScript={HERE / 'BellClose.py'}")
    if "DC018 saved BellClose" not in log:
        raise RuntimeError("\n".join(line for line in log.splitlines() if "LogPython:" in line)[-1800:])
    capture()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "capture", "verify"))
    {"build": build, "capture": capture, "verify": verify}[parser.parse_args().action]()

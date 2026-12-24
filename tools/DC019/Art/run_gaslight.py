"""Use the UE 5.9 interpreter. One isolated build, then a separate -game capture."""
import argparse
import json
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "DC016/Art"))
from run_oldtown import ROOT, CONTENT, digest, launch


FRAMES = ROOT / "GaslightCloseFrames"
MAP = CONTENT / "GaslightClose.umap"
ASSETS = CONTENT / "GaslightCloseAssets"
PRIOR = FRAMES / "originals.json"
SHOTS = ("Approach", "Threshold", "Portrait", "GreyCard")
BASE = "7dc7de89e3fb758d986125e088be7d4b845850bae3df657f7402113e05119ff5"
INPUTS = (HERE.parent/"Road/road.py", HERE.parent/"Frontage/Frontage.glb")
OPTICS = HERE.parent/"Road/sett_optics.py"


def originals():
    return {f.relative_to(CONTENT).as_posix(): digest(f) for f in CONTENT.rglob("*")
            if f.suffix in (".umap", ".uasset") and f != MAP and ASSETS not in f.parents}


def check_originals():
    expected = json.loads(PRIOR.read_text(encoding="utf-8"))
    if expected["BellClose.umap"] != BASE or originals() != expected:
        raise RuntimeError("Pre-existing content changed")
    print(f"Verified {len(expected)} original packages")


def verify():
    check_originals()
    log = (FRAMES/"Capture.log").read_text(encoding="utf-8", errors="replace")
    for token in ("LoadMap: /Game/GaslightClose", "D3D12 with Feature Level SM6 is supported and will be used"):
        if token not in log:
            raise RuntimeError(f"No capture evidence for {token}")
    print(digest(MAP), MAP.name)
    for label in SHOTS:
        path = FRAMES / (label + ".png")
        header = path.read_bytes()[:24]
        if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack_from(">II", header, 16) != (1920, 1080):
            raise ValueError(f"Bad capture {path}")
        print(digest(path), path.name)
    if digest(FRAMES/"Approach.png") == digest(FRAMES/"GreyCard.png"):
        raise RuntimeError("Fixed poses identical, inspect the animated materials")
    for line in (FRAMES/"SHA256.txt").read_text(encoding="utf-8").splitlines():
        expected, path = line.split("  ", 1)
        if digest(Path(path)) != expected:
            raise RuntimeError(f"Changed file {path}")


def capture():
    if not MAP.is_file() or any((FRAMES/(s + ".png")).exists() for s in SHOTS):
        raise RuntimeError("Expected saved map and fresh captures")
    check_originals()
    launch(FRAMES, "Capture", "/Game/GaslightClose", "-game", "-windowed", "-ResX=1920",
           "-ResY=1080", "-ForceRes", "-dc015Capture", f"-dc015Output={FRAMES}",
           "-ExecCmds=r.AntiAliasingMethod,r.DynamicGlobalIlluminationMethod,r.ReflectionMethod")
    files = [MAP, *ASSETS.rglob("*.uasset"), *FRAMES.glob("*.png"), *FRAMES.glob("*.log"),
             PRIOR, *HERE.glob("*.py"), *INPUTS, OPTICS]
    with (FRAMES/"SHA256.txt").open("x", encoding="utf-8") as record:
        for path in files:
            record.write(f"{digest(path)}  {path}\n")
    verify()


def build(road, frontage):
    for path in (FRAMES, MAP, ASSETS):
        if path.exists():
            raise FileExistsError(path)
    if not digest(OPTICS).startswith("961b07f4423b"):
        raise RuntimeError("Unexpected ripple code")
    for source in (*HERE.glob("*.py"), INPUTS[0], OPTICS):
        compile(source.read_bytes(), str(source), "exec")
    for path, expected in zip(INPUTS, (road, frontage)):
        if digest(path) != expected.lower():
            raise RuntimeError(f"Unverified input {path}")
    before = originals()
    if before.get("BellClose.umap") != BASE:
        raise ValueError("BellClose revision mismatch")
    FRAMES.mkdir()
    PRIOR.write_text(json.dumps(before, sort_keys=True, indent=2), encoding="utf-8")
    log = launch(FRAMES, "Stage", f"-ExecutePythonScript={HERE / 'GaslightClose.py'}")
    if "DC019 saved GaslightClose" not in log:
        raise RuntimeError("\n".join(line for line in log.splitlines() if "LogPython:" in line)[-1800:])
    capture()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    stage = commands.add_parser("build")
    stage.add_argument("road", help="SHA256 of road.py")
    stage.add_argument("frontage", help="SHA256 of Frontage.glb")
    commands.add_parser("capture")
    commands.add_parser("verify")
    args = parser.parse_args()
    if args.action == "build":
        build(args.road, args.frontage)
    else:
        {"capture": capture, "verify": verify}[args.action]()

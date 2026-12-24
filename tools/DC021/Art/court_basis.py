"""Shared guards and physical units for the editor and native capture runner."""
import hashlib
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1]
PROJECT = Path("C:/Hackathon/DC015/Unreal/CityStudy.uproject")
FRAMES = PROJECT.parents[1]/"ClockmakerCourtFrames"
CONTENT = PROJECT.parent/"Content"
LEVEL = "/Game/ClockmakerCourt"
ROOT = LEVEL+"Assets"
MAP = CONTENT/"ClockmakerCourt.umap"
ASSETS = CONTENT/"ClockmakerCourtAssets"
BASE = "22dbf7c6b67beb3aefc2c72fe90949a23da6b0757a0fa7a1e4513e872ae60429"
TRANSFER = TOOLS.parent/".band/stage/DC021-Art/Shop"
SHOP = TRANSFER if TRANSFER.is_dir() else HERE.parent/"Shop"
PARTS = ("Joinery", "Display", "Lantern")
SCANS = HERE.parent/"Scans/scans.json"
ROAD = HERE.parent/"Surface/surface.py"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def record(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, sort_keys=True, indent=2)


def checked_scans():
    data = read(SCANS)
    for key in ("paving", "timber"):
        spec = data[key]
        if spec is None:
            continue
        if spec["license"] != "CC0" or spec["normal_y"] not in ("GL", "DX") or min(spec["tile_m"]) <= 0:
            raise ValueError(f"Unverified scan metadata for {key}")
        for channel in ("color", "normal", "roughness"):
            path = Path(spec[channel])
            if not path.is_absolute() or digest(path) != spec["sha256"][channel].lower():
                raise ValueError(f"Unexpected {key} {channel} map")
    return data


def part_bounds(path):
    # Blender exports baked (right, height, -uphill) metres. UE uses (uphill, right, height) cm.
    with path.open("rb") as f:
        magic, version, _, size, kind = struct.unpack("<4sIII4s", f.read(20))
        if (magic, version, kind) != (b"glTF", 2, b"JSON"):
            raise ValueError(f"Invalid GLB {path}")
        gltf = json.loads(f.read(size))
    mesh, = gltf["meshes"]
    positions = [gltf["accessors"][p["attributes"]["POSITION"]] for p in mesh["primitives"]]
    lo = [min(a["min"][i] for a in positions)*100 for i in range(3)]
    hi = [max(a["max"][i] for a in positions)*100 for i in range(3)]
    bounds = (-hi[2], lo[0], lo[1], -lo[2], hi[0], hi[1])
    if not (-500 <= bounds[0] < bounds[3] <= 1000 and -425 <= bounds[1] < bounds[4] <= 575):
        raise ValueError(f"Outside the court {path} {bounds}")
    return bounds

"""Clone the selected DC030 project with its wardrobe and sole calibration."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path("C:/Hackathon/DC031")
BASE = ROOT.parent / "DC030/Stage"
STAGE = ROOT / "Stage"
EVIDENCE = ROOT / "Review"
RECORD = ROOT / "Protected.json"
WORLD = "LightingFinalSutherlandPassage"
FINAL = "LivingSutherlandPassage"
MAP_SHA = "27388003ea4160e0cb4c406219b115b6364e790a3176c5d58353f9cc315bf59f"
SHOES = Path("Saved/Motion/SolesB.json")
BLUEPRINT = Path("Content/DC030/BP_Daniel030.uasset")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(records):
    for path, expected in records.items():
        if digest(Path(path)) != expected:
            raise RuntimeError(f"Protected input changed: {path}")
    print("Verified", len(records), flush=True)


def clone():
    if digest(BASE / f"Content/{WORLD}.umap") != MAP_SHA:
        raise ValueError("Wrong DC030 street")
    if not digest(BASE / BLUEPRINT).startswith("55a9e664040f"):
        raise ValueError("Wrong DC030 Daniel")
    if not digest(BASE / SHOES).startswith("1a7e6290cb79"):
        raise ValueError("Wrong calibration profile")
    verify(json.loads((BASE.parent / "Protected.json").read_bytes()))
    verify(json.loads((BASE / "Saved/Art030/Manifest.json").read_bytes()))
    ROOT.mkdir()
    protected = {}
    copies = {}
    for part in ("Binaries", "Config", "Content", "Source", "MuirPreview.uproject", SHOES):
        source = BASE / part
        files = [source] if source.is_file() else sorted(source.rglob("*"))
        for path in files:
            if not path.is_file():
                continue
            checksum = digest(path)
            target = STAGE / path.relative_to(BASE)
            target.parent.mkdir(parents=True, exist_ok=True)
            with path.open("rb") as original, target.open("xb") as copy:
                shutil.copyfileobj(original, copy, length=1048576)
            protected[path.as_posix()] = checksum
            copies[target.as_posix()] = checksum
    verify(protected)
    verify(copies)
    with RECORD.open("x", encoding="utf-8") as file:
        json.dump(protected, file, indent=2)


if __name__ == "__main__":
    if sys.argv[1:] == ["verify"]:
        verify(json.loads(RECORD.read_bytes()))
    else:
        clone()

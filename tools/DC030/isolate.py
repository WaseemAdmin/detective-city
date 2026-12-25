"""Copy the verified DC029 playable project into a private editing stage."""
import json
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path("C:/Hackathon/DC030")
BASE = ROOT.parent / "DC029/Stage"
STAGE = ROOT / "Stage"
RECORD = ROOT / "Protected.json"
WORLD = "LightingFinalSutherlandPassage"
BASELINE_HASH = "27388003ea4160e0cb4c406219b115b6364e790a3176c5d58353f9cc315bf59f"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(records):
    for path, expected in records.items():
        if digest(Path(path)) != expected:
            raise RuntimeError(path)
    print("Verified", len(records), flush=True)


def clone():
    if digest(BASE / f"Content/{WORLD}.umap") != BASELINE_HASH:
        raise ValueError("Unexpected DC029 baseline")
    verify(json.loads((BASE.parent / "Protected.json").read_bytes()))
    verify(json.loads((BASE / "Saved/Art/FinalHashes.json").read_bytes()))
    ROOT.mkdir()
    protected = {}
    copies = {}
    for folder in ("Config", "Source", "Content", "Binaries", "MuirPreview.uproject"):
        source = BASE / folder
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
    with RECORD.open("x", encoding="utf-8") as output:
        json.dump(protected, output, indent=2)


if __name__ == "__main__":
    if sys.argv[1:] == ["verify"]:
        verify(json.loads(RECORD.read_bytes()))
    else:
        clone()

"""Clone the selected street for independent renderer trials."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path("C:/Hackathon/DC029")
BASE = ROOT.parent / "DC028/Stage"
RECORD = ROOT / "Protected.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(records):
    for path, expected in records.items():
        if digest(Path(path)) != expected:
            raise RuntimeError(path)
    print("Verified", len(records), flush=True)


def clone():
    if not digest(BASE / "Content/BenchmarkBSutherlandPassage.umap").startswith("649557f90575"):
        raise ValueError("Unexpected baseline")
    for name in ("Manifest", "First"):
        verify(json.loads((BASE / f"Saved/EvidenceB/{name}.json").read_bytes()))
    ROOT.mkdir()
    records = {}
    for part in ("Binaries", "Config", "Content", "Source", "MuirPreview.uproject"):
        item = BASE / part
        for src in ([item] if item.is_file() else item.rglob("*")):
            if not src.is_file():
                continue
            checksum = digest(src)
            records[str(src)] = checksum
            for name in ("Stage", "Control"):
                dst = ROOT / name / src.relative_to(BASE)
                dst.parent.mkdir(parents=True, exist_ok=True)
                with src.open("rb") as source, dst.open("xb") as target:
                    shutil.copyfileobj(source, target, 1048576)
                records[str(dst)] = checksum
    with RECORD.open("x") as stream:
        json.dump(records, stream, indent=2)
    verify(records)


if __name__ == "__main__":
    verify(json.loads(RECORD.read_bytes())) if sys.argv[1:] == ["verify"] else clone()

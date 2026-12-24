"""Prepare only content and inherited config in the external preview project."""
from pathlib import Path
import hashlib
import json
import shutil

BASE = Path("C:/Hackathon/DC024/Stage")
ROOT = Path("C:/Hackathon/DC025")
STAGE = ROOT/"Stage"
REPORT = ROOT/"Evidence"
PROJECT = STAGE/"MuirPreview.uproject"


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def verify():
    files = json.loads((REPORT/"Originals.json").read_bytes())
    for path, digest in files.items():
        if sha(Path(path)) != digest:
            raise RuntimeError(f"Original mismatch {path}")
    print("Verified",len(files),"protected entries",flush=True)


def isolate():
    if not sha(BASE/"Content/MuirWorkshop.umap").startswith("a568e9b764b3"):
        raise ValueError("Unexpected baseline")
    if REPORT.exists() or (STAGE/"Content").exists():
        raise FileExistsError("Require new preview")
    REPORT.mkdir(parents=True)
    entries = {}
    for source in (BASE/"Config", BASE/"Content", BASE/"Saved/MuirTest", BASE/"MuirPreview.uproject"):
        for path in ([source] if source.is_file() else sorted(source.rglob("*"))):
            if not path.is_file():
                continue
            entries[str(path)] = sha(path)
            if source.name not in ("Config","Content"):
                continue
            target = STAGE/path.relative_to(BASE)
            if target.exists() and source.name=="Config":
                continue
            target.parent.mkdir(exist_ok=True,parents=True)
            with path.open("rb") as src,target.open("xb") as dst:
                shutil.copyfileobj(src,dst)
            if sha(target)!=entries[str(path)]:
                raise RuntimeError("Copy drift")
            if source.name=="Content":
                entries[str(target)] = entries[str(path)]
    with (REPORT/"Originals.json").open("x") as file:
        json.dump(entries,file,indent=2)
    verify()


if __name__=="__main__":
    isolate()

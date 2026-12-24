"""One isolated stage, no writes to the original project or the scout's files."""
from pathlib import Path
import hashlib
import json
import shutil

ROOT=Path("C:/Hackathon/DC026")
BASE=ROOT.parent/"DC025/Stage"
STAGE=ROOT/"Stage"
REPORT=ROOT/"Evidence"
PROJECT=STAGE/"MuirPreview.uproject"
DLL="Binaries/Win64/UnrealEditor-MuirPreview.dll"
MAP="Content/SutherlandPassage.umap"
STREET="Saved/MuirPassage-CD03E95342AC0A61B90EA0988C48A98D/Street.png"
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def verify():
    hashes=json.loads((REPORT/"Protected.json").read_bytes())
    for path,digest in hashes.items():
        if sha(Path(path))!=digest:
            raise RuntimeError("Drift "+path)
    print("DC026 verified",len(hashes),"records",flush=True)


def isolate():
    for path,digest in [(DLL,"087e6b9a3818"),(MAP,"62e48186a970"),(STREET,"a8e0753936c5")]:
        if not sha(BASE/path).startswith(digest):
            raise ValueError(path)
    if ROOT.resolve()!=ROOT or STAGE.exists() or REPORT.exists():
        raise FileExistsError("Fresh staging only")
    REPORT.mkdir(parents=True)
    records={}
    for folder in ("Config","Content","Source","Binaries","MuirPreview.uproject","Saved/MuirPassage-*","../Evidence"):
        items=BASE.glob(folder) if "*" in folder else [BASE/folder]
        for item in items:
            for path in ([item] if item.is_file() else sorted(item.rglob("*"))):
                if not path.is_file():
                    continue
                records[str(path)]=sha(path)
                if folder.startswith(("Saved","..")):
                    continue
                dst=STAGE/path.relative_to(BASE)
                dst.parent.mkdir(exist_ok=True,parents=True)
                with path.open("rb") as src,dst.open("xb") as out:
                    shutil.copyfileobj(src,out)
                records[str(dst)]=records[str(path)]
    with (REPORT/"Protected.json").open("x") as f:
        json.dump(records,f,indent=2)
    verify()


if __name__=="__main__":
    isolate()

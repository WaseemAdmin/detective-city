"""Private paths only. Desktop owns isolation and the protected-file list."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
ROOT=Path("C:/Hackathon/DC028")
STAGE=ROOT/"Stage"
SAVED=STAGE/"Saved"
REPORT=SAVED/"Evidence"
ART=SAVED/"Art"
BASE=ROOT.parent/"DC027/Stage"
PROJECT=STAGE/"MuirPreview.uproject"
DLL="Binaries/Win64/UnrealEditor-MuirPreview.dll"
LEVEL="/Game/BenchmarkSutherlandPassage"
MAP=STAGE/"Content/BenchmarkSutherlandPassage.umap"
DEST="/Game/BenchmarkArt"
LAMP=ROOT.parent/"DC025/Stage/Saved/DC025Scans/street_lamp_02"
CASK=ROOT/"Scout/wooden_barrels_01"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def write(path,data):
    with path.open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2,allow_nan=False)


def verify():
    hashes=json.loads((ROOT/"Protected.json").read_bytes())
    for item,digest in hashes.items():
        if sha(Path(item))!=digest:
            raise RuntimeError(item)
    print("DC028 protected",len(hashes),flush=True)


def check():
    for path,start in ((STAGE/DLL,"087e6b9a3818"),(STAGE/"Content/HighSutherlandPassage.umap","6d53e1fea2d7"),
                       (BASE/"Saved/Evidence/RainLater.png","25906249f668")):
        if not sha(path).startswith(start):
            raise ValueError(path)

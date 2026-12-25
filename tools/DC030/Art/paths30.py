"""Private staging contract for the DC030 character and studio."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
ROOT=Path("C:/Hackathon/DC030")
STAGE=ROOT/"Stage"
OUT=STAGE/"Saved/Art030"
BASE=ROOT.parent/"DC029/Stage"
PROTECTED=ROOT/"Protected.json"
NAMESPACE="/Game/DC030"
STUDIO=NAMESPACE+"/DanielNeutral"
TEMPLATE="/Game/DanielStudioFit"
FIT="/Game/DC023WearFit/BP_DanielFit"
BP=NAMESPACE+"/BP_Daniel030"
MAP="LightingFinalSutherlandPassage"
MAP_SHA="27388003ea4160e0cb4c406219b115b6364e790a3176c5d58353f9cc315bf59f"
DC023=ROOT.parent/"DC023"
HANDOFF=DC023/"Stage/Handoff"
POSE=DC023/"Stage/Views/CorrectionInput/idle.json"
GARMENT=DC023/"Wardrobe/Correction/DanielWardrobe.fbx"
DLL="Binaries/Win64/UnrealEditor-MuirPreview.dll"

def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()

def verify():
    hashes=json.loads(PROTECTED.read_bytes())
    if len(hashes)!=1335:
        raise ValueError(f"Unexpected protected inventory: {len(hashes)}")
    for path,sha in hashes.items():
        p=Path(path)
        staged=STAGE/p.relative_to(BASE)
        if digest(p)!=sha or digest(staged)!=sha:
            raise RuntimeError(f"Protected input changed: {p.name}")
    if digest(STAGE/"Content"/f"{MAP}.umap")!=MAP_SHA:
        raise ValueError("Unexpected playable world")
    print("DC030 protected baseline and Stage",len(hashes),flush=True)

def write(name,data):
    with (OUT/name).open("x",encoding="utf-8") as file:
        json.dump(data,file,indent=2,allow_nan=False)

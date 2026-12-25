"""Private DC031 actor audit and additive package guards."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path.insert(0,str(HERE.parent))
from isolate import ROOT,STAGE,BASE,RECORD,MAP_SHA,WORLD,digest

OUT=STAGE/"Saved/Art031"
SOURCE="/Game/"+WORLD
LIVING="/Game/LivingSutherlandPassage"
NAMESPACE="/Game/DC031"
AUDIO=NAMESPACE+"/Audio"
CART=NAMESPACE+"/Delivery"
SCOUT=TOOLS/"DC031/Scans/coverage.json"

def verify():
    hashes=json.loads(RECORD.read_bytes())
    base={Path(p):h for p,h in hashes.items()}
    files={p:h for p,h in base.items() if p.is_relative_to(BASE)}
    if len(files)!=1355:
        raise ValueError(f"Expected 1355 baseline entries, found {len(files)}")
    for p,h in base.items():
        if digest(p)!=h:
            raise RuntimeError(f"Changed protected source {p.name}")
    for p,h in files.items():
        staged=STAGE/p.relative_to(BASE)
        if digest(staged)!=h:
            raise RuntimeError(f"Changed Stage input {staged.name}")
    if digest(STAGE/"Content"/f"{WORLD}.umap")!=MAP_SHA:
        raise RuntimeError("Incorrect street base")
    print("DC031 preserved",len(files),flush=True)


def write(name,data):
    with (OUT/name).open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2,allow_nan=False)

"""Private stage paths and integrity checks for the workshop-only DC032 build."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
ROOT=Path("C:/Hackathon/DC032")
STAGE=ROOT/"Stage"
BASE=ROOT.parent/"DC031/Stage"
OUT=STAGE/"Saved/Art032"
GEOMETRY=OUT/"Geometry"
LIVING="/Game/LivingSutherlandPassage"
WORKSHOP="/Game/WorkshopSutherlandPassage"
NAMESPACE="/Game/DC032"
PIN="11bb77cefa956d392a82bbd25fc99d8af7d8b0f7bc4a69d7abc44df054139552"
DLL="cb552002d4c298d7baa7449b406da4f945bafa001c4e813f9623762f218af517"
TEMPLATE="9796a6b59d2d441a92fd10704a4d77870f9f5cdc0435804f30c44a1959db7d34"
SOURCE_MAP="Content/LivingSutherlandPassage.umap"
ROOM=ROOT.parent/"DC025/Fitted/JoinedRoom.glb"
ROOM_SHA="e8470e3024540a60389cf376e39d562d1a082388ccc94f34d819df0fc669a5bf"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def write(name,data):
    with (OUT/name).open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2,allow_nan=False)


def preserve():
    hashes=json.loads((BASE/"Saved/Art031/MaterialManifest.json").read_bytes())
    for name,value in hashes.items():
        p=Path(name)
        if p.is_relative_to(BASE/"Content") and digest(p)!=value:
            raise RuntimeError(f"DC031 material evidence changed {p}")
    for path,pin in ((SOURCE_MAP,PIN),("Binaries/Win64/UnrealEditor-MuirPreview.dll",DLL)):
        if any(digest(root/path)!=pin for root in (BASE,STAGE)):
            raise ValueError(f"{path} changed")
    result={}
    for path in ("Content","Source","Config","Binaries","MuirPreview.uproject","Saved/Motion/SolesB.json"):
        root=BASE/path
        files=[root] if root.is_file() else root.rglob("*")
        for p in files:
            if not p.is_file():
                continue
            dst=STAGE/p.relative_to(BASE)
            value=digest(p)
            if digest(dst)!=value:
                raise RuntimeError(f"DC032 baseline drift: {dst.name}")
            result[dst.as_posix()]=value
    print("DC032 inherited checks",len(result),flush=True)
    return result

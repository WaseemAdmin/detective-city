"""Private DC032 material correction boundaries."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from paths32 import ROOT, STAGE, OUT, WORKSHOP, digest, preserve

FINAL = "/Game/WorkshopFinishSutherlandPassage"
ASSETS = "/Game/DC032Finish"
V1 = STAGE / "Content/WorkshopSutherlandPassage.umap"
V2 = STAGE / "Content/WorkshopFinishSutherlandPassage.umap"
V1_SHA = "4a02fc1d2b2318b4e4ec36438eaa5af93ce8cbd4ee706c53cc498ff0a5fb45e7"
MANIFEST_SHA = "953c17a52b88132eb504539a804131d2914166481378efaef316ba3c786bcd8f"
EVIDENCE = STAGE / "Saved/Art032Finish"


def write(name, data):
    with (EVIDENCE / name).open("x", encoding="utf-8") as file:
        json.dump(data, file, indent=2, allow_nan=False)


def frozen():
    manifest = OUT / "Manifest.json"
    if digest(manifest) != MANIFEST_SHA or digest(V1) != V1_SHA:
        raise RuntimeError("The accepted v1 editor delivery changed")
    result = preserve()
    result.update(json.loads(manifest.read_bytes()))
    result[manifest.as_posix()] = MANIFEST_SHA
    route = STAGE / "Saved/MuirPassage-5F3883504A2EF784B683F7A37299714B"
    review = ROOT / "Review"
    native = [review / "WorkshopSutherlandPassage.log", *route.glob("*.png"), route / "route.csv"]
    for variant in ("A", "B"):
        native.extend(review / variant / n for n in ("Capture.log", "Cabinet.png", "Workbench.png"))
    result.update({p.as_posix(): digest(p) for p in native})
    if any(digest(Path(p)) != expected for p, expected in result.items()):
        raise RuntimeError("A protected file changed")
    return result

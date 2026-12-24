"""Audit one private run with the actual route checker. Only metadata leaves Stage."""
import json
from pathlib import Path
import subprocess
import sys
from isolate import ROOT, STAGE, REPORT, sha, verify

HERE=Path(__file__).resolve().parent


def check(folder,log):
    folder=folder.resolve()
    if folder.parent!=STAGE/"Saved" or not folder.name.startswith("MuirPassage-"):
        raise ValueError("Unexpected capture directory")
    info=json.loads((REPORT/"Map.json").read_bytes())
    for slot in ("Slot_Daniel_Coat","Slot_Daniel_Skin"):
        material=info["PassageStreet"]["slots"][slot]
        if material!="RemoveStandIn":
            raise ValueError("Unmasked "+slot)
        print(slot,material)
    data=log.read_text("utf-8",errors="replace")
    for key in ("DC025 test=PASS","D3D12 with Feature Level SM6 is supported and will be used",
                "DC025 map=SutherlandPassage",folder.name):
        if key not in data:
            raise RuntimeError(key)
    verify()
    subprocess.run([sys.executable,"-B",str(HERE.parent/"Movement/check_passage.py"),str(folder)],check=True)
    warm=REPORT/"WarmStreet.log"
    text=warm.read_text("utf-8",errors="replace")
    line,=[v for v in text.splitlines() if "DC025 output=" in v]
    warmed=Path(line.split("DC025 output=")[1].strip())
    if warmed==folder or list(warmed.glob("*.png"))!=[warmed/"Street.png"] or "shot=Street step=0" not in text:
        raise ValueError("Check isolated street exposure")
    files=[warm, warmed/"Street.png", REPORT/"Setup.log",
           STAGE/"Content/SutherlandPassage.umap", STAGE/"Binaries/Win64/UnrealEditor-MuirPreview.dll",
           STAGE/"MuirPreview.uproject", REPORT/"Originals.json", REPORT/"Map.json",log]
    for root in (HERE.parent,folder,STAGE/"Content/PassageAssets",ROOT/"Fitted"):
        files.extend(p for p in sorted(root.rglob("*")) if p.is_file() and p.suffix!=".pyc")
    entries={str(p):sha(p) for p in files}
    target=REPORT/(folder.name+".json")
    with target.open("x") as f:
        json.dump(entries,f,indent=2)
    print(len(entries),target,sha(target))


if __name__=="__main__":
    check(Path(sys.argv[1]),REPORT/sys.argv[2])

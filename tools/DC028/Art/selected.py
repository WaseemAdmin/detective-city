"""Serial offscreen tests of the selected level and the first-build preservation index."""
import json
from pathlib import Path
import sys
import run
import capture
from private28 import STAGE,REPORT,MAP,sha,write,verify,HERE

B="/Game/BenchmarkBSutherlandPassage"
DEST=STAGE/"Saved/EvidenceB"
WORLD=STAGE/"Content/BenchmarkBSutherlandPassage.umap"


def previous():
    files={MAP}
    for path in (REPORT,STAGE/"Content/BenchmarkArt",STAGE/"Content/DC028Road"):
        files.update(p for p in path.rglob("*") if p.is_file())
    return {p.as_posix():sha(p) for p in sorted(files)}


def main():
    run.MAP=WORLD
    run.LEVEL=B
    capture.REPORT=run.REPORT=DEST
    for step in sys.argv[1:]:
        if step=="Setup":
            assert not WORLD.exists() and sha(MAP).startswith("9a7dbfbcf132")
            DEST.mkdir()
            write(DEST/"First.json",previous())
            data=run.launch("Setup",["/Engine/Maps/Entry","-RenderOffscreen","-ExecutePythonScript="+str(HERE/"candidate.py")])
            if "DC028 saved "+B not in data:
                raise RuntimeError("Save failed")
        elif step=="Run":
            data=run.game("Run",["-MuirRunTest"])
            if "DC025 test=PASS" not in data:
                raise RuntimeError("Movement")
        else:
            capture.capture(step)
    verify()
    if previous()!=json.loads((DEST/"First.json").read_bytes()):
        raise RuntimeError("Check first build")


if __name__=="__main__":
    main()

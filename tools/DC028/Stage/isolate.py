"""Clone the verified DC027 project without live saves or shared writable files."""
import json
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "DC027/Art"))
from private27 import STAGE as BASE, DLL, MAP, REPORT, sha, write, verify as verify_prior

STAGE = BASE.parents[1] / "DC028/Stage"
RECORD = STAGE.parent / "Protected.json"


def baseline():
    verify_prior()
    for path, digest in json.loads((REPORT / "Manifest.json").read_bytes()).items():
        if sha(Path(path)) != digest:
            raise RuntimeError("DC027 manifest mismatch: " + path)


def verify():
    baseline()
    entries = json.loads(RECORD.read_bytes())
    changed = [p for p, h in entries.items() if not Path(p).is_file() or sha(Path(p)) != h]
    if changed:
        raise RuntimeError(changed)
    print("DC028 protected files", len(entries), flush=True)


def isolate():
    if STAGE.exists() or RECORD.exists() or STAGE.resolve() != STAGE:
        raise FileExistsError(STAGE)
    if not sha(MAP).startswith("6d53e1fea2d7") or not sha(BASE / DLL).startswith("087e6b9a3818"):
        raise RuntimeError("Unexpected baseline")
    baseline()
    STAGE.mkdir(parents=True)
    entries = {}
    for folder in ("Content", "Config", "Source", "Binaries", "MuirPreview.uproject"):
        item = BASE / folder
        for src in ([item] if item.is_file() else sorted(item.rglob("*"))):
            if not src.is_file():
                continue
            dst = STAGE / src.relative_to(BASE)
            dst.parent.mkdir(exist_ok=True, parents=True)
            with src.open("rb") as source, dst.open("xb") as target:
                shutil.copyfileobj(source, target)
            entries[src.as_posix()] = entries[dst.as_posix()] = sha(src)
    for src in (BASE / "Saved/Evidence").glob("*"):
        if src.is_file():
            entries[src.as_posix()] = sha(src)
    write(RECORD, entries)
    verify()


if __name__ == "__main__":
    verify() if sys.argv[1:] == ["verify"] else isolate()

"""Collect reviewed route frames and checksums for the advisor report."""
import hashlib
import re
import subprocess

from isolate import ROOT
from pair import OUTPUT, copy, publish

ROUTE_VIEWS = ("Entry", "Threshold", "Workshop", "Bench", "Watch", "Return",
               "Run_01", "Run_02", "Run_03", "Run_04")


def report(command, filename):
    results = subprocess.check_output(command)
    if not results.strip().startswith(b"{"):
        raise ValueError(filename)
    (OUTPUT / filename).write_bytes(results.replace(b"\r\n", b"\n"))


def collect():
    publish("A-Street", "B-Street", "Gameplay")
    publish("A-Dusk", "B-Dusk", "Dusk")
    publish("NeutralA", "NeutralB", "Neutral", excluded=("Rear.png",))
    for label in "AB":
        source = ROOT / "Review" / ("Route" + label)
        for name in ROUTE_VIEWS:
            copy(source / (name + ".png"), OUTPUT / "Traversal" / label / (name + ".png"))
    copy(ROOT/"Review/Recording/Gameplay.mp4", OUTPUT/"Gameplay.mp4")
    scripts = OUTPUT.parents[1] / "tools/DC030"
    import sys
    for mode in ("standing", "traversal"):
        report([sys.executable, "-B", str(scripts/"performance.py"), mode], mode + ".json")
    checker = scripts / "Motion/compare_motion.py"
    report([sys.executable, "-B", str(checker), *(str(ROOT/"Review"/("Route"+v)) for v in "AB")],
           "motion.json")
    paths = sorted(p for p in OUTPUT.rglob("*") if p.suffix in {".png", ".mp4", ".json"})
    items = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(OUTPUT).as_posix()}" for p in paths]
    (OUTPUT/"SHA256.txt").write_bytes(("\n".join(items)+"\n").encode())
    for link in re.findall(r"\]\(([^)]+)\)", (OUTPUT/"README.md").read_text(encoding="utf-8")):
        if not link.startswith("https://") and not (OUTPUT/link).exists():
            raise ValueError(f"Unresolved link {link}")
    print("Verified", len(paths), "artifacts")


if __name__ == "__main__":
    collect()

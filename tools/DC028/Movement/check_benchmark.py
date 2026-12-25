"""Offline DC028 candidate B regression. Use the EvidenceB SHA-256 from Art's handoff."""
import argparse
import csv
from hashlib import sha256
import json
from math import dist, isfinite
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(TOOLS/"DC025/Movement"), str(TOOLS/"DC027/Movement")]
import check_passage as passage
import check_run as sprint
from check_passage import digest, require
from check_route import check_trials


ROOT = Path("C:/Hackathon/DC028")
STAGE = ROOT/"Stage"
EVIDENCE = STAGE/"Saved/EvidenceB"
# The native test checks the SutherlandPassage suffix before its first capture.
WORLD = "/Game/BenchmarkBSutherlandPassage"
LEVEL = STAGE/"Content"/(Path(WORLD).name + ".umap")
DLL = STAGE/"Binaries/Win64/UnrealEditor-MuirPreview.dll"
PROTECTED = "6aa875de87e4a6b8a25f127026e4f54227ef9e42282b9c4c40677a812800b19f"
# Compact JSON of the sorted [name, centre XYZ, size XYZ] rows from the approved DC027 map.
SOLIDS = "d3163148dc740c6d50085884844b5f48a5b54adb0bf938796ff1ebfbf2a5cbb8"
SHOTS = {"Street": 0, "Entry": 5, "JambHigh": 9, "JambLow": 12, "Threshold": 15,
         "Workshop": 16, "Bench": 19, "Watch": 20, "Exit": 24, "Return": 25}


def bound_bytes(path, expected):
    require(path.resolve(strict=True) == path, f"Redirected input {path}")
    data = path.read_bytes()
    require(sha256(data).hexdigest() == expected, f"Unverified or changed input {path}")
    return data


def check_controls():
    protected = json.loads(bound_bytes(ROOT/"Protected.json", PROTECTED))
    sources = {p for p in (STAGE/"Source").rglob("*") if p.is_file()}
    expected = {Path(p) for p in protected if p.startswith((STAGE/"Source").as_posix() + "/")}
    require(sources == expected and len(sources) == 11, "Unexpected source tree")
    files = [*sources, DLL, STAGE/"MuirPreview.uproject", STAGE/"Config/DefaultInput.ini",
             STAGE/"Config/DefaultEngine.ini", STAGE/"Content/DC023WearFit/BP_DanielFit.uasset",
             STAGE/"Content/HighSutherlandPassage.umap"]
    for path in files:
        bound_bytes(path, protected.get(path.as_posix()))
    passage.STAGE = STAGE
    passage.staged()
    print("Protected DC028 inputs matched", len(files))


def frozen_run(pin):
    inventory = json.loads(bound_bytes(EVIDENCE/"Manifest.json", pin))

    def read(path):
        return bound_bytes(path, inventory.get(path.as_posix()))

    read(LEVEL)
    read(DLL)
    scene = json.loads(read(EVIDENCE/"Map.json"))
    require(scene["level"] == WORLD, "Wrong selected map")
    solids = sorted(scene["solids"])
    encoded = json.dumps(solids, separators=(",", ":")).encode()
    require(len(solids) == 31 and sha256(encoded).hexdigest() == SOLIDS, "Blocker drift")
    log = read(EVIDENCE/"Run.log").decode("utf-8-sig")
    outputs = re.findall(r"DC025 output=([^\r\n]+)", log)
    require(len(outputs) == 1, "Ambiguous output")
    folder = Path(outputs[0])
    require(folder.parent == STAGE/"Saved" and re.fullmatch(r"MuirPassage-[A-F0-9]{32}", folder.name)
            and outputs[0] == folder.as_posix(),
            "Unexpected route path")
    for name in ("route.csv", "run.csv"):
        entries = [p for p in inventory if p.startswith((STAGE/"Saved").as_posix() + "/MuirPassage-")
                   and p.endswith("/" + name)]
        require(entries == [(folder/name).as_posix()], f"Missing or ambiguous B run {name}")
        read(folder/name)
    names = [*SHOTS, *(f"Run_{i:02}" for i in range(1, 5))]
    for name in names:
        read(folder/(name + ".png"))
    print("Manifest", pin, "map", inventory[LEVEL.as_posix()], "31 solids", folder)
    return folder, log


def check_game(log):
    worlds = re.findall(r"Bringing World (\S+) up for play", log)
    require(worlds == [WORLD + "." + Path(WORLD).name], "Unexpected play world")
    actors = re.findall(r"DC025 map=(\S+) year=1890 tagged_solids=(\d+) adult_actor=(\S+)", log)
    require(len(actors) == 1 and actors[0][:2] == (Path(WORLD).name, "31")
            and actors[0][2].startswith("BP_DanielFit_C"), "Wrong runtime map, solids or Muir")
    lines = re.findall(r"LogInit: Command Line: ([^\r\n]+)", log)
    require(len(lines) == 1 and {WORLD, "-game", "-Muir1890", "-MuirRunTest"} <= set(lines[0].split()),
            "Expected native movement test")
    require("Loading RHI module D3D12RHI" in log and "Forced Feature Level in Editor: SM6" in log,
            "Missing D3D12 SM6 evidence")
    events = re.findall(r"DC025 F step=(\d+) range=([\d.]+) inspecting=(\d)", log)
    require([(s, state) for s, _, state in events] == [("1","0"), ("20","1"), ("21","0")],
            "Missing F rejection, open or close")
    far, opened, closed = [float(d) for _, d, _ in events]
    require(far > 185 >= opened == closed, "Inspection range")
    print("F ranges (cm)", far, opened, closed)


def check_walk(folder, log):
    groups = passage.route(folder/"route.csv")
    frames = sum(map(len, groups.values()))
    result = re.findall(r"DC025 test=([^\r\n]+)", log)
    require(len(result) == 1 and result[0].startswith(f"PASS step=26 frames={frames} ")
            and result[0].endswith("saved=1"), "Unmatched saved route")
    shots = re.findall(r"DC025 shot=(\w+) step=(\d+) frame=(\d+)", log)
    require(shots == [(name, str(s), str(int(groups[s][-1]["frame"]))) for name, s in SHOTS.items()],
            "Screenshot requests do not match the recorded walk")
    passage.verify_stops(groups)
    passage.check_boom(groups, EVIDENCE/"Map.json")
    passage.images(folder)
    for step in (9, 12):
        hit, stop = groups[step][-1], groups[step+1][0]
        require(stop["speed"] == 0 and dist(xy(stop), xy(hit)) < .025, "Jamb stop")
    bench = groups[19][-1]
    require(all(xy(r) == xy(bench) and r["z"] == 2 for s in (20, 21) for r in groups[s]),
            "Inspection changed feet position")
    require(not groups[26][-1]["inspect"] and not groups[26][-1]["hidden"], "Hidden on return")
    sprint.compare(folder/"route.csv", True)
    print("Actor", bench["actor"], "bench", xy(bench), "street return", xy(groups[26][-1]))
    return groups[26][-1]


def xy(row):
    return float(row["x"]), float(row["y"])


def check_run(folder, log, previous):
    check_trials(folder, log)
    require(re.findall(r"DC025 shot=(Run_\d+\.png)", log) == [f"Run_{i:02}.png" for i in range(1, 5)],
            "Run capture sequence")
    with (folder/"run.csv").open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 1):
            require(all(isfinite(float(v)) for k, v in row.items() if k not in ("trial", "clip")),
                    f"Nonfinite run sample {i}")
            dt = float(row["dt"])
            delta = dist(xy(row), xy(previous))
            require(0 < dt <= .100001 and abs(delta - float(row["speed"])*dt) < .003,
                    f"Run displacement {i}")
            require(abs(float(row["z"]) - passage.floor(*xy(row))) < .003, f"Run height {i}")
            previous = row
    print(i, "continuous run samples")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--controls-only", action="store_true")
    mode.add_argument("--manifest-sha256", help="Trusted DC028 EvidenceB digest supplied separately by Art")
    args = parser.parse_args()
    check_controls()
    if not args.controls_only:
        folder, log = frozen_run(args.manifest_sha256)
        check_game(log)
        last = check_walk(folder, log)
        check_run(folder, log, last)
        print("Route", digest(folder/"route.csv"), "run", digest(folder/"run.csv"))
        print("Review wood, boot framing and watch lettering directly in the captures.")

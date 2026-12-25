"""Reopen the original or selected playable character and retain route evidence."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from capture import UE, calibration
from isolate import BASELINE_HASH, ROOT, STAGE, WORLD, digest


def route(variant):
    project = STAGE
    expected_actor = "BP_DanielFit" if variant == "A" else "BP_Daniel030"
    assets = {"A": "DC023WearFit", "B": "DC030/Wardrobe"}
    expected_asset = f"/Game/{assets[variant]}/DanielWardrobe.DanielWardrobe"
    expected_path = project / "Content" / assets[variant] / "DanielWardrobe.uasset"
    if variant == "A":
        from isolate import BASE, RECORD
        hashes = json.loads(RECORD.read_bytes())
        if digest(expected_path) != hashes[(BASE/expected_path.relative_to(STAGE)).as_posix()]:
            raise RuntimeError("The original wardrobe package changed")
    profile_flag = calibration(variant)
    profile_data = json.loads(Path(profile_flag.split("=", 1)[1]).read_bytes())
    if profile_data["asset"] != expected_asset:
        raise RuntimeError("The calibration belongs to a different wardrobe")
    flag = [] if variant == "A" else ["-Muir030"]
    before = digest(project / f"Content/{WORLD}.umap")
    if before != BASELINE_HASH:
        raise RuntimeError("The DC029 environment package must match the benchmark")
    folder = ROOT / "Review" / ("Route" + variant)
    folder.mkdir()
    log = folder / "Route.log"
    profiler = project / "Saved/Profiling/CSV"
    known = set(profiler.glob("*.csv"))
    args = [str(UE), str(project / "MuirPreview.uproject"), "/Game/" + WORLD,
            "-game", "-RenderOffscreen", "-windowed", "-ResX=1920", "-ResY=1080",
            "-ForceRes", "-Muir1890", "-MuirRunTest", "-dx12", "-sm6", "-NoLiveCoding",
            "-unattended", "-nop4", "-nosplash", "-NoAnalytics", "-NoSound",
            "-abslog=" + str(log), "-MuirMotionReport", profile_flag, *flag]
    commands = "r.ScreenPercentage,r.RayTracing," + "DEFER " * 160 + "CsvProfile Frames=900"
    line = subprocess.list2cmdline(args) + ' -ExecCmds="' + commands + '"'
    subprocess.run(line, timeout=600, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    data = log.read_text(encoding="utf-8", errors="replace")
    if f"DC025 map={WORLD} year=1890 tagged_solids=31 adult_actor={expected_actor}" not in data:
        raise ValueError(f"Incorrect actor or scene for {variant}")
    if 'Ray tracing is disabled.' not in data or digest(project / f"Content/{WORLD}.umap") != before:
        raise ValueError("Renderer or map mismatch")
    run_dirs = re.findall(r"DC025 output=(.+)", data)
    (run_directory,) = run_dirs
    source = Path(run_directory).resolve(strict=True)
    if source.parent != (project / "Saved").resolve() or not source.name.startswith("MuirPassage-"):
        raise ValueError("Unexpected native test output")
    for file in source.iterdir():
        if file.is_file() and file.suffix in {".png", ".csv"}:
            shutil.copyfile(file, folder / file.name)
    profile, = set(profiler.glob("*.csv")) - known
    shutil.copyfile(profile, folder / "Profile.csv")
    if not (folder / "motion.csv").is_file() or "calibrated=1 saved=1" not in data:
        raise RuntimeError("Calibrated motion telemetry is missing")
    passed = "DC025 test=PASS" in data
    (folder / "Result.json").write_text(json.dumps({"passed": passed, "map_sha256": before}, indent=2))
    print(variant, "PASS" if passed else "FAIL", flush=True)
    if not passed:
        raise RuntimeError("The native route or movement test failed")


if __name__ == "__main__":
    for item in sys.argv[1:]:
        if item not in ("A", "B"):
            raise ValueError(item)
        route(item)

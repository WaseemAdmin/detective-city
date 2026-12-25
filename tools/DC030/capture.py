"""Capture fixed character camera views from the actual Unreal game."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

from isolate import BASE, BASELINE_HASH, ROOT, STAGE, WORLD, digest

UE = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
SETTINGS = {
    "r.RayTracing": "0", "r.ScreenPercentage": "0", "r.Shadow.Virtual.Enable": "1",
    "r.DynamicGlobalIlluminationMethod": "1", "r.ReflectionMethod": "1", "r.AntiAliasingMethod": "4",
}
MOTION_DATA = STAGE / "Saved/Motion"


def calibration(variant):
    path = MOTION_DATA / f"Soles{variant}.json"
    if not path.is_file():
        raise FileNotFoundError(path)
    return "-MuirSoles=" + str(path)

VIEWS = {
    "Street": None,
    "Front": (5, -47, 105, -7, 180),
    "Rear": (-335, -47, 105, -7, 0),
    "Side": (-165, 121, 105, -7, -90),
    "Face": (-108, -28, 173, -2, -162),
    "Collar": (-98, -19, 151, -4, -157),
    "Coat": (-257, 12, 118, -14, -33),
    "Boots": (-259, 8, 24, -12, -30),
    "Bag": (-243, -105, 106, -11, 37),
}


def commands(folder, group):
    results = list(SETTINGS)
    if group == ["Street"]:
        results.append("DEFER " * 480 + "CsvProfile Frames=180")
    for index, name in enumerate(group):
        pose = VIEWS[name]
        frame = 440 + 175 * index
        if pose is not None:
            x, y, z, pitch, yaw = pose
            results.append("DEFER " * frame +
                           f"KE CameraActor K2_TeleportTo '(X={x},Y={y},Z={z})' '(Pitch={pitch},Yaw={yaw},Roll=0)'")
        filename = (folder / f"{name}.png").as_posix()
        shot_frame = 670 if name == "Street" else frame + 40
        results.append("DEFER " * shot_frame + f"Shot filename={filename} -nosuffix")
    return results


def capture(project, level, label, expected, names, flags=()):
    world = project / f"Content/{level}.umap"
    if digest(world) != expected:
        raise ValueError(f"Unexpected map {world}")
    folder = ROOT / "Review" / label
    folder.mkdir(parents=True)
    args = [str(UE), str(project / "MuirPreview.uproject"), "/Game/" + level, "-game",
            "-RenderOffscreen", "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes",
            "-Muir1890", "-dx12", "-sm6", "-NoLiveCoding", "-unattended", "-nop4",
            "-nosplash", "-NoAnalytics", "-NoSound", "-UseFixedTimeStep", "-FPS=240",
            "-Seconds=2.9", *flags]
    for index in range(0, len(names), 2):
        group = names[index:index+2]
        profile_folder = project / "Saved/Profiling/CSV"
        previous = set(profile_folder.glob("*.csv"))
        log = folder / f"{group[0]}.log"
        line = subprocess.list2cmdline([*args, "-abslog=" + str(log)])
        line += ' -ExecCmds="' + ",".join(commands(folder, group)) + '"'
        if len(line) > 16000:
            raise ValueError("Capture command exceeds Windows limit")
        subprocess.run(line, timeout=600, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
        data = log.read_text(encoding="utf-8", errors="replace")
        if f"DC025 map={level} year=1890 tagged_solids=31" not in data:
            raise RuntimeError("Unexpected game world")
        if "Ray tracing is disabled." not in data or digest(world) != expected:
            raise RuntimeError("Renderer or map mismatch")
        for key, value in SETTINGS.items():
            if not re.search(r'\]' + re.escape(key) + f' = "{value}"', data):
                raise RuntimeError(f"Unmatched renderer value for {key}")
        if label.startswith("B") and "BP_Daniel030" not in data:
            raise RuntimeError("Selected Daniel blueprint was not logged")
        for name in group:
            pose = VIEWS[name]
            if pose is not None:
                x, y, z, pitch, yaw = pose
                signature = f'K2_TeleportTo "(X={x},Y={y},Z={z})" "(Pitch={pitch},Yaw={yaw},Roll=0)"'
                if not any(signature in line and "succeeded)" in line for line in data.splitlines()):
                    raise RuntimeError(f"Missing camera command for {name}")
            if f'Tracing Screenshot "{name}" taken with size: 1920 x 1080' not in data:
                raise RuntimeError(f"Missing screenshot event for {name}")
        if group == ["Street"]:
            profile, = set(profile_folder.glob("*.csv")) - previous
            shutil.copyfile(profile, folder / "Profile.csv")
        print(label, ", ".join(group), flush=True)
    for name in names:
        if (folder / f"{name}.png").read_bytes()[:24] != bytes.fromhex(
                "89504e470d0a1a0a0000000d494844520000078000000438"):
            raise ValueError(name)


if __name__ == "__main__":
    if sys.argv[1:2] == ["A"]:
        names = sys.argv[2:] or list(VIEWS)[1:]
        if names == ["Street"]:
            capture(BASE, WORLD, "A-Street", BASELINE_HASH, names)
        else:
            capture(BASE, WORLD, "A-Dusk", BASELINE_HASH, names, ["-MuirPassageTest"])
    else:
        level, expected, *names = sys.argv[1:]
        flags = ["-Muir030",calibration("B")]
        if names == ["Street"]:
            capture(STAGE, level, "B-Street", expected, names, flags)
        else:
            capture(STAGE, level, "B-Dusk", expected, names or list(VIEWS)[1:],
                    [*flags, "-MuirPassageTest"])

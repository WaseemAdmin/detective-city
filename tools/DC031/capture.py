"""Reopen the original and revised streets with three matched Unreal cameras."""
import re
import subprocess
import sys

from isolate import BASE, STAGE, EVIDENCE, SHOES, WORLD, FINAL, MAP_SHA, digest

UE = "C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe"
CAMERAS = {
    "Street": (300, None),
    "Horse": (390, (54, -13, 135, -3, 35)),
    "Residents": (480, (127, 3, 152, -2, -15)),
}
CVARS = {
    "r.RayTracing": 0, "r.ScreenPercentage": 0, "r.AntiAliasingMethod": 4,
    "r.ReflectionMethod": 1, "r.DynamicGlobalIlluminationMethod": 1, "r.Shadow.Virtual.Enable": 1,
}


def gameplay_args(project, level, log):
    return [UE, str(project/"MuirPreview.uproject"), "/Game/"+level, "-game",
            "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes", "-dx12", "-sm6",
            "-NoLiveCoding", "-nop4", "-Muir1890", "-Muir030", "-MuirSoles="+str(project/SHOES),
            "-nosplash", "-abslog="+str(log)]


def verify_run(log, level):
    data = log.read_text(encoding="utf-8", errors="replace")
    if f"DC025 map={level} year=1890 tagged_solids=31 adult_actor=BP_Daniel030" not in data:
        raise RuntimeError("Unexpected map, blockers or Daniel")
    if "Ray tracing is disabled." not in data or "DC030 motion=1 wardrobe=1 calibrated=1" not in data:
        raise RuntimeError("Unexpected renderer or character calibration")
    if any(error in data for error in ("Failed to compile Material", "Fatal error:")):
        raise RuntimeError("Invalid render")
    if level == FINAL and "Default Material will be used in game" in data:
        raise RuntimeError("An active material fell back to the engine default")
    return data


def capture(which, expected):
    project, level = (BASE, WORLD) if which == "A" else (STAGE, FINAL)
    map_path = project/"Content"/(level+".umap")
    before = digest(map_path)
    if before != expected:
        raise ValueError("Unexpected saved map")
    folder = EVIDENCE/which
    folder.mkdir(parents=True)
    log = folder/"Capture.log"
    commands = list(CVARS)
    poses = []
    for name,(frame,pose) in CAMERAS.items():
        if pose is not None:
            x,y,z,p,yaw = pose
            coords = f"(X={x},Y={y},Z={z})"
            rotation = f"(Pitch={p},Yaw={yaw},Roll=0)"
            commands.append("DEFER " * frame + f"KE CameraActor K2_TeleportTo '{coords}' '{rotation}'")
            poses.append(f'K2_TeleportTo "{coords}" "{rotation}"')
        output = folder/(name+".png")
        commands.append("DEFER " * (frame+34) + f"Shot filename={output.as_posix()} -nosuffix")
    # The test holds the opening camera for three seconds. This run ends
    # during that hold. The representative recording completes the route.
    args = gameplay_args(project, level, log) + [
        "-RenderOffscreen", "-unattended", "-NoSound", "-NoAnalytics", "-MuirPassageTest",
        "-UseFixedTimeStep", "-FPS=240", "-Seconds=2.7"]
    call = subprocess.list2cmdline(args) + ' -ExecCmds="' + ",".join(commands) + '"'
    if len(call) >= 16000:
        raise ValueError("Capture command length")
    subprocess.run(call, check=True, timeout=600, creationflags=subprocess.CREATE_NO_WINDOW)
    data = verify_run(log, level)
    for var, value in CVARS.items():
        if re.search(r'\]' + re.escape(var) + f' = "{value}"', data) is None:
            raise RuntimeError(f"Unexpected {var}")
    for pose in poses:
        if not any(pose in line and "succeeded)" in line for line in data.splitlines()):
            raise RuntimeError(f"Camera command did not run: {pose}")
    for name in CAMERAS:
        if f'Tracing Screenshot "{name}" taken with size: 1920 x 1080' not in data:
            raise RuntimeError(f"Screenshot did not run: {name}")
    if digest(map_path) != before:
        raise RuntimeError("Map was modified during play")
    print(which, before, flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["A"]:
        capture("A", MAP_SHA)
    elif len(sys.argv) == 3 and sys.argv[1] == "B" and re.fullmatch(r"[a-f0-9]{64}", sys.argv[2]):
        capture("B", sys.argv[2])
    else:
        raise ValueError("Use A or B with the reviewed B map SHA-256")

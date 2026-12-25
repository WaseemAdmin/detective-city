"""Reopen the original and revised neutral studios with the same cameras."""
import re
import subprocess
import sys

from capture import UE
from isolate import BASE, ROOT, STAGE, digest

VIEWS = {
    "FullBody": None,
    "Portrait": (175, 0, 174, -2, 180),
    "Front": (480, 0, 100, 0, 180),
    "Side": (0, 480, 100, 0, -90),
    "Collar": (206, 0, 150, -5, 180),
    "Boots": (167, -15, 30, -5, 175),
}


def studio(label, level):
    project = BASE if label == "A" else STAGE
    world = project / "Content" / (level + ".umap")
    before = digest(world)
    output = ROOT / "Review" / ("Neutral" + label)
    output.mkdir(exist_ok=True, parents=True)
    if any(output.iterdir()):
        raise FileExistsError(output)
    views = list(VIEWS.items())
    for batch in (views[:3], views[3:]):
        log = output / f"{batch[0][0]}.log"
        args = [str(UE), str(project/"MuirPreview.uproject"), "/Game/" + level, "-game",
                "-RenderOffscreen", "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes",
                "-dx12", "-sm6", "-NoLiveCoding", "-unattended", "-nop4", "-nosplash",
                "-NoAnalytics", "-NoSound", "-abslog=" + str(log)]
        commands = []
        for index, (name, view) in enumerate(batch):
            frame = 190 + 55 * index
            if view:
                x, y, z, p, yaw = view
                commands.append("DEFER " * frame +
                    f"KE CameraActor K2_TeleportTo '(X={x},Y={y},Z={z})' '(Pitch={p},Yaw={yaw},Roll=0)'")
            commands.append("DEFER " * (frame + 40) +
                            f"Shot filename={(output/(name+'.png')).as_posix()} -nosuffix")
        commands.append("DEFER " * (frame + 55) + "Quit")
        cmd = subprocess.list2cmdline(args) + ' -ExecCmds="' + ",".join(commands) + '"'
        if len(cmd) >= 16000:
            raise ValueError("Unreal command length")
        subprocess.run(cmd, check=True, timeout=600, creationflags=subprocess.CREATE_NO_WINDOW)
        data = log.read_text(encoding="utf-8", errors="replace")
        if "LoadMap: /Game/" + level not in data or "Ray tracing is disabled." not in data:
            raise RuntimeError("Incorrect studio or renderer")
        if re.search(r"DC025 map=", data):
            raise RuntimeError("The controller unexpectedly replaced the studio camera")
        for name, _ in batch:
            if f'Tracing Screenshot "{name}" taken with size: 1920 x 1080' not in data:
                raise ValueError(name)
            sample = subprocess.check_output(["ffmpeg","-v","error","-i",str(output/(name+".png")),
                                              "-vf","scale=64:36,format=gray","-f","rawvideo","-"])
            if not sample or max(sample) - min(sample) < 20:
                raise ValueError(f"{name} has no discernible studio content")
    if digest(world) != before:
        raise RuntimeError("Studio package changed")


if __name__ == "__main__":
    for variant in sys.argv[1:]:
        level = {"A": "DanielStudioFit", "B": "DC030/DanielNeutral"}[variant]
        studio(variant, level)

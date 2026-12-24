"""One guarded PlayerStart correction and two native viewport shots in the reopened game."""
from pathlib import Path
import shutil
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_watch as first

FINAL = first.FRAMES/"Final"
BACKUP = first.FRAMES/"First/WatchClose.umap"
SHOTS = (FINAL/"Preview.png", FINAL/"Hero.png")
SHA = FINAL/"SHA256.txt"
MAP_HASH = "d4b17e7c89878e91f21c819104ba74859b167888571e34bdedd3a9f4680419f6"


def retained():
    first.check_originals()
    files = []
    for line in first.MANIFEST.read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        path = BACKUP if Path(name) == first.MAP else Path(name)
        if first.digest(path) != expected:
            raise RuntimeError(f"Changed original evidence or dependency {path}")
        files.append(path)
    return files


def preview():
    # Normal game viewport at two distinct ticks, no high-resolution or editor path.
    commands = ["r.AntiAliasingMethod", "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod"]
    for frame, path in zip((90, 120), SHOTS):
        commands.append("DEFER "*frame + f"Shot filename={path.as_posix()} -nosuffix")
    commands.append("DEFER "*132 + "Quit")
    args = [str(first.EDITOR), str(first.PROJECT), "/Game/WatchClose", "-game", "-dx12", "-sm6",
            "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes", "-NoLiveCoding",
            "-unattended", "-nosplash", "-nop4", "-NoSound", f"-abslog={FINAL/'Capture.log'}"]
    command = subprocess.list2cmdline(args) + ' -ExecCmds="' + ",".join(commands) + '"'
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    print(subprocess.list2cmdline(args), flush=True)
    subprocess.run(command, startupinfo=info, check=True, timeout=240)


def verify():
    retained()
    log = (FINAL/"Capture.log").read_text(encoding="utf-8", errors="replace")
    if "FindPlayerStart:" in log or first.digest(first.MAP) == MAP_HASH:
        raise RuntimeError("Start correction failed")
    for marker in ("LoadMap: /Game/WatchClose", "D3D12 with Feature Level SM6 is supported and will be used",
                   "Game class is 'GameModeBase'", 'Tracing Screenshot "Hero"', 'Tracing Screenshot "Preview"'):
        if marker not in log:
            raise RuntimeError(f"Missing evidence {marker}")
    for path in SHOTS:
        header = path.read_bytes()[:24]
        if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack_from(">II", header, 16) != (1920, 1080):
            raise ValueError(f"Bad capture {path}")
    for line in SHA.read_text(encoding="utf-8").splitlines():
        expected, path = line.split("  ", 1)
        if first.digest(Path(path)) != expected:
            raise RuntimeError(f"Changed {path}")
    for path in (first.MAP, *SHOTS):
        print(first.digest(path), path.name)


def correct():
    if first.digest(first.MAP) != MAP_HASH or FINAL.exists() or BACKUP.parent.exists():
        raise FileExistsError("Requires the untouched first build and fresh outputs")
    first.verify()
    entry = HERE/"clear_start.py"
    compile(entry.read_bytes(), str(entry), "exec")
    BACKUP.parent.mkdir()
    shutil.copyfile(first.MAP, BACKUP)
    retained()
    FINAL.mkdir()
    log = first.launch(FINAL, "Stage", f"-ExecutePythonScript={entry}")
    if "DC020 saved isolated start" not in log:
        raise RuntimeError("\n".join(line for line in log.splitlines() if "LogPython:" in line)[-1600:])
    preview()
    files = [first.MAP, *SHOTS, FINAL/"Stage.log", FINAL/"Capture.log", first.MANIFEST,
             entry, Path(__file__).resolve(), *retained()]
    with SHA.open("x", encoding="utf-8") as record:
        for path in files:
            record.write(f"{first.digest(path)}  {path}\n")
    verify()


if __name__ == "__main__":
    {"correct": correct, "verify": verify}[sys.argv[1]]()

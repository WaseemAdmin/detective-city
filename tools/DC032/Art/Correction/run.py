"""Run one guarded editor correction and verify both private evidence sets."""
from pathlib import Path
import subprocess
from common import EVIDENCE, HERE, STAGE, V2, digest, frozen, write

UE = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
PACKAGES = STAGE / "Content/DC032Finish"


def files(root):
    return {p for p in root.rglob("*") if p.is_file()}


def main():
    if V2.exists() or PACKAGES.exists() or EVIDENCE.exists():
        raise FileExistsError("Need a fresh DC032 correction and log")
    previous = frozen()
    before = files(STAGE / "Content")
    EVIDENCE.mkdir()
    log = EVIDENCE / "build.log"
    hide = subprocess.STARTUPINFO()
    hide.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    hide.wShowWindow = subprocess.SW_HIDE
    args = [str(UE), str(STAGE / "MuirPreview.uproject"), "/Engine/Maps/Entry", "-RenderOffscreen",
            "-dx12", "-sm6", "-NoLiveCoding", "-unattended", "-nop4", "-nosplash", "-NoAnalytics",
            "-NoSound", "-corelimit=5", "-abslog=" + str(log), "-ExecutePythonScript=" + str(HERE / "stage.py")]
    proc = subprocess.run(args, startupinfo=hide, timeout=900, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    output = log.read_text(encoding="utf-8", errors="replace")
    for line in output.splitlines():
        if "LogPython: DC032" in line or "LogPython: Error:" in line:
            print(line[:420])
    proc.check_returncode()
    if "DC032 finish reopened " not in output or "LogPython: Error:" in output:
        raise RuntimeError(f"Editor verification incomplete. See {log}")
    if any("Failed to compile Material" in row and "/Game/DC032Finish" in row for row in output.splitlines()):
        raise RuntimeError("A corrected material failed shader compilation")
    if frozen() != previous:
        raise RuntimeError("A preserved hash changed")
    after = files(STAGE / "Content")
    new = after - before
    if before - after or V2 not in new or any(p != V2 and not p.is_relative_to(PACKAGES) for p in new):
        raise RuntimeError("Unapproved package changes")
    result = {p.as_posix():digest(p) for p in sorted(new | files(EVIDENCE) | set(HERE.glob("*.py")))}
    write("Manifest.json", result)
    print("DC032 protected", len(previous), "new manifest entries", len(result))
    print("DC032 map", digest(V2))
    print("DC032 manifest", digest(EVIDENCE / "Manifest.json"))


if __name__ == "__main__":
    main()

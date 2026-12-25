"""Install reviewed motion code in Stage and build the existing Unreal target."""
from pathlib import Path
import json
import subprocess

from isolate import BASE, RECORD, STAGE, digest, verify

BUILD = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Build/BatchFiles/Build.bat")
HERE = Path(__file__).resolve().parent
ALLOWED = {".cpp", ".h", ".cs"}


def build():
    if not (STAGE / "Content/DC030/BP_Daniel030.uasset").is_file():
        raise FileNotFoundError("The reviewed character blueprint is required")
    protected = json.loads(RECORD.read_bytes())
    verify(protected)
    work = HERE / "Motion/Source"
    sources = sorted(path for path in work.rglob("*") if path.suffix in ALLOWED)
    if not sources:
        raise RuntimeError("Missing motion code")
    changes = []
    for source in sources:
        rel = Path("Source") / source.relative_to(work)
        target = STAGE / rel
        if not target.resolve().is_relative_to((STAGE / "Source").resolve()):
            raise ValueError(f"Redirected source path {target}")
        old = protected.get((BASE / rel).as_posix())
        data = source.read_bytes()
        if target.is_file() and target.read_bytes() == data:
            continue
        if (target.exists() and (old is None or digest(target) != old)) or (old and not target.exists()):
            raise RuntimeError(f"Unexpected staged version for {rel}")
        changes.append((target, data))
    for target, data in changes:
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(target.suffix + ".dc030.tmp")
        with temporary.open("xb") as file:
            file.write(data)
        temporary.replace(target)
    args = [str(BUILD), "MuirPreviewEditor", "Win64", "Development",
            f"-Project={STAGE / 'MuirPreview.uproject'}", "-NoHotReloadFromIDE",
            "-MaxParallelActions=4", "-NoUBA"]
    subprocess.run(args, check=True, timeout=900)
    verify(protected)


if __name__ == "__main__":
    build()

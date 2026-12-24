"""Stage only the DC025 game module and build its isolated editor target."""
from pathlib import Path
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
STAGE = Path("C:/Hackathon/DC025/Stage")
BUILD = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Build/BatchFiles/Build.bat")


def build():
    if STAGE.resolve() != STAGE or (STAGE/"Source").resolve() != STAGE/"Source":
        raise ValueError("Unexpected Stage redirection")
    if not (STAGE/"Content/DC023WearFit/BP_DanielFit.uasset").is_file():
        raise FileNotFoundError("Missing isolated DC023 Fit copy")
    project = HERE/"MuirPreview.uproject"
    for source in [project, *(HERE/"Source").rglob("*")]:
        if source.is_file() and source.suffix in {".cs", ".h", ".cpp", ".uproject"}:
            target = STAGE/source.relative_to(HERE)
            if not target.resolve().is_relative_to(STAGE.resolve()):
                raise ValueError(f"Outside the private staging area {target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists() or source.read_bytes() != target.read_bytes():
                shutil.copyfile(source, target)
    subprocess.run([BUILD, "MuirPreviewEditor", "Win64", "Development",
                    f"-Project={STAGE/project.name}", "-NoHotReloadFromIDE",
                    "-MaxParallelActions=2", "-NoUBA"], check=True)


if __name__ == "__main__":
    build()

"""Build the approved DC032 map in a fresh private Win64 Development clone."""

import hashlib
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("C:/Hackathon/DC032Standalone")
SOURCE = ROOT.parent / "DC032/Stage"
PROJECT = ROOT / "Project"
UE = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine")
MAP = "WorkshopFinishSutherlandPassage"
MAP_PATH = Path("Content") / (MAP + ".umap")
MAP_SHA = "dcf4df9b758bb9f855915ad15e02fb5d86f1b20e72d1983a6a19ff038b84a957"
SOLES = Path("Saved/Motion/SolesB.json")
PACKED_SOLES = Path("Content/RuntimeData/SolesB.json")
CONTROLLER = Path("Source/MuirPreview")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Unexpected source around {old.splitlines()[0]}")
    return source.replace(old, new, 1)


def configure_startup():
    motion = PROJECT / CONTROLLER / "MuirMotion.cpp"
    data = motion.read_text(encoding="utf-8")
    data = replace_once(data, '#include "Misc/FileHelper.h"',
                        '#include "Misc/ConfigCacheIni.h"\n#include "Misc/FileHelper.h"')
    data = replace_once(
        data,
        '    bWardrobe = FParse::Param(Args, TEXT("Muir030"));',
        '''    bool bPackagedWardrobe = false;
    GConfig->GetBool(TEXT("DetectiveCity.Standalone"), TEXT("UseCalibratedDaniel"),
        bPackagedWardrobe, GEngineIni);
    bWardrobe = bPackagedWardrobe || FParse::Param(Args, TEXT("Muir030"));''',
    )
    motion.write_text(data, encoding="utf-8")

    pose = PROJECT / CONTROLLER / "MuirPose.cpp"
    data = pose.read_text(encoding="utf-8")
    data = replace_once(data, '#include "Misc/CommandLine.h"',
                        '#include "Misc/CommandLine.h"\n#include "Misc/ConfigCacheIni.h"\n#include "Misc/Paths.h"')
    data = replace_once(
        data,
        '''    if (FParse::Value(FCommandLine::Get(), TEXT("MuirSoles="), Calibration) &&
        (!Wardrobe || !Soles.Load(Calibration, *Body, Wardrobe->GetPathName())))''',
        '''    bool bLoadCalibration = FParse::Value(FCommandLine::Get(), TEXT("MuirSoles="), Calibration);
    if (!bLoadCalibration && GConfig->GetBool(TEXT("DetectiveCity.Standalone"),
        TEXT("UseCalibratedDaniel"), bLoadCalibration, GEngineIni) && bLoadCalibration)
    {
        Calibration = FPaths::ProjectContentDir() / TEXT("RuntimeData/SolesB.json");
    }
    if (bLoadCalibration && (!Wardrobe || !Soles.Load(Calibration, *Body, Wardrobe->GetPathName())))''',
    )
    pose.write_text(data, encoding="utf-8")


def prepare():
    if digest(SOURCE / MAP_PATH) != MAP_SHA:
        raise ValueError("Selected DC032 map does not match the reviewed revision")
    ROOT.mkdir()
    PROJECT.mkdir()
    for folder in ("Config", "Source", "Content"):
        shutil.copytree(SOURCE / folder, PROJECT / folder)
    shutil.copy2(SOURCE / "MuirPreview.uproject", PROJECT)
    (PROJECT / PACKED_SOLES).parent.mkdir()
    shutil.copy2(SOURCE / SOLES, PROJECT / PACKED_SOLES)
    if digest(PROJECT / MAP_PATH) != MAP_SHA or digest(PROJECT / PACKED_SOLES) != digest(SOURCE / SOLES):
        raise ValueError("Map or calibration changed in the copy")
    for name in ("Engine", "Game"):
        platform_config = PROJECT / "Config/Windows" / ("Windows" + name + ".ini")
        platform_config.parent.mkdir(exist_ok=True)
        shutil.copyfile(HERE / platform_config.name, platform_config)
    configure_startup()


def main():
    prepare()
    run_uat = UE / "Build/BatchFiles/RunUAT.bat"
    args = [str(run_uat), "BuildCookRun", f"-project={PROJECT / 'MuirPreview.uproject'}",
            "-platform=Win64", "-clientconfig=Development", "-build", "-cook", f"-map=/Game/{MAP}",
            "-stage", "-pak", "-iostore", "-package", "-archive", f"-archivedirectory={ROOT / 'Archive'}",
            "-nodebuginfo", "-ubtargs=-MaxParallelActions=3",
            "-AdditionalCookerOptions=-CookProcessCount=1", "-unattended", "-nop4", "-nocompileuat",
            "-utf8output"]
    with (ROOT / "Package.log").open("xb", buffering=0) as log:
        subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, check=True)
    if digest(SOURCE / MAP_PATH) != MAP_SHA or digest(PROJECT / MAP_PATH) != MAP_SHA:
        raise ValueError("The reviewed map changed during packaging")


if __name__ == "__main__":
    main()

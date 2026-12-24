"""Create a separate content-only UE 5.9 project and run the Creator pass once."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess

STAGE = Path("C:/Hackathon/DC023/Stage")
PROJECT = STAGE / "DanielStage.uproject"
EDITOR = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe")
SCRIPT = Path(__file__).with_name("daniel.py").resolve()
BASE = Path("C:/Hackathon/DC015/Unreal/Content/RainCourt.umap")
RAIN = "4aabc525cb8230c4413460fb78c56c0c58a53469d537e7696a52ec0ef52ee2c2"
SETTINGS = """[/Script/Engine.RendererSettings]
r.SkinCache.CompileShaders=True
r.SkinCache.DefaultBehavior=1
r.GPUSkin.Support16BitBoneIndex=True
r.GPUSkin.UnlimitedBoneInfluences=True
r.DefaultFeature.AutoExposure=False
r.DefaultFeature.MotionBlur=False
r.GenerateMeshDistanceFields=True
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.Shadow.Virtual.Enable=1
"""


def verify_baseline():
    if sha256(BASE.read_bytes()).hexdigest() != RAIN:
        raise RuntimeError("RainCourt hash mismatch")


def initialize():
    verify_baseline()
    compile(SCRIPT.read_bytes(), str(SCRIPT), "exec")
    if not EDITOR.is_file():
        raise FileNotFoundError(EDITOR)
    STAGE.mkdir(parents=True, exist_ok=False)
    (STAGE / "Content").mkdir()
    (STAGE / "Config").mkdir()
    plugins = ["MetaHumanCharacter", "PythonScriptPlugin", "EditorScriptingUtilities"]
    project = dict(FileVersion=3, EngineAssociation="5.9",
                   Plugins=[dict(Name=name, Enabled=True) for name in plugins])
    PROJECT.write_text(json.dumps(project, indent=2), encoding="utf-8")
    (STAGE / "Config/DefaultEngine.ini").write_text(SETTINGS, encoding="utf-8")


def launch():
    if (STAGE / "AutoRig.started").exists() or (STAGE / "Content/Characters/Daniel.uasset").exists():
        raise RuntimeError("Existing Daniel or prior request. Inspect before continuing.")
    log = STAGE / "Creator.log"
    if log.exists():
        raise FileExistsError(log)
    args = [str(EDITOR), str(PROJECT), f"-ExecutePythonScript={SCRIPT}", "-unattended",
            "-NoLiveCoding", "-nosplash", "-nop4", "-NoSound", "-dx12", "-sm6",
            "-NoAnalytics", f"-abslog={log}"]
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    process = subprocess.Popen(args, startupinfo=info, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
    print("DanielStage PID", process.pid, flush=True)
    result = process.wait()
    verify_baseline()
    print("UE exit", result, "RainCourt unchanged")
    if result or "DC023 optimized build ready" not in log.read_text(encoding="utf-8", errors="ignore"):
        raise RuntimeError("Inspect the private Creator log before further action")


if __name__ == "__main__":
    initialize()
    launch()

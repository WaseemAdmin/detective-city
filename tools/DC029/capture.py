"""Native game captures and CSV profiles for the isolated lighting trial."""
import shutil
import subprocess
import sys
from isolate import ROOT, digest

UE = "C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe"
QUERIES = """r.AntiAliasingMethod r.ScreenPercentage r.DynamicGlobalIlluminationMethod
r.ReflectionMethod r.Shadow.Virtual.Enable r.RayTracing r.Lumen.HardwareRayTracing
r.VolumetricFog r.SkyAtmosphere r.Nanite r.Substrate r.VSync t.MaxFPS
r.Lumen.Reflections.Allow r.Lumen.DiffuseIndirect.Allow r.GenerateMeshDistanceFields
r.ContactShadows sg.ResolutionQuality sg.ShadowQuality sg.ReflectionQuality
sg.GlobalIlluminationQuality r.DynamicRes.OperationMode r.Streaming.PoolSize""".split()
ANGLES = {"Road": (-236,175,46,-12,12), "Facade": (-30,192,145,-2,56),
          "Sign": (380,140,159,21,71),
          "Bridge": (-115,23,129,9,0), "Contact": (-320,-5,39,-6,-15)}


def sequence(folder, label):
    commands = QUERIES.copy()
    flags = []
    if label == "Route":
        return ["-MuirRunTest"], commands + ["DEFER "*160+"CsvProfile Frames=900"]
    flags.extend(["-UseFixedTimeStep", "-FPS=480", "-Seconds=2.7"])
    if label != "Play":
        flags.append("-MuirPassageTest")
    if label in ANGLES:
        x,y,z,p,yaw = ANGLES[label]
        commands.append("DEFER "*160 + f"KE CameraActor K2_TeleportTo '(X={x},Y={y},Z={z})' '(Pitch={p},Yaw={yaw},Roll=0)'")
    elif label not in ("Play", "Matched"):
        raise ValueError(label)
    commands.append("DEFER "*640 + "CsvProfile Frames=520")
    commands.append("DEFER "*1100 + f"Shot filename={(folder/(label+'.png')).as_posix()} -nosuffix")
    return flags, commands


def game(variant, label):
    stage = ROOT / ("Control" if variant == "A" else "Stage")
    level = {"A":"BenchmarkB","B":"LightingB","Final":"LightingFinal","C":"LightingFinal"}[variant] + "SutherlandPassage"
    world = stage / f"Content/{level}.umap"
    before = digest(world)
    folder = ROOT / "Review" / variant
    folder.mkdir(parents=True, exist_ok=True)
    log = folder / (label+".log")
    if log.exists() or (folder/(label+".png")).exists():
        raise FileExistsError(log)
    flags, commands = sequence(folder, label)
    if variant == "C":
        section = "[/Script/Engine.RendererSettings]:"
        flags.append("-ini:Engine:"+(","+section).join(
            [section+"r.RayTracing=True","r.SkinCache.CompileShaders=True","r.Lumen.HardwareRayTracing=True"]))
    args = [UE, str(stage/"MuirPreview.uproject"), "/Game/"+level, "-game", "-RenderOffscreen",
            "-windowed","-ResX=1920","-ResY=1080","-ForceRes","-Muir1890","-dx12","-sm6",
            "-NoLiveCoding","-unattended","-nop4","-nosplash","-NoAnalytics","-NoSound",
            "-abslog="+str(log), *flags]
    line = subprocess.list2cmdline(args)+' -ExecCmds="'+",".join(commands)+'"'
    if len(line)>16200:
        raise ValueError(len(line))
    csv = stage/"Saved/Profiling/CSV"
    known = set(csv.glob("*.csv"))
    print(variant,label,before[:12],flush=True)
    subprocess.run(line,timeout=1200,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    data = log.read_text(encoding="utf-8", errors="replace")
    if ("LogRendererCore: Ray tracing is enabled." in data) != (variant == "C"):
        raise ValueError("Unexpected tracing path")
    if f"DC025 map={level} year=1890 tagged_solids=31" not in data or digest(world)!=before:
        raise ValueError("World verification failed")
    profile, = set(csv.glob("*.csv")) - known
    shutil.copyfile(profile,folder/(label+".csv"))
    if label != "Route":
        if (folder/(label+".png")).read_bytes()[16:24]!=bytes.fromhex("0000078000000438"):
            raise ValueError("Invalid image")
    elif "DC025 test=PASS" not in data:
        raise ValueError("Inspect route")
    print("errors",data.count(": Error:"),"overflow",data.count("Job Queue overflow"),flush=True)


if __name__ == "__main__":
    for shot in sys.argv[2:]:
        game(sys.argv[1],shot)

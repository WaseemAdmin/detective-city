"""Fixed opening pose, matched wall-clock profiles and inspection shots in disposable games."""
import sys
import shutil
from private_stage import REPORT,STAGE
from run import game

QUERIES=("r.AntiAliasingMethod","r.ScreenPercentage","r.DynamicGlobalIlluminationMethod",
         "r.ReflectionMethod","r.Shadow.Virtual.Enable","r.RayTracing","r.Lumen.HardwareRayTracing",
         "r.VolumetricFog","r.SkyAtmosphere","r.Nanite","r.Substrate","r.VSync","t.MaxFPS",
         "r.SkinCache.CompileShaders","r.Lumen.Reflections.HardwareRayTracing","r.GenerateMeshDistanceFields")
POSES={"Side":(-465,195,113,-1.5,0),"Ground":(-236,175,46,-12,12),"Shop":(-30,192,145,-2,56)}
HARDWARE="-ini:Engine:"+",".join("[/Script/Engine.RendererSettings]:"+k+"=True" for k in (
    "r.RayTracing","r.SkinCache.CompileShaders","r.Lumen.HardwareRayTracing"))


def sequence(output,angles):
    commands=list(QUERIES)
    final=output.name.startswith(("Final","Aligned"))
    def later(n,cmd):
        commands.append("DEFER "*n+cmd)
    def frame(n,label):
        later(n,f"Shot filename={(output/(label+'.png')).as_posix()} -nosuffix")
    if angles:
        for i,(name,(x,y,z,p,yaw)) in enumerate(POSES.items()):
            n=(304 if final else 156)+48*i
            later(n,f"KE CameraActor K2_TeleportTo '(X={x},Y={y},Z={z})' '(Pitch={p},Yaw={yaw},Roll=0)'")
            frame(n+38,name)
        if not final:
            later(298,"ShowFlag.Particles 0")
            frame(315,"DryShop")
    elif final:
        later(348,"CsvProfile Frames=100")
        later(478,"fx.Niagara.DumpComponents")
        frame(479,"Street")
        later(531,"fx.Niagara.DumpComponents")
        frame(532,"RainLater")
    else:
        later(143,"CsvProfile Frames=100")
        later(271,"DumpNiagaraWorldManager 1")
        later(274,"fx.Niagara.DumpComponents")
        frame(275,"Street")
        later(313,"fx.Niagara.DumpComponents")
        frame(314,"RainLater")
        later(320,"fx.Niagara.Debug.Hud Enabled=1 OverviewEnabled=1 OverviewMode=0 "
                  "SystemFilter=NS_DuskRain SystemEmitterVerbosity=2")
        frame(334,"Niagara")
    return commands


def capture(label):
    output=REPORT/label
    angles=label.endswith("Angles")
    flags=["-MuirPassageTest","-UseFixedTimeStep","-FPS=240" if label.startswith(("Final","Aligned")) else "-FPS=144","-Seconds=2.7"]
    if label.endswith("HWRT"):
        flags.append(HARDWARE)
    commands=sequence(output,angles)
    output.mkdir()
    folder=STAGE/"Saved/Profiling/CSV"
    known=set(folder.glob("*.csv"))
    data=game(label,flags,commands)
    for path in set(folder.glob("*.csv"))-known:
        shutil.copyfile(path,output/path.name)
    for s in data.splitlines():
        if "Tracing Screenshot" in s or " is Active" in s or "NumParticles(" in s or "call succeeded" in s:
            print(s[:215])
    shots=list(POSES) if angles else ["Street","RainLater"]
    if not label.startswith(("Final","Aligned")):
        shots.append("DryShop" if angles else "Niagara")
    for name in shots:
        with (output/(name+".png")).open("rb") as f:
            if not f.read(24).endswith(bytes.fromhex("0000078000000438")):
                raise ValueError(name)


if __name__=="__main__":
    for label in sys.argv[1:]:
        capture(label)

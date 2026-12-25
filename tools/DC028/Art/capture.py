"""Fixed opening pose, matched wall-clock profiles and inspection shots in disposable games."""
import sys
import shutil
from private28 import REPORT,STAGE
from run import game

QUERIES=("r.AntiAliasingMethod","r.ScreenPercentage","r.DynamicGlobalIlluminationMethod",
         "r.ReflectionMethod","r.Shadow.Virtual.Enable","r.RayTracing","r.Lumen.HardwareRayTracing",
         "r.VolumetricFog","r.SkyAtmosphere","r.Nanite","r.Substrate","r.VSync","t.MaxFPS",
         "r.SkinCache.CompileShaders","r.Lumen.Reflections.HardwareRayTracing","r.GenerateMeshDistanceFields")
POSES={"Depth":(-115,23,129,0,0),"Road":(-236,175,46,-12,12),"Facade":(-30,192,145,-2,56)}
DETAIL={"Stair":(-212,-169,158,17,-29),"Landing":(-36,316,72,-13,36),
        "LandingSide":(-22,318,72,-13,36)}


def sequence(label):
    commands=list(QUERIES)
    shots=[]

    def later(n,cmd):
        commands.append("DEFER "*n+cmd)

    def frame(n,name):
        shots.append(name)
        later(n,f"Shot filename={(REPORT/(name+'.png')).as_posix()} -nosuffix")

    if label in ("Angles","Detail"):
        for i,(name,(x,y,z,p,yaw)) in enumerate((POSES if label=='Angles' else DETAIL).items()):
            n=304+48*i
            later(n,f"KE CameraActor K2_TeleportTo '(X={x},Y={y},Z={z})' '(Pitch={p},Yaw={yaw},Roll=0)'")
            frame(n+38,name)
    elif label=="Street":
        later(348,"CsvProfile Frames=100")
        later(478,"fx.Niagara.DumpComponents")
        frame(479,"Street")
        later(531,"fx.Niagara.DumpComponents")
        frame(532,"RainLater")
    elif label=="Normal":
        later(267,"CsvProfile Frames=100")
        frame(406,"Play")
        frame(461,"PlayLater")
    else:
        raise ValueError(label)
    return commands,shots


def capture(label):
    flags=["-MuirPassageTest","-UseFixedTimeStep","-FPS=240","-Seconds=2.7"]
    if label=="Normal":
        flags.remove("-MuirPassageTest")
    commands,shots=sequence(label)
    folder=STAGE/"Saved/Profiling/CSV"
    known=set(folder.glob("*.csv"))
    if any((REPORT/(name+".png")).exists() for name in shots):
        raise FileExistsError(label)
    data=game(label,flags,commands)
    for path in set(folder.glob("*.csv"))-known:
        shutil.copyfile(path,REPORT/(label+"Profile.csv"))
    for s in data.splitlines():
        if len(s)<450 and any(k in s for k in ("Tracing Screenshot"," is Active","NumParticles(","call succeeded","ShowFlag.Particles")):
            print(s[:215])
    for name in shots:
        with (REPORT/(name+".png")).open("rb") as f:
            if not f.read(24).endswith(bytes.fromhex("0000078000000438")):
                raise ValueError(name)


if __name__=="__main__":
    for label in sys.argv[1:]:
        capture(label)

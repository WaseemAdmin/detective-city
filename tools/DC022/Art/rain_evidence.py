"""A matched pair, then inspection views, all on the same live game camera."""
from datetime import datetime
import re

from rain_basis import FRAMES

QUERIES = ("r.AntiAliasingMethod", "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod",
           "r.VolumetricFog", "r.SkyAtmosphere", "r.Substrate", "r.Nanite", "r.Shadow.Virtual.Enable")
ANGLES = {
    # Camera location cm followed by pitch and yaw. Roll and field of view stay fixed.
    "Floor": (-217, 126, 56, -22, 13),
    "Books": (240, -265, 150, -2, -74),
    "Cast": (605, -18, 157, 0, -57),
    "Harness": (185, 12, 119, 1, 55),
}
SHOTS = ("Hero", "RainLater", "Niagara", *ANGLES)
STAMP = re.compile(r"^\[(\d{4}\.\d\d\.\d\d-\d\d\.\d\d\.\d\d:\d{3})\]\[\s*(\d+)\]")


def sequence(rig):
    camera = rig["camera"]
    if not camera.startswith("CameraActor_") or not camera.removeprefix("CameraActor_").isdigit():
        raise ValueError(f"Unexpected camera {camera}")
    commands = list(QUERIES)

    def shot(frame, name):
        path = (FRAMES/(name+".png")).as_posix()
        commands.append("DEFER "*frame+f"Shot filename={path} -nosuffix")

    # The manager reports tick groups. Two compact component dumps report
    # execution state and particle counts without an intrusive debug overlay.
    commands.append("DEFER "*76+"DumpNiagaraWorldManager 1")
    commands.append("DEFER "*77+"fx.Niagara.DumpComponents")
    shot(78, "Hero")
    commands.append("DEFER "*86+"fx.Niagara.DumpComponents")
    shot(87, "RainLater")
    # Stateless emitters can be absent from the log's CPU emitter list. Collect
    # the runtime overview separately, only in this disposable game session.
    commands.append("DEFER "*91+"fx.Niagara.Debug.Hud Enabled=1 OverviewEnabled=1 OverviewMode=0 "
                    "SystemFilter=NS_CourtRain SystemEmitterVerbosity=2")
    shot(99, "Niagara")
    commands.append("DEFER "*103+"fx.Niagara.Debug.Hud Enabled=0")
    for i, (name, (x, y, z, pitch, yaw)) in enumerate(ANGLES.items()):
        frame = 109 + i*28
        pose = f"'(X={x},Y={y},Z={z})' '(Pitch={pitch},Yaw={yaw},Roll=0)'"
        commands.append("DEFER "*frame+f"KE {camera} K2_TeleportTo {pose}")
        shot(frame+23, name)
    commands.append("DEFER "*227+"Quit")
    return commands


def timing(log):
    """Report wall time from the UE 'up for play' message, never infer fps."""
    staged = None
    samples, moves, dumps = {}, [], []
    ticks = []
    current = None
    for line in log.splitlines():
        stamp = STAMP.match(line)
        if not stamp:
            continue
        when = datetime.strptime(stamp[1], "%Y.%m.%d-%H.%M.%S:%f")
        if "Bringing World /Game/RainCourt.RainCourt up for play" in line:
            staged = when
        if not staged:
            continue
        event = dict(frame=int(stamp[2]), elapsed_s=round((when-staged).total_seconds(), 3))
        shot = re.search(r'Tracing Screenshot "(\w+)" taken with size: 1920 x 1080', line)
        if shot:
            samples[shot[1]] = event
        if "Called 'K2_TeleportTo " in line and "call succeeded" in line:
            moves.append(event)
        if "TickState(" in line or "Instances State(" in line or "Simulation NiagaraSystem " in line:
            ticks.append(line[stamp.end():].strip())
        if "Begin Niagara Dump" in line:
            current = dict(**event, active=[], emitters=[])
            dumps.append(current)
        if "End Niagara Dump" in line:
            current = None
        if current:
            component = re.search(r"Component '(.+?)' Asset '(.+?)' Actor '(.+?)' is Active", line)
            if component:
                current["active"].append(dict(component=component[1], asset=component[2], actor=component[3]))
            emitter = re.search(r"Emitter '(.+?)' ExecutionState\((.+?)\) NumParticles\((\d+)\)", line)
            if emitter:
                current["emitters"].append(dict(name=emitter[1], state=emitter[2], count=int(emitter[3])))
    if tuple(samples) != SHOTS or len(moves) != len(ANGLES):
        raise RuntimeError(f"Check shot trace {samples} and camera moves {moves}")
    for move, previous, name in zip(moves, SHOTS[2:], ANGLES):
        if not samples[previous]["frame"] < move["frame"] < samples[name]["frame"]:
            raise RuntimeError(f"Move did not precede {name}")
    delta = samples["RainLater"]["elapsed_s"] - samples["Hero"]["elapsed_s"]
    return dict(reference="UE log wall time since Bringing World up for play",
                shots=samples, fixed_interval_s=round(delta, 3), moves=moves, angles=ANGLES,
                ticks=ticks, dumps=dumps)


def verify_rain(evidence, applied):
    systems = applied["after"]["systems"]
    enabled = {k.split(".")[-1] for k, actors in systems.items() if any(a["visible"] for a in actors)}
    if not enabled or applied["after"]["exposed"]:
        raise RuntimeError("Legacy suppression or Niagara visibility unconfirmed")
    if len(evidence["dumps"]) != 2 or evidence["fixed_interval_s"] <= 0:
        raise RuntimeError("Need both timed snapshots and positive elapsed time")
    for snapshot, shot in zip(evidence["dumps"], SHOTS):
        active = {a["asset"] for a in snapshot["active"]}
        if not enabled.intersection(active) or abs(snapshot["frame"]-evidence["shots"][shot]["frame"]) > 3:
            raise RuntimeError(f"Unable to match active Niagara system at {shot}")
        counts = [e["count"] for e in snapshot["emitters"] if e["state"] == "Active"]
        print(shot, evidence["shots"][shot], "systems", sorted(active), "active emitters",
              len(counts), "reported particles", sum(counts))
        if not sum(counts):
            print("No positive CPU particle count. Inspect GPU or stateless emitter evidence.")

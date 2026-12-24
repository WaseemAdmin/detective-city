"""One disposable game process. Keep the saved weather, camera and surfaces intact."""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import run_rain
from rain_basis import FRAMES, LEVEL, MAP, digest, record
from rain_evidence import STAMP

OUTPUT = FRAMES / "Isolation"
# UE 5.9 NiagaraRendererSprites.cpp checks this before submitting any sprites.
SWITCH = "fx.EnableNiagaraSpriteRendering"
PAIRS = {"OnA": 76, "OnB": 93, "OffA": 130, "OffB": 147}


def commands():
    timeline = {66: SWITCH+" 1", 98: SWITCH+" 0", 153: "Quit"}
    for name, frame in PAIRS.items():
        timeline[frame-3] = SWITCH
        timeline[frame-2] = "fx.Niagara.DumpComponents"
        timeline[frame] = f"Shot filename={(OUTPUT/(name+'.png')).as_posix()} -nosuffix"
    return ["DEFER "*frame+cmd for frame, cmd in sorted(timeline.items())]


def inspect():
    run_rain.verify()
    start = state = active_frame = None
    results = {}
    log = (OUTPUT/"Isolation.log").read_text(encoding="utf-8", errors="replace")
    if "D3D12 with Feature Level SM6 is supported and will be used" not in log:
        raise RuntimeError("SM6 missing")
    for line in log.splitlines():
        stamp = STAMP.match(line)
        if not stamp:
            continue
        now = datetime.strptime(stamp[1], "%Y.%m.%d-%H.%M.%S:%f")
        frame = int(stamp[2])
        if "Bringing World /Game/RainCourt.RainCourt up for play" in line:
            start = now
        if not start:
            continue
        mode = re.search(re.escape(SWITCH)+r'\s*=\s*"?(true|false|1|0)', line, re.I)
        if mode:
            state = (frame, mode[1].lower() in ("true", "1"))
        if "Asset 'NS_CourtRain' Actor 'NiagaraActor_0' is Active" in line:
            active_frame = frame
        shot = re.search(r'Tracing Screenshot "(\w+)" taken with size: 1920 x 1080', line)
        if shot:
            name = shot[1]
            if not state or state[1] != name.startswith("On") or not 0 < frame-state[0] <= 6:
                raise RuntimeError(f"Unverified sprite state for {name} at {frame}: {state}")
            if active_frame is None or not 0 < frame-active_frame <= 5:
                raise RuntimeError(f"Unverified simulation at {frame}")
            results[name] = dict(frame=frame, elapsed_s=round((now-start).total_seconds(), 3),
                                 sprites=state[1], query_frame=state[0], active_frame=active_frame,
                                 sha256=digest(OUTPUT/(name+".png")))
    if list(results) != list(PAIRS):
        raise RuntimeError(results)
    evidence = dict(switch=SWITCH, reference="UE wall seconds since world up for play",
                    shots=results, map_sha256=digest(MAP), log_sha256=digest(OUTPUT/"Isolation.log"),
                    script_sha256=digest(Path(__file__)))
    print(json.dumps(evidence, indent=2))
    record(OUTPUT/"Isolation.json", evidence)


def capture():
    run_rain.verify()
    before = digest(MAP)
    OUTPUT.mkdir()
    # Redirect only the launcher's new command record and log to the evidence folder.
    try:
        run_rain.FRAMES = OUTPUT
        run_rain.launch("Isolation", [LEVEL, "-game", "-windowed", "-ResX=1920", "-ResY=1080",
                                      "-ForceRes"], commands())
    finally:
        run_rain.FRAMES = FRAMES
    if before != digest(MAP):
        raise RuntimeError("Map changed")
    inspect()


if __name__ == "__main__":
    {"capture": capture, "inspect": inspect}[sys.argv[1]]()

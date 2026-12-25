"""Verify the archive's normal startup defaults and the actual packaged route."""

import json
import re
import subprocess
import sys
import wave
from array import array
from pathlib import Path

from build_windows import MAP, ROOT, digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence import source

WINDOWS = ROOT / "Archive/Windows"
GAME = WINDOWS / "MuirPreview/Binaries/Win64/MuirPreview.exe"
SOUND_CAPTURE = ROOT.parent / "DC031/Review/CaptureTools/record_mix.exe"


def audio_summary(filename, capture_code):
    if capture_code or not filename.is_file():
        return {"process_loopback": False}
    with wave.open(str(filename), "rb") as sound:
        if sound.getsampwidth() != 2:
            raise ValueError("Unexpected Core Audio PCM width")
        samples = array("h", sound.readframes(sound.getnframes()))
        duration = sound.getnframes() / sound.getframerate()
        peak = max(map(abs, samples), default=0)
        return {
            "process_loopback": True,
            "signal_above_noise_floor": duration >= 5 and peak >= 32,
            "channels": sound.getnchannels(),
            "rate_hz": sound.getframerate(),
            "duration_seconds": round(duration, 2),
            "peak_16bit": peak,
        }


def run(folder):
    cook = (ROOT / "Package.log").read_text(encoding="utf-8", errors="replace")
    for requirement in ("BUILD SUCCESSFUL", "ARCHIVE COMMAND COMPLETED",
                        "Shader Library 'Global' (PCD3D_SM6-PCD3D_SM6)",
                        "Shader Library 'MuirPreview' (PCD3D_SM6-PCD3D_SM6)"):
        if requirement not in cook:
            raise ValueError(f"Package log did not establish {requirement}")

    folder.mkdir()
    runtime_log = folder / "Gameplay.log"
    sound_file = folder / "GameMix.wav"
    arguments = [str(GAME), "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes",
                 "-RenderOffscreen", "-unattended", "-NoMouseCapture", "-NoMouse", "-NoAnalytics",
                 "-MuirPassageTest", "-UseFixedTimeStep", "-FPS=30", "-abslog=" + str(runtime_log)]
    with (folder / "Loopback.log").open("xb", buffering=0) as audio_log:
        with subprocess.Popen(arguments, cwd=WINDOWS, creationflags=subprocess.CREATE_NO_WINDOW) as game:
            recorder = None
            if SOUND_CAPTURE.is_file():
                recorder = subprocess.Popen([str(SOUND_CAPTURE), str(game.pid), str(sound_file)],
                                            stdout=audio_log, stderr=subprocess.STDOUT,
                                            creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                status = game.wait(timeout=180)
            except subprocess.TimeoutExpired:
                game.kill()
                raise
            if status:
                raise RuntimeError(f"Standalone executable exited with {status}. See {runtime_log}")
            capture_code = recorder.wait(timeout=20) if recorder else 1

    report = runtime_log.read_text(encoding="utf-8", errors="replace")
    for requirement in ('shaderplatform="PCD3D_SM6"', 'rhiname="D3D12"'):
        if requirement not in report:
            raise ValueError(f"Standalone renderer did not establish {requirement}")
    source(runtime_log, MAP)
    frames, = re.findall(r"DC025 test=PASS step=26 frames=(\d+)", report)
    result = {
        "executable_sha256": digest(GAME),
        "map": f"/Game/{MAP}",
        "default_rhi": "D3D12 PCD3D_SM6",
        "route_passed": True,
        "route_samples": int(frames),
        "audio": audio_summary(sound_file, capture_code),
    }
    (folder / "Verified.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "Smoke"
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
        raise ValueError("Choose a fresh local evidence directory name")
    run(ROOT / name)

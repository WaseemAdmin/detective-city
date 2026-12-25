"""Record the selected game window during the real-time traversal and run checks."""
import subprocess
import time

from capture import UE, calibration
from isolate import ROOT, STAGE, WORLD


def record():
    folder = ROOT / "Review/Recording"
    folder.mkdir()
    log = folder / "Gameplay.log"
    video = folder / "Gameplay.mp4"
    args = [str(UE), str(STAGE/"MuirPreview.uproject"), "/Game/" + WORLD,
            "-game", "-dx12", "-sm6", "-windowed", "-ResX=1920", "-ResY=1080",
            "-ForceRes", "-NoLiveCoding", "-NoSound", "-nop4", "-Muir1890", "-Muir030",
            "-MuirRunTest", calibration("B"), "-unattended", "-NoMouseCapture", "-NoMouse", "-nosplash",
            "-abslog=" + str(log)]
    with subprocess.Popen(args) as game:
        deadline = time.monotonic() + 180
        while game.poll() is None and time.monotonic() < deadline:
            if log.exists() and f"DC025 map={WORLD}" in log.read_text(errors="replace"):
                break
            time.sleep(.2)
        else:
            raise RuntimeError("The selected game did not reach its world marker in time")
        # Windows Graphics Capture reads only the visible game window.
        source = "gfxcapture=window_title=^MuirPreview.*:window_exe=UnrealEditor.exe:capture_cursor=0:max_framerate=30"
        subprocess.run(["ffmpeg", "-v", "warning", "-nostdin", "-n", "-filter_complex",
                        source + ",hwdownload,format=bgra,format=yuv420p", "-an",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                        "-threads", "4", "-r", "30", "-movflags", "+faststart",
                        "-t", "100", str(video)], timeout=120, check=True)
    evidence = log.read_text(errors="replace")
    if game.returncode or "adult_actor=BP_Daniel030" not in evidence or "DC025 test=PASS" not in evidence:
        raise RuntimeError("The movement recording did not pass the native test")


if __name__ == "__main__":
    record()

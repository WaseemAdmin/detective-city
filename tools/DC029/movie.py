"""Record just the visible Unreal game window during the real-time passage test."""
import subprocess
import time
from capture import UE, ROOT


def record():
    folder = ROOT/"Review/Final"
    log = folder/"Passage.log"
    video = folder/"Passage.mp4"
    if log.exists() or video.exists():
        raise FileExistsError(log)
    args = [UE,str(ROOT/"Stage/MuirPreview.uproject"),"/Game/LightingFinalSutherlandPassage",
            "-game","-dx12","-sm6","-windowed","-ResX=1920","-ResY=1080","-ForceRes",
            "-NoLiveCoding","-NoSound","-nop4","-Muir1890","-MuirPassageTest","-unattended",
            "-NoMouseCapture","-NoMouse","-nosplash","-abslog="+str(log)]
    with subprocess.Popen(args) as game:
        while game.poll() is None:
            if log.exists() and "DC025 map=LightingFinalSutherlandPassage" in log.read_text(errors="replace"):
                break
            time.sleep(.2)
        else:
            raise RuntimeError("Game exited before loading")
        source = "gfxcapture=window_title=^MuirPreview.*:window_exe=UnrealEditor.exe:capture_cursor=0:max_framerate=30"
        subprocess.run(["ffmpeg","-v","warning","-nostdin","-n","-filter_complex",
                        source+",hwdownload,format=bgra,format=yuv420p","-an","-c:v","libx264",
                        "-preset","veryfast","-crf","20","-threads","4","-r","30",
                        "-movflags","+faststart","-t","42",str(video)],
                       timeout=85,check=True)
    if game.returncode or "DC025 test=PASS" not in log.read_text(errors="replace"):
        raise ValueError("Check movement log")


if __name__ == "__main__":
    record()

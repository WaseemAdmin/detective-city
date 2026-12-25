"""Use one representative native game run for traversal, video and timing."""
import json
import re
import shutil
import subprocess
import time
import wave

from capture import gameplay_args, verify_run
from isolate import EVIDENCE, STAGE, FINAL, digest


def start_mix(pid, folder, logfile):
    helper = EVIDENCE/"CaptureTools/record_mix.exe"
    if not helper.is_file():
        return None, None
    process = subprocess.Popen([str(helper), str(pid), str(folder/"GameMix.wav")],
                               stdout=logfile, stderr=subprocess.STDOUT,
                               creationflags=subprocess.CREATE_NO_WINDOW)
    start = time.monotonic()
    while process.poll() is None and time.monotonic() - start < 3:
        if "active" in (folder/"Mix.log").read_text(errors="replace"):
            return process, time.monotonic()
        time.sleep(.025)
    return process, None


def deliver(folder, offset):
    picture = folder/"Picture.mp4"
    final = folder/"Gameplay.mp4"
    audio = folder/"GameMix.wav"
    if offset is not None and audio.is_file():
        try:
            with wave.open(str(audio), "rb") as stream:
                has_signal = any(stream.readframes(stream.getnframes()))
        except (wave.Error, EOFError):
            has_signal = False
        if has_signal:
            subprocess.run(["ffmpeg","-v","error","-nostdin","-n","-i",str(picture),
                            "-ss",f"{offset:.3f}","-i",str(audio),"-map","0:v:0","-map","1:a:0",
                            "-c:v","copy","-c:a","aac","-b:a","160k","-af","apad","-shortest",
                            "-movflags","+faststart",str(final)],check=True,timeout=40)
            return True
    shutil.copyfile(picture,final)
    print("The process capture did not contain usable game audio",flush=True)
    return False


def verify_video(path, with_audio):
    details = json.loads(subprocess.check_output([
        "ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height",
        "-of","json",str(path)]))
    streams = details["streams"]
    video, = [s for s in streams if s["codec_type"]=="video"]
    duration = float(details["format"]["duration"])
    if not 25<=duration<=105 or min(video["width"],video["height"])<720:
        raise ValueError(f"Unexpected recording dimensions or duration: {details}")
    if any(s["codec_type"]=="audio" for s in streams)!=with_audio:
        raise ValueError("Unexpected stream in the final recording")
    return duration


def record():
    folder = EVIDENCE/"Recording"
    folder.mkdir()
    log = folder/"Gameplay.log"
    video = folder/"Picture.mp4"
    world = STAGE/"Content"/(FINAL+".umap")
    before = digest(world)
    profile_folder = STAGE/"Saved/Profiling/CSV"
    existing = set(profile_folder.glob("*.csv"))
    args = gameplay_args(STAGE, FINAL, log) + [
        "-MuirRunTest", "-unattended", "-NoMouseCapture", "-NoMouse", "-NoAnalytics"]
    call = subprocess.list2cmdline(args) + ' -ExecCmds="' + "DEFER " * 160 + 'CsvProfile Frames=900"'
    with subprocess.Popen(call) as game:
        deadline = time.monotonic() + 180
        while game.poll() is None and time.monotonic() < deadline:
            if log.exists() and f"DC025 map={FINAL}" in log.read_text(errors="replace"):
                break
            time.sleep(.2)
        else:
            raise RuntimeError("The living street did not start")
        # Capture only the playable window. The engine is free to render other frame rates.
        source = "gfxcapture=window_title=^MuirPreview.*:window_exe=UnrealEditor.exe:capture_cursor=0:max_framerate=30"
        with (folder/"Mix.log").open("xb",buffering=0) as logfile:
            mix, active = start_mix(game.pid, folder, logfile)
            offset = time.monotonic() - active if active is not None else None
            subprocess.run(["ffmpeg","-v","warning","-nostdin","-n","-filter_complex",
                            source+",hwdownload,format=bgra,format=yuv420p","-an","-c:v","libx264",
                            "-preset","veryfast","-crf","20","-threads","4","-r","30",
                            "-movflags","+faststart","-t","100",str(video)],check=True,timeout=125)
        game.wait(timeout=20)
        if mix is not None and mix.wait(timeout=10) != 0:
            offset = None
    data = verify_run(log, FINAL)
    if game.returncode or "DC025 test=PASS" not in data or digest(world) != before:
        raise RuntimeError("Inspect native route result")
    if "inspecting=1" not in data:
        raise RuntimeError("The watch view is absent")
    profile, = set(profile_folder.glob("*.csv")) - existing
    shutil.copyfile(profile,folder/"Profile.csv")
    with_audio = deliver(folder, offset)
    duration = verify_video(folder/"Gameplay.mp4",with_audio)
    metadata = dict(map_sha256=before, passed=True, audio=with_audio,
                    duration_seconds=duration,trials=len(re.findall(r"DC025 run=.*? pass=1", data)),
                    vsm_overflows=data.count("Job Queue overflow"))
    (folder/"Result.json").write_text(json.dumps(metadata,indent=2))
    print(metadata,flush=True)


if __name__=="__main__":
    record()

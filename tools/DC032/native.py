"""Use the existing Shadow capture tools with the isolated workshop project."""

import argparse
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "DC031"))

import capture
from evidence import BASELINE, CANDIDATES, source
from record import verify_video


ROOT = Path("C:/Hackathon/DC032")
STAGE = ROOT / "Stage"
BASELINE_SHA = "11bb77cefa956d392a82bbd25fc99d8af7d8b0f7bc4a69d7abc44df054139552"
DETAIL_VIEWS = {
    # Look across the bench surface without moving or hiding the watch.
    "Workbench": (300, (306, 759, 154, -18, -56)),
    "Cabinet": (465, (316, 1220, 149, -2, 43)),
}


def matched_route(level, expected, folder):
    world = STAGE / "Content" / (level + ".umap")
    if capture.digest(world) != expected:
        raise ValueError(f"{level} differs from the reviewed map")
    folder.mkdir(parents=True, exist_ok=True)
    log = folder / (level + ".log")
    if log.exists():
        raise FileExistsError(log)
    arguments = capture.gameplay_args(STAGE, level, log) + [
        "-RenderOffscreen", "-unattended", "-NoSound", "-NoAnalytics",
        "-MuirPassageTest", "-UseFixedTimeStep", "-FPS=30",
    ]
    subprocess.run(arguments, check=True, timeout=600)
    evidence, _ = source(log, level)
    if capture.digest(world) != expected:
        raise ValueError(f"{level} changed during play")
    print(evidence, flush=True)


def viewport_movie(level, expected, folder):
    world = STAGE / "Content" / (level + ".umap")
    if capture.digest(world) != expected:
        raise ValueError("The saved map differs from the reviewed candidate")
    frames = folder / "Frames"
    commands = folder / "Binaries" / "Capture.txt"
    frames.mkdir(parents=True)
    commands.parent.mkdir()
    # Keep one native frame for every two ticks of the verified 30 Hz route.
    schedule = range(16, 1124, 2)
    paths = [frames / f"Frame_{index:04d}.png" for index in range(len(schedule))]
    commands.write_text("".join(
        "DEFER " * frame + f"Shot filename={image.as_posix()} -nosuffix\n"
        for frame, image in zip(schedule, paths)
    ), encoding="ascii")
    log = folder / "Gameplay.log"
    arguments = capture.gameplay_args(STAGE, level, log) + [
        "-RenderOffscreen", "-unattended", "-NoSound", "-NoAnalytics", "-NoMouseCapture", "-NoMouse",
        "-MuirPassageTest", "-UseFixedTimeStep", "-FPS=30",
        '-ExecCmds="exec ' + commands.as_posix() + '"',
    ]
    # Use a literal quoted ExecCmds value, as in the matched still capture.
    call = subprocess.list2cmdline(arguments[:-1]) + " " + arguments[-1]
    subprocess.run(call, check=True, timeout=600, creationflags=subprocess.CREATE_NO_WINDOW)
    source(log, level, validate_stills=False)
    if capture.digest(world) != expected:
        raise ValueError("The saved map changed during capture")
    missing = [index for index, image in enumerate(paths) if not image.is_file()]
    # A route checkpoint can use the engine's single screenshot slot. Preserve
    # the preceding picture for a single video tick in that case.
    if len(missing) > 10 or any(index == 0 or index - 1 in missing for index in missing):
        raise ValueError(f"Unexpected missing viewport frames: {missing[:20]}")
    for index in missing:
        shutil.copyfile(paths[index - 1], paths[index])
    for image in paths:
        with image.open("rb") as stream:
            header = stream.read(24)
        if not header.startswith(b"\x89PNG\r\n\x1a\n") or struct.unpack(">II", header[16:]) != (1920, 1080):
            raise ValueError(f"Unexpected native viewport dimensions in {image.name}")
    movie = folder / "Gameplay.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-framerate", "15",
                    "-i", str(frames / "Frame_%04d.png"), "-an", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20", "-threads", "4",
                    "-movflags", "+faststart", str(movie)], check=True, timeout=180)
    print(f"{verify_video(movie, False):.2f} seconds; {len(missing)} held frames", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("baseline-details", "candidate-details", "candidate-route", "movie"))
    parser.add_argument("--candidate-sha")
    parser.add_argument("--candidate-level", choices=CANDIDATES, default=CANDIDATES[-1])
    parser.add_argument("--evidence", type=Path, default=ROOT / "Review")
    args = parser.parse_args()
    capture.BASE = capture.STAGE = STAGE
    level = args.candidate_level
    capture.WORLD, capture.FINAL = BASELINE, level
    capture.EVIDENCE = args.evidence
    capture.CAMERAS = DETAIL_VIEWS
    if args.mode == "baseline-details":
        capture.capture("A", BASELINE_SHA)
        return
    sha = args.candidate_sha or ""
    if not re.fullmatch(r"[a-f0-9]{64}", sha):
        parser.error("A reviewed candidate SHA-256 is required")
    if capture.digest(STAGE / "Content" / (level + ".umap")) != sha:
        raise ValueError("The saved candidate differs from the reviewed map")
    if args.mode == "candidate-details":
        capture.capture("B", sha)
    elif args.mode == "candidate-route":
        matched_route(level, sha, args.evidence)
    else:
        viewport_movie(level, sha, args.evidence)


if __name__ == "__main__":
    main()

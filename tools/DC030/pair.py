"""Publish original game PNGs and verify lossless comparison layouts."""
from pathlib import Path
import shutil
import subprocess

from isolate import ROOT, digest

OUTPUT = Path(__file__).resolve().parents[2] / "docs/DC030"


def pixels(path):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path),
                                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        with source.open("rb") as original, target.open("xb") as file:
            shutil.copyfileobj(original, file)
    if digest(source) != digest(target):
        raise RuntimeError(target)


def publish(a, b, section, excluded=()):
    sources = (ROOT / "Review" / a, ROOT / "Review" / b)
    a_images = {path.name for path in sources[0].glob("*.png")} - set(excluded)
    b_images = {path.name for path in sources[1].glob("*.png")} - set(excluded)
    if not a_images or a_images != b_images:
        raise ValueError(f"Incomplete {section} comparison")
    for name in sorted(a_images):
        left, right = (OUTPUT / section / trial / name for trial in "AB")
        for source, target in zip(sources, (left, right)):
            copy(source / name, target)
        pair = OUTPUT / section / name
        if not pair.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-n", "-i", str(left), "-i", str(right),
                            "-filter_complex", "hstack=inputs=2", "-frames:v", "1", str(pair)],
                           check=True)
        a_rgb, b_rgb = map(pixels, (left, right))
        stride = 1920 * 3
        if len(a_rgb) != len(b_rgb) or len(a_rgb) != stride * 1080:
            raise ValueError("Unexpected original dimensions")
        composed = b"".join(a_rgb[i:i+stride] + b_rgb[i:i+stride]
                            for i in range(0, len(a_rgb), stride))
        if pixels(pair) != composed:
            raise RuntimeError(f"Changed pixels in {pair}")
        print(section, name, flush=True)


if __name__ == "__main__":
    publish("A-Street", "B-Street", "Gameplay")
    publish("A-Dusk", "B-Dusk", "Dusk")
    publish("NeutralA", "NeutralB", "Neutral", excluded=("Rear.png",))

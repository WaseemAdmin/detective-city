"""Build lossless review pairs from original game captures, checking both halves."""
from pathlib import Path
import shutil
import subprocess
from capture import ANGLES, ROOT
from isolate import digest

PUBLIC = Path(__file__).resolve().parents[2]/"docs/DC029"


def pixels(path):
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(path),
                                    "-f","rawvideo","-pix_fmt","rgb24","-"])


def copy_new(source, target):
    if not target.exists():
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
    if digest(source) != digest(target):
        raise ValueError(target)


def pair(label):
    files = []
    for trial in "AB":
        target = PUBLIC/trial/(label+".png")
        copy_new(ROOT/"Review"/("Final" if trial=="B" else "A")/target.name,target)
        files.append(target)
    target = PUBLIC/(label+"Pair.png")
    if not target.exists():
        subprocess.run(["ffmpeg","-v","error","-n","-i",str(files[0]),"-i",str(files[1]),
                        "-filter_complex","hstack=inputs=2","-frames:v","1",str(target)],check=True)
    left,right = map(pixels,files)
    width = 3*1920
    if len(left)!=len(right) or len(left)!=width*1080:
        raise ValueError("Unexpected capture size")
    joined = b"".join(left[i:i+width]+right[i:i+width] for i in range(0,len(left),width))
    if joined!=pixels(target):
        raise ValueError("Changed pixels in "+label)
    print(label,"verified")


if __name__=="__main__":
    for name in ("Play","Matched",*ANGLES):
        pair(name)

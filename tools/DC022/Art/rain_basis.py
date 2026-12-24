"""Common RainCourt paths. All readers use the same verified transfer or project inputs."""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1]
sys.path.insert(0, str(TOOLS/"DC021/Art"))
from court_basis import CONTENT, PROJECT, digest, read, record

LEVEL = "/Game/RainCourt"
ROOT = LEVEL+"Assets"
MAP = CONTENT/"RainCourt.umap"
ASSETS = CONTENT/"RainCourtAssets"
BASE = "6ed0b7475b184c60086752b00897772ba3bacdbb1b9ea25555c6dded51c16c5b"
FRAMES = PROJECT.parents[1]/"RainCourtFrames"
APPLIED = FRAMES/"Applied.json"
TRANSFER = TOOLS.parent/".band/stage/DC022-Art"
MODULES = ("Street", "Cast", "Rain")


def module(group):
    folder = TRANSFER/group
    if not folder.is_dir():
        folder = HERE.parent/group
    return folder/(group.lower()+".py")

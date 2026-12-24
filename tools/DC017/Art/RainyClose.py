"""Assemble the isolated UE 5.9 RainyClose map from the verified OldTown revision."""
import hashlib
from pathlib import Path
import runpy
import sys

import unreal as ue

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "DC016/Art")]
from gaslight import dusk
from ironwork import Fittings
from rainy_surfaces import palette, paving, relight_blocks


ROOT = Path("C:/Hackathon/DC015")
PROJECT = ROOT / "Unreal"
TARGET = "/Game/RainyClose"
ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
LEVELS = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def isolate():
    actual = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if actual != PROJECT or not (actual / "CityStudy.uproject").is_file():
        raise RuntimeError("Only the CityStudy copy may be staged")
    if hashlib.sha256((actual / "Content/OldTown.umap").read_bytes()).hexdigest() != (
            "8dd06009395e8fa10526cf90d28d3e32e2ffd19332c11e4eb1a76454ef3cd3aa"):
        raise RuntimeError("Unexpected OldTown revision")
    lib = ue.EditorAssetLibrary
    if lib.does_asset_exist(TARGET) or lib.does_directory_exist(TARGET+"Assets"):
        raise FileExistsError("RainyClose or its asset folder already exists")
    if not LEVELS.new_level_from_template(TARGET, "/Game/OldTown"):
        raise RuntimeError("Could not instantiate OldTown")
    if LEVELS.get_current_level().get_path_name() != TARGET + ".RainyClose:PersistentLevel":
        raise RuntimeError("Unexpected active map")


def delivery():
    actor = runpy.run_path(str(HERE.parent / "Life/life.py"))["dress"](ACTORS)
    centre, extent = actor.get_actor_bounds(False)
    # Interchange can deliver (right,-uphill,height). Detect that layout
    # from the narrow verge envelope before applying any additional yaw.
    if centre.x < -270 and extent.x < 140 and extent.y > 260:
        actor.set_actor_rotation(ue.Rotator(yaw=90), False)
        centre, extent = actor.get_actor_bounds(False)
    if centre.y + extent.y > -268 or centre.y - extent.y < -502:
        raise RuntimeError(f"Delivery outside left verge: {centre} +/- {extent}")
    ue.log(f"RainyClose delivery bounds {centre} +/- {extent}")


def stage():
    isolate()
    materials = palette()
    if not all(materials.values()):
        raise RuntimeError("Missing linked material")
    relight_blocks(ACTORS, materials)
    paving(ACTORS, ROOT / "RainyCloseFrames/Courses.glb")
    dusk(ACTORS)
    Fittings(ACTORS, materials).build()
    delivery()
    drops = runpy.run_path(str(HERE.parent / "Rain/rain.py"))["add_rain"](ACTORS)
    if not drops or not LEVELS.save_current_level():
        raise RuntimeError("RainyClose did not save")
    ue.log(f"DC017 saved RainyClose with {len(drops)} rain paths")


stage()

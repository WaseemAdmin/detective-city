"""Single finishing pass on the backed-up first RainyClose map."""
import hashlib
from pathlib import Path
import runpy
import sys

import unreal as ue

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "DC016/Art")]
from gaslight import lantern
from ironwork import Fittings
from rainy_surfaces import Surface
from wet_light import glaze


ROOT = Path("C:/Hackathon/DC015")
FIRST = "1ab968b01c807b37f3bcc7199a7415bb4ca8c45f6eb00882394ca7736bda90c3"


def scatter(actor):
    sun = actor.get_component_by_class(ue.DirectionalLightComponent)
    if sun.get_editor_property("atmosphere_sun_light"):
        sun.set_intensity(3370.)
        sun.set_light_color(ue.LinearColor(.68, .80, 1, 1))
        sun.set_editor_property("specular_scale", .015)
    else:
        # A low diffuse component reaches the masonry beneath the eaves.
        uphill = actor.get_actor_rotation().yaw > 0
        sun.set_intensity(2980. if uphill else 1720.)
        sun.set_light_color(ue.LinearColor(.59, .77, 1, 1))
        sun.set_editor_property("specular_scale", .06)
        if uphill:
            actor.set_actor_rotation(ue.Rotator(pitch=-42, yaw=27), False)


def bell(actors):
    # A lit reveal behind the bell allows the clapper to read through mist.
    inner = Surface("BellReveal").lit((.37, .33, .28), (207, 153, 94))
    Fittings(actors, {"Reveal": inner}).add("Reveal", (6445, -638, 2340), (12, 280, 218))
    lantern(actors, (5810, -235, 2480), 22400, 974, 8400, .1)
    lantern(actors, (3610, -50, 1240), 69000, 2180, 9600, .045)


def sheets(actors):
    paths = list(runpy.run_path(str(HERE.parent/"Rain/rain.py"))["_rain_paths"]())
    counts = dict(rain=0, road=0, lights=0, sky=0)
    for actor in actors.get_all_level_actors():
        label = actor.get_actor_label()
        if label.startswith("UpperClose_Rain_"):
            track = paths[int(label.rsplit("_", 1)[1])]
            phase, rate, length, opacity, warmth = track.data
            component = actor.get_component_by_class(ue.StaticMeshComponent)
            component.set_default_custom_primitive_data_float_array(
                0, [phase, rate, length / 1.24, opacity * 1.87, warmth])
            sx, sy, sz = track.scale
            actor.set_actor_scale3d(ue.Vector(sx * 1.16, sy * 1.16, sz))
            counts["rain"] += 1
        elif label == "Worn granite courses":
            glaze(actor.get_component_by_class(ue.StaticMeshComponent))
            counts["road"] += 1
        elif isinstance(actor, ue.DirectionalLight):
            scatter(actor)
            counts["lights"] += 1
        elif isinstance(actor, ue.SkyLight):
            actor.get_component_by_class(ue.SkyLightComponent).set_intensity(1.63)
            counts["sky"] += 1
    if counts != dict(rain=577, road=1, lights=3, sky=1):
        raise RuntimeError(f"Unexpected first map layout {counts}")
    ue.log(f"RainyClose scattered light and strengthened streaks {counts}")


def finish():
    actual = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if actual != ROOT / "Unreal":
        raise RuntimeError("Only CityStudy may be opened")
    for path in (actual, ROOT/"RainyCloseFrames/First"):
        if hashlib.sha256((path/"Content/RainyClose.umap").read_bytes()).hexdigest() != FIRST:
            raise RuntimeError("Missing or unexpected first version")
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    if not levels.load_level("/Game/RainyClose") or levels.get_current_level().get_path_name() != (
            "/Game/RainyClose.RainyClose:PersistentLevel"):
        raise RuntimeError("RainyClose required")
    sheets(actors)
    bell(actors)
    if not levels.save_current_level():
        raise RuntimeError("Save failed")
    ue.log("DC017 saved finished RainyClose")


if __name__ == "__main__":
    finish()

"""CityStudy editor pass from the reviewed, immutable BellClose package."""
import hashlib
from pathlib import Path
import runpy
import sys

import unreal as ue

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"DC017/Art"), str(HERE.parents[1]/"DC016/Art")]
from casework import display, frontage
from gaslight import lantern
from vapour import LIB, ROOT, install


PROJECT = Path("C:/Hackathon/DC015/Unreal")
LEVEL = "/Game/GaslightClose"
ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
EDITOR = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def isolate():
    actual = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if actual != PROJECT or not (actual/"CityStudy.uproject").is_file():
        raise RuntimeError("Only the CityStudy copy may be staged")
    if hashlib.sha256((actual/"Content/BellClose.umap").read_bytes()).hexdigest() != (
            "7dc7de89e3fb758d986125e088be7d4b845850bae3df657f7402113e05119ff5"):
        raise RuntimeError("Unexpected BellClose revision")
    if LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(ROOT):
        raise FileExistsError("GaslightClose already exists")
    if not EDITOR.new_level_from_template(LEVEL, "/Game/BellClose"):
        raise RuntimeError("Could not instantiate BellClose")
    if EDITOR.get_current_level().get_path_name() != LEVEL + ".GaslightClose:PersistentLevel":
        raise RuntimeError("Unexpected active map")


def gaslight():
    changed = dict(glass=0, lamps=0, fog=0, sky=0)
    for actor in ACTORS.get_all_level_actors():
        if isinstance(actor, ue.ExponentialHeightFog):
            fog = actor.get_component_by_class(ue.ExponentialHeightFogComponent)
            fog.set_fog_density(.132)
            fog.set_fog_height_falloff(.47)
            fog.set_second_fog_density(.068)
            fog.set_second_fog_height_offset(-80.)
            fog.set_second_fog_height_falloff(2.15)
            fog.set_fog_inscattering_color(ue.LinearColor(.29, .33, .50, 1))
            fog.set_volumetric_fog_extinction_scale(1.19)
            changed["fog"] += 1
        elif isinstance(actor, ue.SkyAtmosphere):
            sky = actor.get_component_by_class(ue.SkyAtmosphereComponent)
            sky.set_sky_luminance_factor(ue.LinearColor(1.78, 1.26, 1.23, 1))
            changed["sky"] += 1
        elif isinstance(actor, ue.PointLight):
            p = actor.get_actor_location()
            lamp = actor.get_component_by_class(ue.PointLightComponent)
            if abs(abs(p.y)-343) < .1:
                # The uphill pair stays quieter than the foreground pools.
                lamp.set_intensity(5870 if p.x < 0 else 3850)
                lamp.set_volumetric_scattering_intensity(2.35)
                lamp.set_editor_property("attenuation_radius", 725.)
                lamp.set_soft_source_radius(19.)
                changed["lamps"] += 1
            elif abs(p.y-509) < .1 and 190 < p.x < 590:
                lamp.set_intensity(690.)
                lamp.set_temperature(2630.)
                lamp.set_volumetric_scattering_intensity(.52)
                changed["glass"] += 1
    if changed != dict(glass=3, lamps=4, fog=1, sky=1):
        raise RuntimeError(f"Unexpected lighting rig {changed}")
    # Short reach brings out the brass tooling without reaching the wax seal.
    for x in (318, 487):
        fill = lantern(ACTORS, (x, 487, 193), 128, 119, 3010, .45)
        fill.set_volumetric_scattering_intensity(.18)
    ue.log(f"GaslightClose local lighting {changed} and two cabinet fills")


def stage():
    isolate()
    gaslight()
    install(ACTORS)
    palette = frontage(ACTORS, HERE.parent/"Frontage/Frontage.glb")
    display(ACTORS, palette)
    if runpy.run_path(str(HERE.parent/"Road/road.py"))["wet"](ACTORS) != 4:
        raise RuntimeError("Incomplete road")
    if not EDITOR.save_current_level():
        raise RuntimeError("GaslightClose save failed")
    ue.log("DC019 saved GaslightClose")


stage()

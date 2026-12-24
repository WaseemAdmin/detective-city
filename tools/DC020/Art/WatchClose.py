"""One editor integration into a fresh WatchClose map. The original route stays intact."""
import hashlib
from pathlib import Path
import runpy
import sys

import unreal as ue

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), *(str(HERE.parents[1] / f"DC0{n}/Art") for n in (19, 17, 16))]
from finishes import LIB, import_one
from surfaces_watch import ROOT, CabinetBack, road_surface, save_new

LEVEL = "/Game/WatchClose"
ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
EDITOR = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def isolate():
    actual = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if actual != Path("C:/Hackathon/DC015/Unreal") or not (actual/"CityStudy.uproject").is_file():
        raise RuntimeError("Only CityStudy may be staged")
    base = actual / "Content/GaslightClose.umap"
    if hashlib.sha256(base.read_bytes()).hexdigest() != (
            "1a228574260692afff03fb78cfbfcdec849859231ccace33c8b9f12952394c2e"):
        raise RuntimeError("Unexpected GaslightClose revision")
    if LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(ROOT):
        raise FileExistsError("WatchClose already exists")
    if not EDITOR.new_level_from_template(LEVEL, "/Game/GaslightClose"):
        raise RuntimeError("Template copy failed")
    if EDITOR.get_current_level().get_path_name() != LEVEL + ".WatchClose:PersistentLevel":
        raise RuntimeError("Unexpected active map")


def align(actor):
    # Compare both Interchange orientations against check_hero.verify's baked bounds in cm.
    expected = (-204, -315.3, -8.03, 1170.3, 512.1, 393.4)
    for yaw in (0, 90):
        if yaw:
            actor.set_actor_rotation(ue.Rotator(yaw=yaw), False)
        c, e = actor.get_actor_bounds(False)
        bounds = (c.x-e.x, c.y-e.y, c.z-e.z, c.x+e.x, c.y+e.y, c.z+e.z)
        if max(abs(a - b) for a, b in zip(bounds, expected)) < 2:
            ue.log(f"DC020 HeroFront yaw {yaw} bounds {bounds}")
            return
    raise RuntimeError(f"Frontage outside baked bounds {expected} at {bounds}")


def frontage():
    path = HERE.parent/"Frontage/HeroFront.glb"
    mesh = import_one(path, ROOT+"/Frontage", ue.StaticMesh)
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh, settings, True)
        save_new(mesh)
    actor = ACTORS.spawn_actor_from_object(mesh, ue.Vector(), ue.Rotator())
    actor.set_actor_label("WatchClose fittings and verge")
    align(actor)
    part = actor.get_component_by_class(ue.StaticMeshComponent)
    part.set_cast_shadow(False)
    part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    for i in range(part.get_num_materials()):
        key = mesh.get_material(i).get_name()
        folder = ("BellCloseAssets/Masonry" if key.startswith(("Stone_", "Iron_"))
                  else "GaslightCloseAssets/Atmosphere")
        mat = LIB.load_asset(f"/Game/{folder}/{key}")
        if not isinstance(mat, ue.MaterialInterface):
            raise RuntimeError("Missing finish " + key)
        part.set_material(i, mat)
    ue.log(f"DC020 assigned {part.get_num_materials()} frontage finishes")


def belfry():
    # Keep the shaft foot fixed. At 54 degrees the old coping cut 7 px off the clapper.
    lift = 115.
    shifted = []
    shafts = 0
    for actor in ACTORS.get_all_level_actors():
        p = actor.get_actor_location()
        if 6200 < p.x < 6500 and abs(p.y+638) < 230 and isinstance(actor, ue.StaticMeshActor):
            if abs(p.z-1230) < .1 and abs(p.x-6420) < .1:
                size = actor.get_actor_scale3d()
                actor.set_actor_scale3d(ue.Vector(size.x, size.y, size.z + lift/100))
                actor.set_actor_location(ue.Vector(p.x, p.y, p.z+lift/2), False, True)
                shafts += 1
            elif p.z > 2160:
                actor.set_actor_location(ue.Vector(p.x, p.y, p.z+lift), False, True)
                shifted.append(round(actor.get_actor_location().z))
        elif isinstance(actor, ue.PointLight) and abs(p.x-5810) < .1 and abs(p.y+235) < .1:
            actor.set_actor_location(ue.Vector(p.x, p.y, p.z+lift), False, True)
    if shafts != 1 or not {2396, 2455, 3267}.issubset(shifted):
        raise RuntimeError(f"Incomplete belfry {shafts} {shifted}")
    ue.log(f"DC020 raised {len(shifted)} belfry pieces by {lift} cm including clapper and finial")


def display():
    lights = []
    backboards = []
    for actor in ACTORS.get_all_level_actors():
        p = actor.get_actor_location()
        if isinstance(actor, ue.PointLight):
            lamp = actor.get_component_by_class(ue.PointLightComponent)
            if abs(p.y-509) < .1 and 190 < p.x < 590:
                lamp.set_intensity(1020.)
                lights.append((round(p.x), round(p.y), round(p.z, 1), .93))
            elif abs(p.y-487) < .1 and abs(p.z-193) < .1:
                lamp.set_intensity(205.)
        elif abs(p.y-566.5) < .1 and abs(p.x-405) < .1 and abs(p.z-187.2) < .1:
            backboards.append(actor.get_component_by_class(ue.StaticMeshComponent))
    board, = backboards
    if board.get_material(0).get_name() != "Lacquer" or len(lights) != 3:
        raise RuntimeError("Unexpected GaslightClose shop")
    board.set_material(0, CabinetBack().build())
    return lights


def stage():
    isolate()
    belfry()
    frontage()
    road_surface(ACTORS, display())
    runpy.run_path(str(HERE.parent/"Life/life.py"))["stage_life"](ACTORS)
    runpy.run_path(str(HERE.parent/"Hero/hero.py"))["stage_hero"](ACTORS)
    if not EDITOR.save_current_level():
        raise RuntimeError("Failed to save WatchClose")
    ue.log("DC020 saved WatchClose")


stage()

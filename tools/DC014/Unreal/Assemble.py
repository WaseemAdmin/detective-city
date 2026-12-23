"""Run with Tools > Execute Python Script inside the disposable ClockMatch project."""
import json
import math
from pathlib import Path
import sys
import unreal as ue

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
try:
    from dc014_basis import basis, infer
finally:
    sys.path.pop(0)

ROOT = "/Game/DC014"
MAP = ROOT + "/WorkshopMap"
ASSETS = ROOT + "/Imported"
SOURCE = HERE.parent / "Scene"
LEVELS = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
LIB = ue.EditorAssetLibrary


def check_project():
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if project != HERE or not (project / "ClockMatch.uproject").is_file():
        raise RuntimeError("Open the disposable ClockMatch project before running this script.")
    dirty = ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    if dirty:
        raise RuntimeError("Save or close any modified maps first.")


def import_model():
    def meshes():
        paths = LIB.list_assets(ASSETS, recursive=True, include_folder=False)
        return [asset for path in paths if isinstance(asset := LIB.load_asset(path), ue.StaticMesh)]

    if LIB.does_directory_exist(ASSETS):
        raise RuntimeError("Existing imported content. Extract a fresh kit to avoid mixing export versions.")
    task = ue.AssetImportTask()
    for key, value in dict(filename=str(SOURCE / "Workshop.glb"), destination_path=ASSETS,
                           automated=True, replace_existing=False, save=True).items():
        task.set_editor_property(key, value)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    result = meshes()
    if not result:
        raise RuntimeError("No mesh imported. Check GLB Interchange support and use a fresh copy.")
    return result


def place_model(meshes, data):
    objects = [ACTORS.spawn_actor_from_object(mesh, ue.Vector(0, 0, 0), ue.Rotator()) for mesh in meshes]
    low, high = [math.inf]*3, [-math.inf]*3
    for actor in objects:
        center, extent = actor.get_actor_bounds(False)
        for i, axis in enumerate("xyz"):
            value, radius = getattr(center, axis), getattr(extent, axis)
            low[i] = min(low[i], value-radius)
            high[i] = max(high[i], value+radius)
    turn, scale = infer(data, low, high)
    for actor in objects:
        actor.set_actor_scale3d(ue.Vector(*([100.0/scale]*3)))
    ue.log(f"DC014 imported {len(objects)} meshes at {scale} units per metre, yaw steps {turn}")
    return turn


def orientation(direction, turn):
    x, y, z = basis(direction, turn)
    return ue.Rotator(pitch=math.degrees(math.atan2(z, math.hypot(x, y))),
                      yaw=math.degrees(math.atan2(y, x)), roll=0)


def add_lighting(lamps, turn):
    # Same positions and ranges, not photometrically calibrated. See Lighting.json.
    for lamp in lamps:
        sun = lamp["type"] == "Directional"
        kind = ue.DirectionalLight if sun else ue.PointLight
        origin = ue.Vector(*basis(lamp["position"], turn, 100))
        actor = ACTORS.spawn_actor_from_class(kind, origin, orientation(lamp["forward"], turn))
        light = actor.get_component_by_class(ue.LightComponent)
        light.set_mobility(ue.ComponentMobility.MOVABLE)
        color = lamp["color"]
        light.set_light_color(ue.LinearColor(color["r"], color["g"], color["b"], 1))
        if not sun:
            light.set_editor_property("attenuation_radius", lamp["range"] * 100)
            light.set_editor_property("intensity_units", ue.LightUnits.CANDELAS)
        light.set_intensity(lamp["intensity"] * (3.0 if sun else 22.0))
    # A weak second directional supplies fill in the empty test level.
    fill = ACTORS.spawn_actor_from_class(ue.DirectionalLight, ue.Vector(0, 0, 600),
                                         ue.Rotator(pitch=-64, yaw=50+90*turn, roll=0))
    light = fill.get_component_by_class(ue.LightComponent)
    light.set_mobility(ue.ComponentMobility.MOVABLE)
    light.set_editor_property("cast_shadows", False)
    light.set_light_color(ue.LinearColor(.63, .74, 1.0, 1.0))
    light.set_intensity(1.15)


def assemble():
    check_project()
    data = json.loads((SOURCE / "match.json").read_text(encoding="utf-8-sig"))
    if LIB.does_asset_exist(MAP):
        raise RuntimeError("Map already exists. Open it for capture or extract a fresh comparison copy.")
    meshes = import_model()
    # Create a separate level and save its actors only after orientation is verified.
    if not LEVELS.new_level(MAP):
        raise RuntimeError("Could not create dedicated comparison map.")
    turn = place_model(meshes, data)
    for shot in data["shots"]:
        pos = ue.Vector(*basis(shot["position"], turn, 100))
        rotation = orientation(shot["forward"], turn)
        camera = ACTORS.spawn_actor_from_class(ue.CameraActor, pos, rotation)
        camera.set_actor_label("Match_" + shot["name"])
        component = camera.get_component_by_class(ue.CameraComponent)
        component.set_field_of_view(shot["horizontal"])
        component.set_aspect_ratio(16.0/9.0)
    add_lighting(data["lights"], turn)
    if not LEVELS.save_current_level():
        raise RuntimeError("Could not save comparison map.")
    ue.log("DC014 ready. Wait for textures and shaders, then run CaptureNext.py.")


assemble()

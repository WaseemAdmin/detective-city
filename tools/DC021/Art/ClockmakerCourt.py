"""Editor integration for CityStudy, run by run_court.py on an unused destination."""
import json
from pathlib import Path
import runpy
import sys

import unreal as ue

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), *(str(HERE.parents[1]/f"DC0{n}/Art") for n in (19, 17, 16))]
from court_basis import (BASE, CONTENT, FRAMES, LEVEL, PARTS, PROJECT, ROAD, ROOT, SHOP,
                         checked_scans, digest, part_bounds, read, record)
from court_finishes import Palette, save
from court_wall import masonry
from finishes import LIB, import_one
from gaslight import lantern

ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
EDITOR = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def isolate():
    actual = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if actual != PROJECT.parent or not PROJECT.is_file() or digest(CONTENT/"WatchClose.umap") != BASE:
        raise RuntimeError("Only the verified CityStudy WatchClose can be copied")
    if LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(ROOT):
        raise FileExistsError("Court output already exists")
    if not EDITOR.new_level_from_template(LEVEL, "/Game/WatchClose"):
        raise RuntimeError("Cannot copy WatchClose")
    if EDITOR.get_current_level().get_path_name() != LEVEL+".ClockmakerCourt:PersistentLevel":
        raise RuntimeError("Unexpected active level")


def audit_view():
    actors = ACTORS.get_all_level_actors()
    start, = [a for a in actors if isinstance(a, ue.PlayerStart)]
    camera, = [a for a in actors if isinstance(a, ue.CameraActor) and a.get_auto_activate_player_index() == 0]
    p, r = camera.get_actor_location(), camera.get_actor_rotation()
    lens = camera.get_component_by_class(ue.CameraComponent)
    post = lens.get_editor_property("post_process_settings")
    measured = [p.x, p.y, p.z, r.pitch, r.yaw, r.roll, lens.get_editor_property("field_of_view")]
    if max(abs(x-y) for x, y in zip(measured, [-465,85,113,-1.5,0,0,84.34202])) > .001:
        raise RuntimeError(f"Unexpected hero lens {measured}")
    if start.get_actor_location().x > -9999:
        raise RuntimeError("Missing corrected rear start")
    world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    classes = ("ExponentialHeightFog", "SkyAtmosphere", "PostProcessVolume", "SkyLight")
    rig = {key: [a.get_actor_label() for a in actors if a.get_class().get_name() == key] for key in classes}
    rig.update(camera=camera.get_name(), pose_hfov=measured, start=str(start.get_actor_location()),
               game_mode=world.get_world_settings().get_editor_property("default_game_mode").get_name(),
               exposure=str(post.get_editor_property("auto_exposure_method")),
               bias=post.get_editor_property("auto_exposure_bias"))
    ue.log("DC021 rig "+json.dumps(rig))
    return rig


def place(name, palette):
    path = SHOP/(name+".glb")
    expected = part_bounds(path)
    mesh = import_one(path, ROOT+"/Shop/"+name, ue.StaticMesh)
    manager = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = manager.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        manager.set_nanite_settings(mesh, settings, True)
        save(mesh)
    actor = ACTORS.spawn_actor_from_object(mesh, ue.Vector(), ue.Rotator())
    actor.set_actor_label("Court "+name)
    for yaw in (0, 90):
        if yaw:
            actor.set_actor_rotation(ue.Rotator(yaw=yaw), False)
        c, e = actor.get_actor_bounds(False)
        bounds = [round(v, 3) for v in (c.x-e.x, c.y-e.y, c.z-e.z, c.x+e.x, c.y+e.y, c.z+e.z)]
        if max(abs(a-b) for a,b in zip(bounds, expected)) < 1:
            break
    else:
        raise RuntimeError(f"Misaligned {name} {bounds}")
    part = actor.get_component_by_class(ue.StaticMeshComponent)
    part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    part.set_cast_shadow(name == "Joinery")
    if name != "Joinery":
        part.set_editor_property("translucency_sort_priority", -1)
    slots = {}
    for i in range(part.get_num_materials()):
        key = mesh.get_material(i).get_name()
        mat = palette.fetch(key)
        part.set_material(i, mat)
        if part.get_material(i) != mat:
            raise RuntimeError(f"Missing material {name} {key}")
        slots[key] = i
    ue.log(f"DC021 Court {name} bounds {bounds} yaw {yaw} slots {slots}")
    return dict(actor=actor.get_actor_label(), mesh=mesh.get_path_name(), bounds=bounds, yaw=yaw, slots=slots)


def front_pane(palette):
    # This one inherited slot spans only the four panes at Y501.8, X170..640.
    matches = []
    for actor in ACTORS.get_all_level_actors():
        part = actor.get_component_by_class(ue.StaticMeshComponent)
        mesh = part.get_editor_property("static_mesh") if part else None
        if mesh and mesh.get_name() == "StairStreet":
            matches.extend((part, i) for i in range(part.get_num_materials())
                           if mesh.get_material(i).get_name() == "Slot_Glass_Display")
    (part, i), = matches
    if part.get_material(i).get_name() != "PolishedGlass":
        raise RuntimeError("Unexpected inherited glazing")
    part.set_material(i, palette.fetch("Glass_Window"))
    stone, = [j for j in range(part.get_num_materials())
              if part.get_editor_property("static_mesh").get_material(j).get_name() == "Slot_Ashlar"]
    wall = masonry(part, stone)
    ue.log("DC021 wall "+json.dumps(wall))
    return dict(mesh="StairStreet", slot=i, material=part.get_material(i).get_path_name()), wall


def illuminate(xyz):
    flame = lantern(ACTORS, tuple(xyz), 192, 154, 2440, .48)
    flame.set_source_radius(4.)
    flame.set_volumetric_scattering_intensity(.17)
    flame.get_owner().set_actor_label("Court mantle")
    # Broad outgoing light from the display. Keep the grazing warm strip on the footway.
    spill = ACTORS.spawn_actor_from_class(ue.RectLight, ue.Vector(386, 486, 183),
                                          ue.Rotator(pitch=-22, yaw=-90))
    spill.set_actor_label("Court window spill")
    light = spill.get_component_by_class(ue.RectLightComponent)
    light.set_mobility(ue.ComponentMobility.MOVABLE)
    light.set_editor_property("intensity_units", ue.LightUnits.CANDELAS)
    light.set_editor_property("attenuation_radius", 285.)
    light.set_editor_property("use_temperature", True)
    light.set_temperature(2830.)
    light.set_source_width(235.)
    light.set_source_height(92.)
    light.set_editor_property("cast_shadows", False)
    light.set_editor_property("specular_scale", .48)
    light.set_volumetric_scattering_intensity(.16)
    light.set_intensity(1720.)
    ue.log(f"DC021 mantle 192 cd at {xyz}, 1720 cd rectangular window spill")


def stage():
    scans = checked_scans()
    shop = read(SHOP/"shop.json")
    isolate()
    evidence = {"rig": audit_view(), "shop": shop}
    road = runpy.run_path(str(ROAD))["apply_court"](ACTORS, scans)
    ue.log("DC021 surface "+json.dumps(road))
    evidence["surface"] = road
    timber = scans["timber"]
    palette = Palette(timber)
    evidence["parts"] = {name: place(name, palette) for name in PARTS}
    evidence["window"], evidence["wall"] = front_pane(palette)
    evidence["timber"] = dict(id=timber["id"], tile_m=timber["tile_m"], normal_y=timber["normal_y"],
                              textures={k: t.get_path_name() for k,t in palette.textures.items()})
    ue.log("DC021 timber "+json.dumps(evidence["timber"]))
    illuminate(shop["lantern_cm"])
    if not EDITOR.save_current_level():
        raise RuntimeError("ClockmakerCourt save failed")
    record(FRAMES/"Applied.json", evidence)
    ue.log("DC021 saved ClockmakerCourt")


stage()

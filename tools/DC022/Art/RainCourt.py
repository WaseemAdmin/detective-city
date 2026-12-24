"""One editor pass. Never open the earlier levels for editing or save global changes."""
import json
from pathlib import Path
import runpy
import sys

import unreal as ue

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rain_basis import (APPLIED, BASE, CONTENT, LEVEL, MODULES, PROJECT, ROOT,
                        digest, module, record)

ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
EDITOR = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def active():
    if EDITOR.get_current_level().get_path_name() != LEVEL+".RainCourt:PersistentLevel":
        raise RuntimeError("Not in RainCourt")


def isolate():
    actual = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if actual != PROJECT.parent or not PROJECT.is_file() or digest(CONTENT/"ClockmakerCourt.umap") != BASE:
        raise RuntimeError("Requires the verified CityStudy ClockmakerCourt")
    lib = ue.EditorAssetLibrary
    if lib.does_asset_exist(LEVEL) or lib.does_directory_exist(ROOT):
        raise FileExistsError("RainCourt destination exists")
    if not EDITOR.new_level_from_template(LEVEL, "/Game/ClockmakerCourt"):
        raise RuntimeError("Template copy failed")
    active()


def signature():
    actors = ACTORS.get_all_level_actors()
    start, = [a for a in actors if isinstance(a, ue.PlayerStart)]
    camera, = [a for a in actors if isinstance(a, ue.CameraActor) and a.get_auto_activate_player_index() == 0]
    p, r = camera.get_actor_location(), camera.get_actor_rotation()
    lens = camera.get_component_by_class(ue.CameraComponent)
    post = lens.get_editor_property("post_process_settings")
    measured = [p.x, p.y, p.z, r.pitch, r.yaw, r.roll, lens.get_editor_property("field_of_view")]
    if max(abs(x-y) for x,y in zip(measured, [-465,85,113,-1.5,0,0,84.34202])) > .001:
        raise RuntimeError(f"Unexpected hero camera {measured}")
    v = start.get_actor_location()
    if (v.x, v.y, v.z) != (-10000., 0., 10000.):
        raise RuntimeError("Missing corrected rear start")
    world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    return dict(camera=camera.get_name(), pose_hfov=measured, start=[v.x,v.y,v.z],
                game_mode=world.get_world_settings().get_editor_property("default_game_mode").get_name(),
                exposure=str(post.get_editor_property("auto_exposure_method")),
                bias=post.get_editor_property("auto_exposure_bias"))


def visible(actor, part):
    return not actor.get_editor_property("hidden") and part.is_visible() and not part.get_editor_property("hidden_in_game")


def inspect_rain():
    legacy = exposed = 0
    systems = {}
    for actor in ACTORS.get_all_level_actors():
        if actor.get_actor_label().startswith("UpperClose_Rain_"):
            legacy += 1
            component = actor.get_component_by_class(ue.StaticMeshComponent)
            exposed += int(visible(actor, component))
        for component in actor.get_components_by_class(ue.NiagaraComponent):
            asset = component.get_asset()
            if asset:
                systems.setdefault(asset.get_path_name(), []).append(
                    dict(actor=actor.get_name(), component=component.get_name(), visible=visible(actor, component)))
    summary = dict(legacy=legacy, exposed=exposed, systems=systems)
    ue.log(f"DC022 legacy remaining {legacy}, visible {exposed}, Niagara "
           +str({k:len(v) for k,v in systems.items()}))
    return summary


def stage():
    isolate()
    evidence = dict(rig=signature(), before=inspect_rain())
    ue.log("DC022 rig "+json.dumps(evidence["rig"]))
    for group in MODULES:
        active()
        entry = module(group)
        result = runpy.run_path(str(entry))["stage_"+group.lower()](ACTORS)
        if not isinstance(result, dict):
            raise RuntimeError(f"No {group} evidence")
        evidence[group] = result
        ue.log("DC022 "+group+" "+json.dumps(result, sort_keys=True))
    active()
    if signature() != evidence["rig"]:
        raise RuntimeError("Launch camera or start changed")
    current = evidence["after"] = inspect_rain()
    if current["exposed"] or not current["systems"]:
        raise RuntimeError("Expected Niagara rain and no exposed legacy paths")
    if not EDITOR.save_current_level():
        raise RuntimeError("RainCourt save failed")
    record(APPLIED, evidence)
    ue.log("DC022 saved RainCourt")


stage()

"""Save and reopen a material-only child of the reviewed DC032 map."""
import json
from pathlib import Path
import runpy
import sys
import unreal as u

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ASSETS, FINAL, OUT, STAGE, V1, V1_SHA, WORKSHOP, digest, write
from finishes import floor, limewash
import audit32 as audit
from activity32 import sequence_track
from stage32 import static, palette, slot_names
from paths32 import TOOLS as PROJECT_TOOLS

LIB = u.EditorAssetLibrary
OAK = "/Game/ClockmakerCourtAssets/Finishes/Wood_Oak.Wood_Oak"
PINE = ("PineHeart", "PineSap", "PineKnot", "PineWax")
survey_lights = runpy.run_path(str(PROJECT_TOOLS / "DC029/Art/survey29.py"))["inspect"]


def rebind_activity(source):
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    tools = u.AssetToolsHelpers.get_asset_tools()
    for role, record in source.items():
        player = audit.one("DC031 Activity " + role)
        actor, = [a for a in audit.actors() if a.actor_has_tag("DC031." + role)]
        component, = actor.get_components_by_class(u.SkeletalMeshComponent)
        inherited = player.get_sequence()
        old_binding, old_section = sequence_track(inherited)
        if list(inherited.locate_bound_objects(old_binding, world)) == [component]:
            continue
        if audit.path(inherited) != record["sequence"]:
            raise RuntimeError(f"Unexpected {role} source sequence")
        seq = tools.create_asset(inherited.get_name(), ASSETS + "/Activity", u.LevelSequence,
                                 u.LevelSequenceFactoryNew())
        if not seq:
            raise RuntimeError(f"Cannot create the corrected map binding for {role}")
        seq.set_display_rate(inherited.get_display_rate())
        seq.set_tick_resolution(inherited.get_tick_resolution())
        seq.set_playback_start(inherited.get_playback_start())
        seq.set_playback_end(inherited.get_playback_end())
        binding = seq.add_possessable(component)
        section = binding.add_track(u.MovieSceneSkeletalAnimationTrack).add_section()
        section.set_range(old_section.get_start_frame(), old_section.get_end_frame())
        section.set_editor_property("params", old_section.get_editor_property("params"))
        if list(seq.locate_bound_objects(binding, world)) != [component] or not LIB.save_loaded_asset(seq, False):
            raise RuntimeError(f"Cannot save the corrected map binding for {role}")
        player.modify()
        player.set_sequence(seq)


def apply(label, updates):
    a = audit.one(label)
    c = static(a)
    indices = slot_names(c.get_editor_property("static_mesh"))
    if not set(updates) <= set(indices) or any(m is None for m in updates.values()):
        raise RuntimeError(f"Unexpected surface slots in {label}")
    c.modify()
    for name, material in updates.items():
        c.set_material(indices.index(name), material)
    return {n:audit.path(m) for n,m in palette(c).items()}


def light_state():
    names = ("Light", "Fog", "Atmosphere", "PostProcess", "Camera")
    return {key:row for key,row in survey_lights().items() if any(n in row["kind"] for n in names)}


def compare(before, before_lights, target, source_activity):
    saved = audit.survey()
    rows = saved["actors"]
    if rows.keys() != before["actors"].keys() or saved["solids"] != before["solids"] or light_state() != before_lights:
        raise RuntimeError("The material correction changed actors, lights or collision")
    changed = {}
    for name, actor in rows.items():
        original = before["actors"][name]
        label = actor["label"]
        if actor != original:
            if label not in target or any(v != original[k] for k, v in actor.items() if k != "components"):
                raise RuntimeError(f"Unexpected actor delta {label}")
            for a, b in zip(original["components"], actor["components"], strict=True):
                if any(v != a[k] for k, v in b.items() if k != "materials"):
                    raise RuntimeError(f"Changed mesh or component state {label}")
            changed[label] = {n:audit.path(m) for n,m in palette(static(audit.one(label))).items()}
    if changed != target:
        raise RuntimeError(f"Incorrect persisted bindings {changed}")
    activity = audit.verify_activity()
    for role, original in source_activity.items():
        if any(value != activity[role][key] for key, value in original.items() if key != "sequence"):
            raise RuntimeError(f"Activity changed for {role}")
    return dict(level=FINAL, source=WORKSHOP, solids=saved["solids"], actor_count=len(rows),
                verified_lighting_atmosphere_and_cameras=len(before_lights), changes=changed, activity=activity,
                rain=audit.verify_rain(), unchanged_clues=["Sutherland MuirWatch","Sutherland Lens"])


def main():
    if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve() != STAGE or digest(V1) != V1_SHA:
        raise RuntimeError("Wrong project or v1 revision")
    if LIB.does_asset_exist(FINAL) or LIB.does_directory_exist(ASSETS) or not audit.ED.load_level(WORKSHOP):
        raise RuntimeError("Expected the frozen workshop and a fresh destination")
    before = audit.survey()
    previous = json.loads((OUT / "Workshop.json").read_bytes())
    if previous["solids"] != before["solids"]:
        raise RuntimeError("Unexpected v1 blocker state")
    source_activity = audit.verify_activity()
    before_lights = light_state()
    original = LIB.load_asset(OAK)
    if not original:
        raise RuntimeError("Missing proven oak interface")
    if not audit.ED.new_level_from_template(FINAL, WORKSHOP):
        raise RuntimeError("Material correction level copy failed")
    if not audit.ED.get_current_level().get_path_name().startswith(FINAL + "."):
        raise RuntimeError("Wrong active level")
    rebind_activity(source_activity)
    boards = floor()
    target = {
        "Sutherland Shop": apply("Sutherland Shop", {"Lime":limewash()}),
        "Sutherland Repair": apply("Sutherland Repair", {"Wood_Oak":original}),
        "DC032 WorkshopBoards": apply("DC032 WorkshopBoards", dict.fromkeys(PINE, boards)),
    }
    if not audit.ED.save_current_level() or not audit.ED.load_level(WORKSHOP) or not audit.ED.load_level(FINAL):
        raise RuntimeError("Material correction did not save and reopen")
    write("WorkshopFinish.json", compare(before, before_lights, target, source_activity))
    u.log("DC032 finish reopened " + FINAL)


if __name__ == "__main__":
    main()

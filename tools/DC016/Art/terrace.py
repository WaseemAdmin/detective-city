"""Finish the downhill repeat and the 31 m upper road after assembly."""
from pathlib import Path
import sys

import unreal as ue

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from block import ROOT
from finishes import DEST, LIB, Finish


def cobbles():
    maps = {}
    for channel in ("color", "normal", "arm"):
        folder = DEST + "/Scans/cobble_" + channel
        path, = LIB.list_assets(folder, recursive=True, include_folder=False)
        maps[channel] = LIB.load_asset(path)
    return Finish("CrossStreet").surface((maps, 2.4), None, (.56, .57, .60), .18, .38, .32)


def refine():
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    if levels.get_current_level().get_path_name() != "/Game/OldTown.OldTown:PersistentLevel":
        raise RuntimeError("Only OldTown may be finished")
    hidden = Finish("RemoveStandIn").hidden()
    street = cobbles()
    replaced, paving = set(), 0
    for actor in actors.get_all_level_actors():
        component = actor.get_component_by_class(ue.StaticMeshComponent)
        if not component:
            continue
        label = actor.get_actor_label()
        if label.startswith("UpperClose_") and label.endswith("_cobble"):
            component.set_material(0, street)
            paving += 1
        # Only the repeated block at -30 m uses the hidden actor slots.
        if abs(actor.get_actor_location().x + 3000) > .1:
            continue
        for i in range(component.get_num_materials()):
            material = component.get_material(i)
            if material and material.get_name() in ("Daniel_Skin", "Daniel_Coat"):
                replaced.add(material.get_name())
                component.set_material(i, hidden)
    if len(replaced) != 2 or paving != 3:
        raise RuntimeError(f"Unexpected downhill slots {replaced} or uphill slab count {paving}")
    ue.log("OldTown removed repeated Daniel and reprojected three street slabs")


if __name__ == "__main__":
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    editor = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    if project != ROOT / "Unreal" or not editor.load_level("/Game/OldTown"):
        raise RuntimeError("Expected the existing DC016 map")
    refine()
    if not editor.save_current_level():
        raise RuntimeError("Cannot save OldTown")
    ue.log("DC016 saved OldTown")

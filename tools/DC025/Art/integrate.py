"""UE 5.9. Only a fresh SutherlandPassage copy may be saved by this script."""
from pathlib import Path
import json
import sys
import unreal as ue

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE),str(TOOLS/"DC024/Art"),str(TOOLS/"DC016/Art")]
from isolate import STAGE, ROOT, REPORT, sha, verify
from finishes import LIB, import_one
from passage import ACTORS, prepare
from weather import finish_street, DEST

LEVEL="/Game/SutherlandPassage"
EDITOR=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
MODE="/Script/MuirPreview.MuirMode"
MODELS=ROOT/"Fitted"
PREVIOUS={"PassageStreet":"StairStreet","PassageVerge":"HeroFront","PassageMarket":"RainTeam","JoinedRoom":"Shop"}


def begin():
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()!=STAGE:
        raise ValueError("Unexpected project")
    verify()
    mode=ue.load_class(None,MODE)
    if not mode or LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(DEST):
        raise RuntimeError("Need built mode and a fresh destination")
    if not EDITOR.new_level_from_template(LEVEL,"/Game/MuirWorkshop"):
        raise RuntimeError("Cannot copy verified workshop")
    if not EDITOR.get_current_level().get_path_name().startswith(LEVEL+"."):
        raise RuntimeError("Wrong level")
    world=ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode",mode)


def components():
    found={}
    for actor in ACTORS.get_all_level_actors():
        if not isinstance(actor,ue.StaticMeshActor):
            continue
        part=actor.get_component_by_class(ue.StaticMeshComponent)
        obj=part.get_editor_property("static_mesh")
        if obj and obj.get_name() in [*PREVIOUS.values(),"RainSetts"]:
            key=obj.get_name()
            if key in found:
                raise RuntimeError("Repeated "+key)
            found[key]=part
    ue.log("DC025 original "+str(list(found)))
    if len(found)!=5:
        raise RuntimeError("Missing selected pieces")
    return found


def replace(part,key,metadata,road):
    path=MODELS/(key+".glb")
    if sha(path)!=metadata["sha"]:
        raise ValueError(key)
    old=part.get_editor_property("static_mesh")
    palette={old.get_material(i).get_name():part.get_material(i) for i in range(part.get_num_materials())}
    if key=="PassageStreet":
        finish_street(road,palette)
    obj=import_one(path,DEST+"/"+key,ue.StaticMesh)
    manager=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings=manager.get_nanite_settings(obj)
    if settings.enabled:
        settings.enabled=False
        manager.set_nanite_settings(obj,settings,True)
        if not LIB.save_loaded_asset(obj,False):
            raise RuntimeError("Cannot persist fine geometry")
    part.modify()
    part.set_static_mesh(obj)
    part.set_editor_property("override_materials",[])
    bindings={}
    for i in range(part.get_num_materials()):
        name=obj.get_material(i).get_name()
        part.set_material(i,palette[name])
        bindings[name]=part.get_material(i).get_name()
    a=part.get_owner()
    p=a.get_actor_location()
    ue.log(f"DC025 {key} {len(bindings)} materials {p} yaw {a.get_actor_rotation().yaw}")
    return dict(actor=a.get_actor_label(),xyz=[p.x,p.y,p.z],slots=bindings)


def main():
    begin()
    found=components()
    report=prepare()
    ue.log(f"DC025 solids {len(report['solids'])} removed {len(report['removed'])} distant {report['cross_street']}")
    sources=json.loads((MODELS/"sources.json").read_bytes())
    for name,key in PREVIOUS.items():
        report[name]=replace(found[key],name,sources[name],found["RainSetts"])
    if not EDITOR.save_current_level():
        raise RuntimeError("Passage save failed")
    verify()
    with (REPORT/"Map.json").open("x") as f:
        json.dump(report,f,indent=2)
    ue.log(f"DC025 saved {LEVEL}")


main()

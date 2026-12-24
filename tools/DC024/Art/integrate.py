"""UE 5.9 editor entry for the private, playable DC024 level."""
from pathlib import Path
import json
import sys
import unreal as ue

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"DC016/Art")]
from isolate import STAGE, ROOT, REPORT, sha, verify
from surfaces import ASSETS, LIB, finishes, import_one
from layout import ACTORS, SOLIDS, barriers, lighting, outside_rain

LEVEL="/Game/MuirWorkshop"
EDITOR=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
MODE="/Script/MuirPreview.MuirMode"
MODELS=ROOT/"Models"


def start():
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()!=STAGE:
        raise ValueError("Unexpected project")
    verify()
    mode=ue.load_class(None,MODE)
    if not mode or LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(ASSETS):
        raise RuntimeError("Need built mode and a fresh destination")
    if not EDITOR.new_level_from_template(LEVEL,"/Game/DanielStreetFit"):
        raise RuntimeError("Cannot copy verified street")
    if not EDITOR.get_current_level().get_path_name().startswith(LEVEL+"."):
        raise RuntimeError("Wrong level")
    world=ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode",mode)
    scene=ACTORS.get_all_level_actors()
    static,=[a for a in scene if a.get_actor_label()=="Daniel 1890"]
    cam,=[a for a in scene if isinstance(a,ue.CameraActor) and a.get_auto_activate_player_index()==0]
    if not ACTORS.destroy_actor(static) or not ACTORS.destroy_actor(cam):
        raise RuntimeError("Cannot remove static preview actors")


def place(name,details,palette):
    file=MODELS/(name+".glb")
    if sha(file)!=details["sha"]:
        raise ValueError(name)
    mesh=import_one(file,ASSETS+"/"+name,ue.StaticMesh)
    manager=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings=manager.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled=False
        manager.set_nanite_settings(mesh,settings,True)
        if not LIB.save_loaded_asset(mesh,False):
            raise RuntimeError("Cannot persist fine geometry")
    a=ACTORS.spawn_actor_from_object(mesh,ue.Vector(),ue.Rotator())
    a.set_actor_label("Sutherland "+name)
    part=a.get_component_by_class(ue.StaticMeshComponent)
    part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    for yaw in (0,90,-90,180):
        a.set_actor_rotation(ue.Rotator(yaw=yaw),False)
        p,r=a.get_actor_bounds(False)
        measured=[p.x-r.x,p.y-r.y,p.z-r.z,p.x+r.x,p.y+r.y,p.z+r.z]
        if max(abs(x-y) for x,y in zip(measured,details["bounds"]))<1:
            break
    else:
        raise ValueError(f"{name} has unexpected bounds {measured}")
    # Rear-facing regulators share the reversed wall origin. Leave the lens beside the lid.
    pos=ue.Vector(2.15 if name=="Lens" else 0,2500 if name=="Regulators" else 3000,0)
    a.set_actor_location(pos,False,True)
    bound={}
    for i in range(part.get_num_materials()):
        key=mesh.get_material(i).get_name()
        if key in palette:
            part.set_material(i,palette[key])
        elif name in ("Shop","Repair","Regulators"):
            raise ValueError("Unknown slot "+key)
        elif key.endswith(("_glass","_lense")):
            part.set_material(i,palette["Glass_Clear"])
        bound[key]=part.get_material(i).get_path_name()
    ue.log(f"DC024 {name} yaw {yaw} slots {list(bound)}")
    return dict(yaw=yaw,local=measured,materials=bound)


def main():
    start()
    palette=finishes()
    models=json.loads((MODELS/"sources.json").read_bytes())
    report={k:place(k,v,palette) for k,v in models.items()}
    barriers()
    lighting()
    outside_rain()
    if not EDITOR.save_current_level():
        raise RuntimeError("Workshop save failed")
    verify()
    with (REPORT/"Map.json").open("x") as f:
        json.dump(dict(parts=report,mode=MODE,solids=SOLIDS),f,indent=2)
    ue.log(f"DC024 saved {LEVEL} with {len(SOLIDS)} solids")


main()

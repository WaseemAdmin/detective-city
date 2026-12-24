"""UE 5.9 editor entry. Only the private DC026 map is saved."""
import json
import sys
from pathlib import Path
import unreal as ue

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"DC024/Art"),str(HERE.parents[1]/"DC016/Art")]
from private_stage import REPORT,ROOT,BASE,STAGE,sha
from surveys import DEST,materials,save,LIB,import_one
from dusk import ACTORS,weather

LEVEL="/Game/DuskSutherlandPassage"
EDITOR=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
MESH=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
MODELS=ROOT/"Models"
REPLACE=dict(Market="PassageMarket",Landing="PassageStreet",ScoredSetts="RainSetts")


def begin():
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()!=STAGE:
        raise ValueError("Wrong project")
    if LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(DEST):
        raise FileExistsError("Fresh destination required")
    if not EDITOR.new_level_from_template(LEVEL,"/Game/SutherlandPassage"):
        raise RuntimeError("Cannot instantiate passage")
    if not EDITOR.get_current_level().get_path_name().startswith(LEVEL+"."):
        raise RuntimeError("Wrong map")


def inventory():
    parts={}
    blocks=[]
    for a in ACTORS.get_all_level_actors():
        if not isinstance(a,ue.StaticMeshActor):
            continue
        if a.actor_has_tag("MuirBlock"):
            p=a.get_actor_location()
            s=a.get_actor_scale3d()
            blocks.append([a.get_actor_label().removeprefix("Muir collision "),p.x,p.y,p.z,
                           round(s.x*100,3),round(s.y*100,3),round(s.z*100,3)])
        c=a.get_component_by_class(ue.StaticMeshComponent)
        obj=c.get_editor_property("static_mesh")
        if obj and obj.get_name() in REPLACE.values():
            parts[obj.get_name()]=c
    ref=json.loads((BASE.parent/"Evidence/Map.json").read_bytes())["solids"]
    key=lambda row:tuple(round(v,2) for v in row[1:])
    if sorted(map(key,ref))!=sorted(map(key,blocks)) or len(parts)!=3:
        raise ValueError(f"Geometry mismatch {len(blocks)} {list(parts)}")
    return parts,blocks


def install(name,details,parts,library):
    path=MODELS/(name+".glb")
    if sha(path)!=details["sha"]:
        raise ValueError(name)
    mesh=import_one(path,DEST+"/"+name,ue.StaticMesh)
    # Keep masked/translucent pasted street slots in the established raster path.
    flag=name in {"LanternLane","CloseSteps","Leader"}
    options=MESH.get_nanite_settings(mesh)
    if options.enabled!=flag:
        options.enabled=flag
        MESH.set_nanite_settings(mesh,options,True)
        save(mesh)
    if name in REPLACE:
        part=parts[REPLACE[name]]
        old=part.get_editor_property("static_mesh")
        library={old.get_material(i).get_name():part.get_material(i) for i in range(part.get_num_materials())}
        part.modify()
        part.set_static_mesh(mesh)
        part.set_editor_property("override_materials",[])
    else:
        actor=ACTORS.spawn_actor_from_object(mesh,ue.Vector(),ue.Rotator(yaw=90))
        actor.set_actor_label("Dusk "+name)
        part=actor.get_component_by_class(ue.StaticMeshComponent)
        part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        if name=="Runoff":
            part.set_cast_shadow(False)
    bindings={}
    for i in range(part.get_num_materials()):
        key=mesh.get_material(i).get_name()
        part.set_material(i,library[key])
        bindings[key]=part.get_material(i).get_name()
    if name=="Landing":
        for key in ("Slot_Daniel_Coat","Slot_Daniel_Skin"):
            if bindings.get(key)!="RemoveStandIn":
                raise ValueError(key)
    ue.log(f"DC026 {name} slots {len(bindings)} Nanite {flag}")
    return dict(mesh=mesh.get_path_name(),nanite=MESH.get_nanite_settings(mesh).enabled,materials=bindings)


def main():
    begin()
    parts,blocks=inventory()
    log=dict(solids=blocks,scans={},level=LEVEL)
    log.update(weather())
    ue.log(f"DC026 removed {log['removed']} end and belfry pieces, kept {len(blocks)} blockers")
    palette=materials(log["scans"])
    models=json.loads((MODELS/"sources.json").read_bytes())
    for name,item in models.items():
        log[name]=install(name,item,parts,palette)
    if not EDITOR.save_current_level():
        raise RuntimeError("Save failed")
    with (REPORT/"Map.json").open("x") as f:
        json.dump(log,f,indent=2)
    ue.log("DC026 saved "+LEVEL)


main()

"""Transform-only recovery. Bind the identical two material slots on a fresh map copy."""
from pathlib import Path
import sys
import json
import unreal as ue

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"DC016/Art")]
from private_stage import STAGE,REPORT,ROOT,sha
from finishes import import_one,LIB

LEVEL="/Game/ClockSutherlandPassage"
DEST="/Game/AlignedBedding"
MODELS=ROOT/"Models/Packed"
EDITOR=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
ACTORS=ue.get_editor_subsystem(ue.EditorActorSubsystem)
MESH=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)


def main():
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()!=STAGE:
        raise ValueError("Wrong stage")
    meta=json.loads((MODELS/"alignment.json").read_bytes())
    path=MODELS/"AlignedBed.glb"
    if sha(path)!=meta["aligned"] or not sha(path).startswith("f4d4e9c4c69d"):
        raise ValueError("Wrong export")
    lo,hi=meta["bounds_cm"]["PackedJoint"]
    if lo[:2]!=[-500,-300] or hi[:2]!=[1000,300]:
        raise ValueError("Curb bounds")
    if LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(DEST):
        raise FileExistsError("Fresh destination required")
    if not EDITOR.new_level_from_template(LEVEL,"/Game/SettsSutherlandPassage"):
        raise RuntimeError("Copy failed")
    log=json.loads((REPORT/"FinalMap.json").read_bytes())
    parts=[]
    solids=[]
    for a in ACTORS.get_all_level_actors():
        if isinstance(a,ue.StaticMeshActor):
            c=a.get_component_by_class(ue.StaticMeshComponent)
            obj=c.get_editor_property("static_mesh")
            if obj and obj.get_path_name()==log["StoneBed"]["mesh"]:
                parts.append(c)
            if a.actor_has_tag("MuirBlock"):
                p=a.get_actor_location()
                s=a.get_actor_scale3d()
                solids.append([a.get_actor_label().removeprefix("Muir collision "),p.x,p.y,p.z,
                               round(s.x*100,3),round(s.y*100,3),round(s.z*100,3)])
    if sorted(solids)!=sorted(log["solids"]):
        raise ValueError("Blocker drift")
    part,=parts
    actor=part.get_owner()
    ue.log(f"DC026 before {actor.get_actor_location()} {actor.get_actor_rotation()} {actor.get_actor_scale3d()}")
    old=part.get_editor_property("static_mesh")
    palette={old.get_material(i).get_name():part.get_material(i) for i in range(part.get_num_materials())}
    obj=import_one(path,DEST,ue.StaticMesh)
    opts=MESH.get_nanite_settings(obj)
    if opts.enabled:
        opts.enabled=False
        MESH.set_nanite_settings(obj,opts,True)
        if not LIB.save_loaded_asset(obj,False):
            raise ValueError(obj)
    part.modify()
    part.set_static_mesh(obj)
    part.set_editor_property("override_materials",[])
    bindings={}
    for i in range(part.get_num_materials()):
        key=obj.get_material(i).get_name()
        part.set_material(i,palette[key])
        bindings[key]=part.get_material(i).get_name()
    centre,extent=actor.get_actor_bounds(False)
    ue.log(f"DC026 aligned UE bounds {centre} +/- {extent}")
    if max(abs(centre.x-250),abs(centre.y),abs(extent.x-750),abs(extent.y-300))>.1:
        raise ValueError("Imported actor outside survey")
    if bindings!=log["StoneBed"]["materials"]:
        raise ValueError("Material drift")
    log["StoneBed"].update(mesh=obj.get_path_name(),alignment=meta)
    log.update(level=LEVEL,solids=solids)
    if not EDITOR.get_current_level().get_path_name().startswith(LEVEL+".") or not EDITOR.save_current_level():
        raise RuntimeError("Save failed")
    with (REPORT/"AlignedMap.json").open("x") as f:
        json.dump(log,f,indent=2)
    ue.log("DC026 saved "+LEVEL)


main()

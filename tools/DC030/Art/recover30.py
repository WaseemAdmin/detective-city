"""Audit existing slots and repair incomplete bindings on the staged mesh."""
import sys
import json
from pathlib import Path
from math import dist
import unreal as u

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from integrate30 import verify_studio,ASSET,ACT,ED,LIB,SKEL,OUT,BP,STUDIO,ROOT,check_stage,actor_in_level


def asset_path(obj):
    return obj.get_path_name() if obj else None


def slots(mesh):
    return {str(s.get_editor_property("material_slot_name")):asset_path(s.get_editor_property("material_interface"))
            for s in mesh.get_editor_property("materials")}


def component():
    actor=actor_in_level(BP)
    c,=[p for p in actor.get_components_by_class(u.SkeletalMeshComponent) if p.get_name()=="SkeletalMesh"]
    return c


def record_views():
    views=[]
    for a in ACT.get_all_level_actors():
        if isinstance(a,u.CameraActor):
            p,r=a.get_actor_location(),a.get_actor_rotation()
            c=a.get_component_by_class(u.CameraComponent)
            views.append(dict(name=a.get_name(),label=a.get_actor_label(),p=[p.x,p.y,p.z],
                              r=[r.pitch,r.yaw,r.roll],fov=c.field_of_view))
    if len(views)!=4:
        raise ValueError("Studio cameras")
    return views


def repair(mesh,expected):
    entries=list(mesh.get_editor_property("materials"))
    found=slots(mesh)
    if found.keys()!=expected.keys():
        raise ValueError(found)
    if found==expected:
        return
    mesh.modify()
    for entry in entries:
        name=str(entry.get_editor_property("material_slot_name"))
        mat=u.load_asset(expected[name])
        if not mat:
            raise ValueError(name)
        entry.set_editor_property("material_interface",mat)
    mesh.set_editor_property("materials",entries)
    if slots(mesh)!=expected or not LIB.save_loaded_asset(mesh,False):
        raise RuntimeError("Save material bindings")


def main():
    check_stage()
    if not ED.load_level(STUDIO):
        raise RuntimeError(STUDIO)
    c=component()
    mesh=c.get_skeletal_mesh_asset()
    if mesh.get_path_name()!=ASSET+".DanielWardrobe":
        raise RuntimeError(mesh.get_path_name())
    fit=json.loads((OUT/"Fit.json").read_bytes())
    original=slots(mesh)
    overrides=[asset_path(m) for m in c.get_editor_property("override_materials")]
    u.log(f"DC030 stored slots {original}, component overrides {overrides}")
    if any(overrides):
        raise RuntimeError("Unexpected wardrobe overrides")
    expected={n:ASSET.rsplit("/",1)[0]+f"/M_{n}.M_{n}" for n in fit["slots"]}
    repair(mesh,expected)
    base=json.loads((OUT/"Baseline.json").read_bytes())
    names=json.loads((ROOT.parent/"DC023/Stage/Handoff/bindings.json").read_bytes())["body_landmarks"]
    deltas={}
    for name,p in names.items():
        t=SKEL.get_reference_pose_bone_transform(mesh,name,True).translation
        deltas[name]=dist((t.x,t.y,t.z),p)
    if max(deltas.values())>.02:
        raise ValueError(deltas)
    views=record_views()
    if not ED.load_level("/Engine/Maps/Entry"):
        raise RuntimeError("Unload studio")
    c=None
    verify_studio(mesh,base,views,deltas)
    if slots(mesh)!=expected or any(asset_path(m) is None for m in component().get_materials()):
        raise RuntimeError("Unbound reopened slots")
    u.log("DC030 all 13 wardrobe slots resolved after reopen")

if __name__=="__main__":
    main()

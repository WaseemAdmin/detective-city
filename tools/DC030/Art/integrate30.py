"""Import the fitted mesh and reopen the new isolated comparison studio."""
from pathlib import Path
import json
from math import dist
import sys
import unreal as u

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE),str(TOOLS/"DC023/Character")]
from audit30 import ACT,ED,LIB,SKEL,actor_report,actor_in_level,check_stage
from paths30 import ROOT,STAGE,OUT,NAMESPACE,TEMPLATE,FIT,BP,STUDIO,digest,write
from surfaces30 import make
import wardrobe_import

ASSET=NAMESPACE+"/Wardrobe/DanielWardrobe"

def outfit(contract,old):
    skeleton=u.load_asset(old["skeleton"])
    wardrobe_import.FBX=OUT/"DanielWardrobe.fbx"
    wardrobe_import.ROOT=ASSET.rsplit("/",1)[0]
    if digest(wardrobe_import.FBX)!=contract["fbx_sha"]:
        raise ValueError("Unverified wardrobe")
    mesh=wardrobe_import.import_mesh(skeleton)
    if mesh.get_path_name()!=ASSET+".DanielWardrobe":
        raise RuntimeError(mesh.get_path_name())
    model=json.loads((ROOT.parent/"DC023/Stage/Handoff/bindings.json").read_bytes())
    deltas={}
    for n,p in model["body_landmarks"].items():
        t=SKEL.get_reference_pose_bone_transform(mesh,n,True).translation
        deltas[n]=dist((t.x,t.y,t.z),p)
    if max(deltas.values())>.02:
        raise ValueError(deltas)
    slots=list(mesh.get_editor_property("materials"))
    names=[str(s.get_editor_property("material_slot_name")) for s in slots]
    if len(names)!=13 or set(names)!=set(contract["surfaces"]):
        raise ValueError(names)
    for slot,name in zip(slots,names,strict=True):
        slot.set_editor_property("material_interface",make(name,contract["surfaces"][name]))
    mesh.modify()
    mesh.set_editor_property("materials",slots)
    if not LIB.save_loaded_asset(mesh,False):
        raise RuntimeError("Save mesh")
    return mesh,deltas


def blueprint(mesh,old):
    bp=LIB.duplicate_asset(FIT,BP)
    if not bp:
        raise RuntimeError("Clone blueprint")
    graph=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    api=u.SubobjectDataBlueprintFunctionLibrary
    targets=[]
    for handle in graph.k2_gather_subobject_data_for_blueprint(bp):
        part=api.get_object_for_blueprint(api.get_data(handle),bp)
        if isinstance(part,u.SkeletalMeshComponent) and part.get_skeletal_mesh_asset():
            if part.get_skeletal_mesh_asset().get_path_name()==old["parts"]["SkeletalMesh"]:
                targets.append(part)
    part,=targets
    part.modify()
    part.set_skeletal_mesh_asset(mesh)
    part.set_editor_property("override_materials",[])
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    if not LIB.save_loaded_asset(bp,False):
        raise RuntimeError("Save blueprint")


def camera(label,pos,aim,fov,post):
    p,t=u.Vector(*pos),u.Vector(*aim)
    rot=u.MathLibrary.find_look_at_rotation(p,t)
    a=ACT.spawn_actor_from_class(u.CameraActor,p,rot)
    a.set_actor_label(label)
    c=a.get_component_by_class(u.CameraComponent)
    c.set_field_of_view(fov)
    c.set_editor_property("aspect_ratio",16/9)
    c.set_editor_property("constrain_aspect_ratio",True)
    c.set_editor_property("post_process_settings",post)
    c.set_editor_property("post_process_blend_weight",1.)
    return dict(name=a.get_name(),label=label,p=pos,r=[rot.pitch,rot.yaw,rot.roll],fov=fov)


def studio():
    if not ED.new_level_from_template(STUDIO,TEMPLATE):
        raise RuntimeError("Clone studio")
    old=actor_in_level(FIT)
    position,rotation=old.get_actor_location(),old.get_actor_rotation()
    if not ACT.destroy_actor(old):
        raise RuntimeError("Replace staged preview actor")
    actor=ACT.spawn_actor_from_class(LIB.load_blueprint_class(BP),position,rotation)
    actor.set_actor_label("Detective Muir 1890")
    front,=[a for a in ACT.get_all_level_actors() if isinstance(a,u.CameraActor) and a.get_auto_activate_player_index()==0]
    lens=front.get_component_by_class(u.CameraComponent)
    front.set_actor_label("DC030 A-B Neutral Front")
    post=lens.get_editor_property("post_process_settings")
    views=[dict(name=front.get_name(),label=front.get_actor_label(),fov=lens.field_of_view)]
    for title,p,target,lens in (
        ("DC030 Neutral Portrait",(247,-60,163),(0,0,158),28.),
        ("DC030 Rear Three Quarter",(-396,-238,108),(0,0,97),47.),
        ("DC030 Boots",(116,-83,27),(2,0,9),44.)):
        views.append(camera(title,p,target,lens,post))
    if not ED.get_current_level().get_path_name().startswith(STUDIO+".") or not ED.save_current_level():
        raise RuntimeError("Studio save")
    return views


def verify_studio(mesh,base,views,deltas):
    if not ED.load_level(STUDIO):
        raise RuntimeError("Reopen")
    actor=actor_in_level(BP)
    after=actor_report(actor)
    intended={**base,"parts":{**base["parts"],"SkeletalMesh":mesh.get_path_name()}}
    for key in intended:
        if key in ("actor_to_world","body_to_actor","posed"):
            continue
        if after[key]!=intended[key]:
            raise RuntimeError("Changed "+key)
    for key in ("actor_to_world","body_to_actor"):
        if max(abs(x-y) for a,b in zip(after[key],base[key]) for x,y in zip(a,b))>.001:
            raise RuntimeError("Transform "+key)
    pose_error=max(abs(x-y) for n,t in after["posed"].items() for a,b in zip(t,base["posed"][n]) for x,y in zip(a,b))
    if pose_error>.001:
        raise RuntimeError("Studio pose")
    slots={str(s.get_editor_property("material_slot_name")):s.get_editor_property("material_interface").get_path_name()
           for s in mesh.get_editor_property("materials")}
    if len(slots)!=13 or any(not p.startswith(NAMESPACE+"/Wardrobe/") for p in slots.values()):
        raise RuntimeError("New surface bindings")
    write("Studio.json",dict(level=STUDIO,blueprint=BP,views=views,actor=after,slots=slots,
                             joint_delta_cm=deltas,foot_pose_delta=pose_error))
    u.log("DC030 studio reopened "+STUDIO)


def main():
    check_stage()
    if LIB.does_directory_exist(NAMESPACE) or LIB.does_asset_exist(BP):
        raise FileExistsError(NAMESPACE)
    base=json.loads((OUT/"Baseline.json").read_bytes())
    fit=json.loads((OUT/"Fit.json").read_bytes())
    mesh,deltas=outfit(fit,base)
    blueprint(mesh,base)
    views=studio()
    verify_studio(mesh,base,views,deltas)


if __name__=="__main__":
    main()

"""Read the studio template in the editor and record the actual fitted component spaces."""
from pathlib import Path
import sys
import unreal as u

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths30 import STAGE,TEMPLATE,FIT,write

LIB=u.EditorAssetLibrary
ED=u.get_editor_subsystem(u.LevelEditorSubsystem)
ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
SKEL=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
BONES=("foot_l","ball_l","foot_r","ball_r")

def matrix(transform):
    origin=transform.translation
    axes=[transform.transform_location(u.Vector(*axis))-origin for axis in ((1,0,0),(0,1,0),(0,0,1))]
    return [[getattr(a,k) for a in (*axes,origin)] for k in "xyz"]+[[0,0,0,1]]

def relative(component,actor):
    world=component.get_world_transform()
    root=actor.get_actor_transform()
    axis=[root.inverse_transform_location(world.transform_location(u.Vector(*v)))
          for v in ((0,0,0),(1,0,0),(0,1,0),(0,0,1))]
    return [[getattr(a-axis[0],k) for a in axis[1:]]+[getattr(axis[0],k)] for k in "xyz"]+[[0,0,0,1]]

def partpaths(actor):
    paths={}
    for c in actor.get_components_by_class(u.SkeletalMeshComponent):
        mesh=c.get_skeletal_mesh_asset()
        if mesh:
            paths[c.get_name()]=mesh.get_path_name()
    for c in actor.get_components_by_class(u.GroomComponent):
        paths[c.get_name()]={field:(obj.get_path_name() if (obj:=c.get_editor_property(field+"_asset")) else None)
                             for field in ("binding","groom")}
    return paths

def actor_report(actor):
    parts=partpaths(actor)
    body,=[c for c in actor.get_components_by_class(u.SkeletalMeshComponent) if c.get_name()=="Body"]
    mesh=body.get_skeletal_mesh_asset()
    return dict(parts=parts,actor_to_world=matrix(actor.get_actor_transform()),body_to_actor=relative(body,actor),
                skeleton=mesh.get_editor_property("skeleton").get_path_name(),bone_count=body.get_num_bones(),
                rest={n:matrix(SKEL.get_reference_pose_bone_transform(mesh,n,True)) for n in BONES},
                posed={n:matrix(body.get_socket_transform(n,u.RelativeTransformSpace.RTS_COMPONENT)) for n in BONES})

def actor_in_level(bp):
    actor,=[a for a in ACT.get_all_level_actors() if a.get_class().get_path_name().split(".")[0]==bp]
    return actor

def check_stage():
    if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()!=STAGE:
        raise RuntimeError("Stage")

if __name__=="__main__":
    check_stage()
    if not ED.load_level(TEMPLATE):
        raise RuntimeError(TEMPLATE)
    write("Baseline.json",actor_report(actor_in_level(FIT)))
    u.log("DC030 baseline audited")

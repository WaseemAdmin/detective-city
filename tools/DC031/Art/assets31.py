"""Private UE import and fit. The invisible authored route stays on its original solids."""
import unreal as u
from paths31 import OUT,NAMESPACE,CART,digest
from survey31 import LIB,ACT,signature

TOOLS=u.AssetToolsHelpers.get_asset_tools()
RIGS=NAMESPACE+"/Cast"

def props(obj,**settings):
    for k,v in settings.items():
        obj.set_editor_property(k,v)
    return obj


def import_fbx(role,record,materials):
    source=OUT/(role+".fbx")
    if digest(source)!=record["sha"]:
        raise RuntimeError(source.name)
    folder=RIGS+"/"+role
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    u.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 0")
    ui=props(u.FbxImportUI(),automated_import_should_detect_type=False,
             mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,
             import_mesh=True,import_as_skeletal=True,import_animations=True,
             import_materials=False,import_textures=False,create_physics_asset=False)
    props(ui.get_editor_property("skeletal_mesh_import_data"),update_skeleton_reference_pose=False,
          use_t0_as_ref_pose=False,import_morph_targets=False,import_uniform_scale=1.,
          convert_scene=True,convert_scene_unit=True,force_front_x_axis=False)
    t=props(u.AssetImportTask(),filename=str(source),destination_path=folder,destination_name=role,
            automated=True,save=False,replace_existing=False,options=ui,factory=u.FbxFactory())
    TOOLS.import_asset_tasks([t])
    items=list(t.get_objects())
    if not any(isinstance(a,u.AnimSequence) for a in items):
        items.extend(LIB.load_asset(p) for p in LIB.list_assets(folder,True,False) if p not in
                     {a.get_path_name() for a in items})
    mesh,=[a for a in items if isinstance(a,u.SkeletalMesh)]
    clip,=[a for a in items if isinstance(a,u.AnimSequence)]
    skel=mesh.get_editor_property("skeleton")
    if not skel or not skel.get_path_name().startswith(folder+"/") or clip.get_editor_property("skeleton")!=skel:
        raise RuntimeError(role+" skeleton")
    if abs(u.AnimationLibrary.get_sequence_length(clip)-record["seconds"])>.05:
        raise RuntimeError(f"Unexpected {role} clip duration")
    entries=list(mesh.get_editor_property("materials"))
    names=[str(e.get_editor_property("material_slot_name")) for e in entries]
    if set(names)!=set(record["slots"]):
        raise ValueError(f"{role} {names}")
    for e,n in zip(entries,names,strict=True):
        e.set_editor_property("material_interface",materials[n])
    mesh.modify()
    mesh.set_editor_property("materials",entries)
    if not all(s.get_editor_property("material_interface") for s in mesh.get_editor_property("materials")):
        raise RuntimeError(role+" materials")
    if not all(LIB.save_loaded_asset(item,False) for item in (skel,mesh,clip)):
        raise RuntimeError(role+" asset save")
    return mesh,clip


def truck(record):
    path=OUT/"ParkedCart.glb"
    if digest(path)!=record["cart_sha"]:
        raise RuntimeError(path.name)
    t=props(u.AssetImportTask(),filename=str(path),destination_path=CART,automated=True,
            replace_existing=False,save=True)
    TOOLS.import_asset_tasks([t])
    mesh,=[a for a in map(LIB.load_asset,LIB.list_assets(CART,True,False)) if isinstance(a,u.StaticMesh)]
    return mesh


def rigged_actor(role,record,mesh):
    actor=ACT.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector(),u.Rotator())
    actor.set_actor_label("DC031 "+role)
    actor.set_editor_property("tags",["DC031."+role])
    c=actor.get_component_by_class(u.SkeletalMeshComponent)
    c.set_skeletal_mesh_asset(mesh)
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    expected=record["bounds_cm"]
    winners=[]
    for yaw in (0,90,180,-90):
        actor.set_actor_rotation(u.Rotator(yaw=yaw),True)
        actual=signature(actor,c)["bounds"]
        error=max(abs(x-y) for a,b in zip(actual,expected) for x,y in zip(a,b))
        if error<=1.05:
            winners.append((yaw,error))
    if len(winners)!=1:
        raise RuntimeError(f"{role} axis fit {winners}, expected={expected}, observed={actual}")
    yaw,error=winners[0]
    actor.set_actor_rotation(u.Rotator(yaw=yaw),True)
    result=signature(actor,c)
    result["rest_bounds_error_cm"]=error
    result["component"]=c.get_name()
    u.log(f"DC031 {role} yaw={yaw} error={error:.5f} cm component={c.get_name()}")
    return actor,c,result

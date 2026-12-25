"""Survey protected gameplay solids, delivery meshes and actual animation assets."""
import sys
import json
from pathlib import Path
import unreal as u

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from paths31 import STAGE,SOURCE,write

ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
ED=u.get_editor_subsystem(u.LevelEditorSubsystem)
LIB=u.EditorAssetLibrary
FOCUS={"WatchClose_Market","RainyClose_Delivery","RainCourt_Cast","Paved"}
MESHES={"Haul","RainTeam","WatchMarket","Delivery","Innes","Consignment","Coopers","Library"}

def xyz(p):
    return [round(x,4) for x in (p.x,p.y,p.z)]

def signature(a,c):
    position=a.get_actor_location()
    rotation=a.get_actor_rotation()
    p,e=a.get_actor_bounds(False)
    mesh=c.get_editor_property("static_mesh") if isinstance(c,u.StaticMeshComponent) else c.get_skeletal_mesh_asset()
    return dict(name=a.get_name(),label=a.get_actor_label(),p=xyz(position),rot=[rotation.pitch,rotation.yaw,rotation.roll],
                bounds=[xyz(p-e),xyz(p+e)],mesh=mesh.get_path_name(),
                slots=[m.get_path_name() if m else None for m in c.get_materials()],
                hidden=a.is_hidden_ed() if hasattr(a,"is_hidden_ed") else False,
                hidden_in_game=a.get_editor_property("hidden"),
                collision=str(c.get_collision_enabled()),actor_tags=list(map(str,a.tags)))

def stage():
    if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()!=STAGE:
        raise RuntimeError("Unexpected Stage")

def survey():
    solids=[]
    selected={}
    audio=[]
    for a in ACT.get_all_level_actors():
        if a.actor_has_tag("MuirBlock"):
            solids.append([a.get_actor_label().removeprefix("Muir collision "),*xyz(a.get_actor_location()),
                           *(round(v*100,3) for v in xyz(a.get_actor_scale3d()))])
        if isinstance(a,u.AmbientSound):
            c=a.get_component_by_class(u.AudioComponent)
            asset=c.get_editor_property("sound")
            audio.append(dict(actor=a.get_name(),label=a.get_actor_label(),
                              sound=asset.get_path_name() if asset else None,
                              auto=c.get_editor_property("auto_activate")))
        for c in a.get_components_by_class(u.StaticMeshComponent):
            mesh=c.get_editor_property("static_mesh")
            if mesh and (mesh.get_name() in MESHES or a.get_actor_label() in FOCUS):
                selected[a.get_name()]=signature(a,c)
        for c in a.get_components_by_class(u.SkeletalMeshComponent):
            if c.get_skeletal_mesh_asset():
                selected[a.get_name()+"."+c.get_name()]=signature(a,c)
    evidence=Path("C:/Hackathon/DC029/Stage/Saved/Art/Final.json")
    if len(solids)!=31 or sorted(solids)!=sorted(json.loads(evidence.read_bytes())["solids"]):
        raise RuntimeError("Source blockers differ")
    return dict(solids=solids,actors=selected,audio=audio)

def main():
    stage()
    if not ED.load_level(SOURCE):
        raise RuntimeError(SOURCE)
    s=survey()
    registry=u.AssetRegistryHelpers.get_asset_registry()
    s["project_animation_assets"]=[str(a.package_name) for a in registry.get_assets_by_class(
        u.TopLevelAssetPath("/Script/Engine","AnimSequence"),True) if str(a.package_name).startswith("/Game/")]
    write("Before.json",s)
    u.log("DC031 survey verified")

if __name__=="__main__":
    main()

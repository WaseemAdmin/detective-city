"""Art calls runpy.run_path(.../cast.py)["stage_cast"](actors) in RainCourt."""
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = "/Game/RainCourtAssets/Cast"
LEVEL = "/Game/RainCourt.RainCourt:PersistentLevel"
TARGETS = {"RainTeam":("WatchClose_Market","WatchMarket"),
           "RainLead":("WatchClose Daniel","WatchDetective")}


def sources(ue,actors):
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if project!=Path("C:/Hackathon/DC015/Unreal") or not (project/"CityStudy.uproject").is_file():
        raise RuntimeError("Only CityStudy may stage RainCourt")
    if ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level().get_path_name()!=LEVEL:
        raise RuntimeError("Expected the saved RainCourt copy")
    if ue.EditorAssetLibrary.does_directory_exist(ROOT):
        raise FileExistsError(ROOT)
    inherited = {}
    local = [a for a in actors.get_all_level_actors() if a.get_path_name().startswith(LEVEL+".")]
    for key,(label,name) in TARGETS.items():
        actor, = [a for a in local if a.get_actor_label()==label]
        part = actor.get_component_by_class(ue.StaticMeshComponent)
        mesh = part.get_editor_property("static_mesh")
        if mesh.get_name()!=name or not mesh.get_path_name().startswith("/Game/WatchCloseAssets/"):
            raise RuntimeError(f"Unexpected original for {label}")
        palette = {mesh.get_material(i).get_name():part.get_material(i)
                   for i in range(part.get_num_materials())}
        inherited[key] = (actor,part,palette)
    return inherited


def import_cast(ue,key):
    folder = ROOT+"/"+key
    task = ue.AssetImportTask()
    for prop,value in dict(filename=str(HERE/(key+".glb")),destination_path=folder,
                           automated=True,replace_existing=False,save=True).items():
        task.set_editor_property(prop,value)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    lib = ue.EditorAssetLibrary
    paths = lib.list_assets(folder,recursive=True,include_folder=False)
    mesh, = [a for a in map(lib.load_asset,paths) if isinstance(a,ue.StaticMesh)]
    if not mesh.get_path_name().startswith(folder+"/"):
        raise RuntimeError("Mesh import left the new Cast folder")
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh,settings,True)
        if editor.get_nanite_settings(mesh).enabled or not lib.save_loaded_asset(mesh,False):
            raise RuntimeError("Unable to disable Nanite on "+key)
    return mesh


def bind(mesh,palette):
    result,used = [],set()
    for idx in range(len(mesh.get_editor_property("static_materials"))):
        mat = mesh.get_material(idx)
        name = mat.get_name()
        if name.startswith("Keep_"):
            old = name[5:]
            mat = palette[old]
            used.add(old)
        elif not name.startswith("RC22_"):
            raise ValueError(f"Unknown cast material {name}")
        if not mat:
            raise ValueError(f"Empty cast material {name}")
        result.append(mat)
    if used!=set(palette):
        raise RuntimeError(f"Incomplete inherited material set {used ^ set(palette)}")
    return result


def replace(actor,part,mesh,materials,expected):
    # Keep the existing transform, shadows, actor identity and visibility.
    actor.modify()
    part.modify()
    part.set_static_mesh(mesh)
    if part.get_editor_property("static_mesh")!=mesh or part.get_num_materials()!=len(materials):
        raise RuntimeError("Static mesh swap failed")
    for i,mat in enumerate(materials):
        part.set_material(i,mat)
        if part.get_material(i)!=mat:
            raise RuntimeError(f"Failed material binding {i}")
    c,e = actor.get_actor_bounds(False)
    bounds = [c.x-e.x,c.y-e.y,c.z-e.z,c.x+e.x,c.y+e.y,c.z+e.z]
    if max(abs(x-y) for x,y in zip(bounds,expected))>2:
        raise ValueError(f"Cast bounds mismatch {bounds} vs {expected}")
    return dict(actor=actor.get_actor_label(),mesh=mesh.get_path_name(),actual_cm=bounds,
                materials=[mat.get_path_name() for mat in materials])


def stage_cast(actors):
    import unreal as ue
    current = sources(ue,actors)
    info = json.loads((HERE/"cast.json").read_text(encoding="utf-8"))
    for key in TARGETS:
        if sha256((HERE/(key+".glb")).read_bytes()).hexdigest()!=info[key]["sha256"]:
            raise ValueError("Unexpected cast revision "+key)
    # Check both imports and all original bindings before touching either actor.
    staged = {}
    for key,(actor,part,palette) in current.items():
        mesh = import_cast(ue,key)
        staged[key] = actor,part,mesh,bind(mesh,palette)
    for key,args in staged.items():
        info[key].update(replace(*args,info[key]["bounds_cm"]))
    ue.log("RainCourt cast "+json.dumps(info,allow_nan=False))
    return info

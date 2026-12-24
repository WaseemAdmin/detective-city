"""Called once by the RainCourt integrator. Never opens or saves a level."""
from hashlib import sha256
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PROJECT = Path("C:/Hackathon/DC015/Unreal")
LEVEL = "/Game/RainCourt.RainCourt:PersistentLevel"
DEST = "/Game/RainCourtAssets/Street"
ROAD = "/Game/RainyCloseAssets/Street/Mesh/Courses/StaticMeshes/Courses.Courses"
SURFACE = "/Game/ClockmakerCourtAssets/Surface/"
FINISHES = Path("C:/Hackathon/GameProject/tools/DC016/Art/finishes.py")
SOURCE = Path("D:/Hackathon/Assets/DC022/Books/textures")
DIFFUSE = dict(cover="b75dd3ba7b39bc57cc3c7118b24c18f2b99a298c72c1955084bc5845ac6f4092",
               paper="507a75738825e1d9dd78dfc8f32441db67c0b1e7b116c044b47c7b9116194241")
LEATHER = dict(Calf=(3.8,2.1,1.35), Bottle=(.43,1.76,1.42), Umber=(1.74,1.16,.83),
               Oxblood=(3.1,.64,.65), Indigo=(.47,1.09,2.35), Edition=(1.12,1.,.89),
               Walnut=(1.38,1.06,.83))
SOLID = dict(Trim=(.18,.076,.023), Gilt=(.63,.32,.073), Rub=(.29,.115,.045))


def inputs():
    info = json.loads((HERE/"street.json").read_text(encoding="utf-8"))
    textures = {}
    for key, digest in DIFFUSE.items():
        file = SOURCE/f"book_encyclopedia_set_01_{key}_diff_2k.jpg"
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unverified texture {file}")
        textures[key] = file
    for key in ("Innes","RainSetts"):
        if sha256((HERE/(key+".glb")).read_bytes()).hexdigest() != info[key]["sha256"]:
            raise ValueError(f"Unverified mesh {key}")
    return info, textures


def inherited(ue, actors):
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if project != PROJECT or not level or level.get_path_name() != LEVEL:
        raise RuntimeError("Only the CityStudy RainCourt copy can be dressed")
    if ue.EditorAssetLibrary.does_directory_exist(DEST):
        raise FileExistsError(DEST)
    actor, = [a for a in actors.get_all_level_actors()
              if a.get_path_name().startswith(LEVEL+".") and a.get_actor_label()=="Worn granite courses"]
    part = actor.get_component_by_class(ue.StaticMeshComponent)
    if part.get_editor_property("static_mesh").get_path_name() != ROAD:
        raise RuntimeError("Expected the DC017 road geometry")
    materials = {}
    for i in range(part.get_num_materials()):
        mat = part.get_material(i)
        name = mat.get_name()
        if mat.get_path_name() != SURFACE+name+"."+name or not name.startswith("Court_"):
            raise RuntimeError(f"Unexpected road slot {name}")
        materials["Road_"+name[6:]] = mat
    if set(materials) != {"Road_Damp","Road_Rain","Road_Water","Road_Basalt"}:
        raise RuntimeError("Missing inherited Court finishes")
    return actor, part, materials


def bindings(ue, api, textures):
    maps = {key:api["import_one"](path, DEST+"/"+key, ue.Texture2D)
            for key,path in textures.items()}
    mp = ue.MaterialProperty

    class Binding(api["Finish"]):
        def __init__(self, key):
            self.material = api["TOOLS"].create_asset("Innes_"+key, DEST+"/Finishes",
                                                     ue.Material, ue.MaterialFactoryNew())
            if not self.material:
                raise RuntimeError(f"Cannot create Innes binding {key}")

        def finish(self):
            api["GRAPH"].recompile_material(self.material)
            if not ue.EditorAssetLibrary.save_loaded_asset(self.material, False):
                raise RuntimeError("Could not save Innes material")
            return self.material

        def grain(self, texture, tint, rough):
            sample = self.node(ue.MaterialExpressionTextureSample, -890,-330,
                               texture=texture,sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_COLOR)
            colour = self.node(ue.MaterialExpressionConstant3Vector, -890,0,
                               constant=ue.LinearColor(*tint,1))
            mixed = self.node(ue.MaterialExpressionMultiply,-390,-280)
            self.connect(sample,mixed,"A","RGB")
            self.connect(colour,mixed,"B")
            self.output(mixed,mp.MP_BASE_COLOR)
            self.constant(rough, mp.MP_ROUGHNESS, 60)
            return self.finish()

    mats = {key:Binding(key).grain(maps["cover"],tint,.41 if key!="Walnut" else .62)
            for key,tint in LEATHER.items()}
    for key in ("Leaves","Paper"):
        mats[key] = Binding(key).grain(maps["paper"],(.81,.68,.49),.8)
    for key,tint in SOLID.items():
        item = Binding(key)
        if key == "Gilt":
            item.constant(.58,mp.MP_METALLIC,315)
        mats[key] = item.solid(tint,.37,.45)
    return mats


def import_mesh(ue, api, key):
    mesh = api["import_one"](HERE/(key+".glb"), DEST+"/"+key, ue.StaticMesh)
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh, settings, True)
        if editor.get_nanite_settings(mesh).enabled or not ue.EditorAssetLibrary.save_loaded_asset(mesh,False):
            raise RuntimeError(f"Could not disable Nanite on {key}")
    return mesh


def check(actor, part, mesh, materials, expected):
    c,e = actor.get_actor_bounds(False)
    bounds = [round(v,3) for v in (c.x-e.x,c.y-e.y,c.z-e.z,c.x+e.x,c.y+e.y,c.z+e.z)]
    if max(abs(a-b) for a,b in zip(bounds,expected)) > 1:
        raise RuntimeError(f"Unexpected world bounds {bounds}")
    names = [mesh.get_material(i).get_name() for i in range(part.get_num_materials())]
    if len(names) != len(materials) or set(names) != set(materials):
        raise RuntimeError(f"Unexpected imported slots {names}")
    for i,key in enumerate(names):
        part.set_material(i,materials[key])
        if part.get_material(i) != materials[key]:
            raise RuntimeError(f"Missing material {key}")
    return dict(actor=actor.get_actor_label(),mesh=mesh.get_path_name(),bounds=bounds,
                materials={key:materials[key].get_path_name() for key in names})


def stage_street(actors):
    import unreal as ue

    road, surface, stone = inherited(ue, actors)
    info, textures = inputs()
    api = runpy.run_path(str(FINISHES))
    library = bindings(ue, api, textures)
    shelf = import_mesh(ue, api, "Innes")
    paving = import_mesh(ue, api, "RainSetts")
    stall = actors.spawn_actor_from_object(shelf, ue.Vector(), ue.Rotator(yaw=90))
    stall.set_actor_label("Innes Second Hand Books")
    part = stall.get_component_by_class(ue.StaticMeshComponent)
    part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    # Keep the existing awning shadow without darkening the recessed rows.
    part.set_cast_shadow(False)
    info["Innes"].update(check(stall,part,shelf,library,info["Innes"]["bounds"]))
    surface.set_static_mesh(paving)
    info["RainSetts"].update(check(road,surface,paving,stone,info["RainSetts"]["bounds"]))
    ue.log("DC022 Street "+json.dumps(info))
    return info

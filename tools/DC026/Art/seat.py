"""One evidence-led adjustment to a new level. Source map and assets are read-only."""
from pathlib import Path
import json
import sys
import unreal as ue

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE),str(TOOLS/"DC025/Art"),str(TOOLS/"DC016/Art")]
from private_stage import STAGE,REPORT,ROOT,BASE,sha
from finishes import import_one,LIB
from weather import Finish,save,P,S

DEST="/Game/SettsAssets"
MODEL=ROOT/"Models/Packed"
LEVEL="/Game/SettsSutherlandPassage"
EDITOR=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
ACTORS=ue.get_editor_subsystem(ue.EditorActorSubsystem)
MESH=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
PARTS={"ScoredSetts":"TightSetts","CloseSteps":"FittedDrain","Runoff":"StoneBed","PassageVerge":"ClearVerge"}


def maps():
    loaded=[]
    for channel,digest in (("diff","999675e08545"),("nor_dx","04642db800df")):
        path=BASE/"Saved/DC025Scans/cobblestone_05"/("cobblestone_05_"+channel+"_2k.jpg")
        if not sha(path).startswith(digest):
            raise ValueError(path)
        tex=import_one(path,DEST+"/"+channel,ue.Texture2D)
        if channel=="nor_dx":
            tex.set_editor_property("compression_settings",ue.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property("flip_green_channel",False)
        tex.set_editor_property("srgb",channel=="diff")
        if not LIB.save_loaded_asset(tex,False):
            raise ValueError(tex)
        loaded.append(tex)
    return loaded


def coat(source,name,scans,bed=False):
    mat=LIB.duplicate_asset(source.get_path_name().split(".")[0],DEST+"/Finishes/"+name)
    g=Finish(ue,mat)
    pos=g._node("WorldPosition",-130,2220),""
    uv=g._shader("Survey 240cm","return float2(Pt.y,-Pt.x)/240.;",2,80,2240,Pt=pos)
    detail=g._sample(scans[0],S.SAMPLERTYPE_COLOR,uv,310,2270)
    bump=g._sample(scans[1],S.SAMPLERTYPE_NORMAL,uv,310,2570)
    # Suppress the photographic mortar lines, retaining grain on the physical crowns.
    grain=g._shader("Chip mask","return clamp(dot(Chip,float3(.21,.72,.07))*5.2,.53,1.67);",
                    1,650,2460,Chip=detail)
    g.layer(P.MP_BASE_COLOR,"Mineral chips",
            "return float3(.086,.08,.071)*Grit;" if bed else
            "return max(Original*1.17,float3(.037,.038,.040))*Grit;",3,-1320,Grit=grain)
    g.layer(P.MP_NORMAL,"Face scratches",
            "return normalize(float3(.65*Original.xy+Cut.xy*smoothstep(.72,.93,Cut.z)*.84,1.));",
            3,-160, Cut=bump)
    g.layer(P.MP_ROUGHNESS,"Worn crowns","return .59+.06*Grit;" if bed else
            "return clamp(Original*.86+.108*(Grit-1.),.105,.79);",1,-689,Grit=grain)
    if bed:
        g.layer(P.MP_EMISSIVE_COLOR,"Inert joint","return Original*0.;",3,242)
    return save(mat)


def apply(component,key,info,scans):
    path=MODEL/(key+".glb")
    if sha(path)!=info[key]:
        raise ValueError(key)
    old=component.get_editor_property("static_mesh")
    palette={old.get_material(i).get_name():component.get_material(i) for i in range(component.get_num_materials())}
    if key=="TightSetts":
        palette={k:coat(v,"Riven_"+k,scans) for k,v in palette.items()}
    if key=="StoneBed":
        source=ue.load_asset("/Game/PassageAssets/Stone/Court_Damp")
        palette={"PackedJoint":coat(source,"Bedding",scans,True),"Runnel":palette["Puddle"]}
    obj=import_one(path,DEST+"/"+key,ue.StaticMesh)
    # Keep narrow drain bars at their full topology in the non-Nanite path.
    options=MESH.get_nanite_settings(obj)
    if options.enabled:
        options.enabled=False
        MESH.set_nanite_settings(obj,options,True)
        if not LIB.save_loaded_asset(obj,False):
            raise RuntimeError(obj)
    component.modify()
    component.set_static_mesh(obj)
    component.set_editor_property("override_materials",[])
    bindings={}
    for i in range(component.get_num_materials()):
        slot=obj.get_material(i).get_name()
        component.set_material(i,palette[slot])
        bindings[slot]=component.get_material(i).get_name()
    ue.log(f"DC026 fitted {key} {len(bindings)}")
    return dict(mesh=obj.get_path_name(),materials=bindings,nanite=MESH.get_nanite_settings(obj).enabled)


def main():
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()!=STAGE:
        raise RuntimeError("Stage mismatch")
    if LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(DEST):
        raise FileExistsError("Fresh destination required")
    if not EDITOR.new_level_from_template(LEVEL,"/Game/DuskSutherlandPassage"):
        raise RuntimeError("Copy failed")
    log=json.loads((REPORT/"Map.json").read_bytes())
    info=json.loads((MODEL/"result.json").read_bytes())
    components={}
    solids=[]
    for a in ACTORS.get_all_level_actors():
        if isinstance(a,ue.StaticMeshActor):
            c=a.get_component_by_class(ue.StaticMeshComponent)
            obj=c.get_editor_property("static_mesh")
            if obj and obj.get_name() in PARTS:
                components[obj.get_name()]=c
            if a.actor_has_tag("MuirBlock"):
                p=a.get_actor_location()
                s=a.get_actor_scale3d()
                solids.append([a.get_actor_label().removeprefix("Muir collision "),p.x,p.y,p.z,
                               round(s.x*100,3),round(s.y*100,3),round(s.z*100,3)])
    if sorted(solids)!=sorted(log["solids"]) or set(components)!=set(PARTS):
        raise RuntimeError(str(list(components)))
    log.update(level=LEVEL,solids=solids,packing=info)
    scans=maps()
    for before,after in PARTS.items():
        log.pop(before,None)
        log[after]=apply(components[before],after,info["assets"],scans)
    if not EDITOR.get_current_level().get_path_name().startswith(LEVEL+".") or not EDITOR.save_current_level():
        raise RuntimeError("Save failed")
    with (REPORT/"FinalMap.json").open("x") as f:
        json.dump(log,f,indent=2)
    ue.log("DC026 saved "+LEVEL)


main()

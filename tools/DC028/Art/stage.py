"""Private map integration. Never save a source package."""
import json
from pathlib import Path
import sys
import unreal as ue

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE)]+[str(TOOLS/k) for k in ("DC025/Art","DC024/Art","DC016/Art")]
from private28 import STAGE,REPORT,ART,BASE,DEST,LEVEL,sha,write,check
from finishes28 import LIB,import_one,library
from layout import ACTORS,point

EDITOR=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
MESH=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)


def survey():
    solids=[]
    objects={}
    for a in ACTORS.get_all_level_actors():
        if not isinstance(a,ue.StaticMeshActor):
            continue
        if a.actor_has_tag("MuirBlock"):
            p=a.get_actor_location()
            s=a.get_actor_scale3d()
            solids.append([a.get_actor_label().removeprefix("Muir collision "),p.x,p.y,p.z,
                           round(s.x*100,3),round(s.y*100,3),round(s.z*100,3)])
        c=a.get_component_by_class(ue.StaticMeshComponent)
        obj=c.get_editor_property("static_mesh")
        if obj and obj.get_name() in ("HighArch","Ascent","ShopRow","WornCourses","CutBed","Setts28","Flags28"):
            if obj.get_name() in objects:
                raise ValueError(obj.get_name())
            objects[obj.get_name()]=c
    ref=json.loads((BASE/"Saved/Evidence/Map.json").read_bytes())
    if sorted(solids)!=sorted(ref["solids"]) or len(solids)!=31:
        raise ValueError("Blocker drift")
    return objects,solids


def install(name,details,mats,c=None):
    path=ART/(name+".glb")
    if sha(path)!=details["sha"]:
        raise ValueError(path)
    obj=import_one(path,DEST+"/Models/"+name,ue.StaticMesh)
    opts=MESH.get_nanite_settings(obj)
    virtual=name=="Voussoirs"
    if opts.enabled!=virtual:
        opts.enabled=virtual
        MESH.set_nanite_settings(obj,opts,True)
        if not LIB.save_loaded_asset(obj,False):
            raise ValueError(name)
    if c is None:
        a=ACTORS.spawn_actor_from_object(obj,ue.Vector(),ue.Rotator(yaw=90))
        a.set_actor_label("Benchmark "+name)
        c=a.get_component_by_class(ue.StaticMeshComponent)
        c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        if name in ("Gaslight","Chimneys"):
            c.set_cast_shadow(False)
    else:
        c.modify()
        c.set_static_mesh(obj)
        c.set_editor_property("override_materials",[])
    bindings={}
    for i in range(c.get_num_materials()):
        key=obj.get_material(i).get_name()
        c.set_material(i,mats[key])
        bindings[key]=c.get_material(i).get_path_name()
    p,e=c.get_owner().get_actor_bounds(False)
    bounds=[[round(getattr(p,k)+sign*getattr(e,k),3) for k in "xyz"] for sign in (-1,1)]
    ue.log(f"DC028 {name} {bounds} {len(bindings)} materials")
    if max(abs(x-y) for a,b in zip(bounds,details["bounds"]) for x,y in zip(a,b))>1.0:
        raise ValueError(name+" axis mismatch")
    return dict(mesh=obj.get_path_name(),slots=bindings,nanite=MESH.get_nanite_settings(obj).enabled,bounds=bounds)


def relight(lamps):
    adjusted=[]
    for a in ACTORS.get_all_level_actors():
        pos=a.get_actor_location()
        x,y,z=pos.x,pos.y,pos.z
        if isinstance(a,ue.PointLight):
            lamp=a.get_component_by_class(ue.PointLightComponent)
            factor=1.
            if 1090<x<1160 and abs(y)>280:
                factor=.12
            elif 176<x<625 and 505<y<530 and 180<z<264:
                factor=.82
            elif 250<x<278 and -413<y<-380:
                factor=.81
            if factor!=1.:
                lamp.set_intensity(lamp.get_editor_property("intensity")*factor)
                adjusted.append([x,y,z,factor])
        elif isinstance(a,ue.ExponentialHeightFog):
            fog=a.get_component_by_class(ue.ExponentialHeightFogComponent)
            fog.set_fog_density(.146)
            fog.set_start_distance(592.)
            fog.set_fog_inscattering_color(ue.LinearColor(.346,.363,.463,1))
    for i,(x,y,z) in enumerate(lamps):
        point(x,y,z,1360 if not i else 2050,218 if not i else 354,2530,13)
    point(928,58,385,3980,635,6920,96)
    point(2200,3,452,6820,732,7140,108)
    point(197,473,151,372,208,2480,23)
    return dict(adjustments=adjusted,gasCentres=lamps)


def main():
    check()
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()!=STAGE:
        raise ValueError("Wrong project")
    if LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(DEST):
        raise FileExistsError("Fresh destination required")
    if not EDITOR.new_level_from_template(LEVEL,"/Game/HighSutherlandPassage"):
        raise RuntimeError("Copy failed")
    objects,solids=survey()
    source=json.loads((ART/"Source.json").read_bytes())
    log=dict(level=LEVEL,solids=solids,source=source,assets={})
    mats=library()
    ascent=objects["Ascent"]
    static=ascent.get_editor_property("static_mesh")
    slot,=[i for i in range(ascent.get_num_materials()) if static.get_material(i).get_name()=="Glass_Amber"]
    ascent.modify()
    ascent.set_material(slot,mats["OpenCage"])
    log["ascent"]=dict(mesh=static.get_path_name(),insert=ascent.get_material(slot).get_path_name())
    for name,details in source["models"].items():
        prior=objects["HighArch"] if name=="Voussoirs" else None
        log["assets"][name]=install(name,details,mats,prior)
    log["light"]=relight(source["lights_cm"])
    sys.path.insert(0,str(TOOLS/"DC028/Road"))
    import street28
    ue.log("DC028 installing Desktop surfaces")
    log["road"]=street28.install()
    after,_=survey()
    if set(after)!={"ShopRow","Ascent","Setts28","Flags28"} or after["Ascent"]!=ascent:
        raise ValueError(list(after))
    json.dumps(log,allow_nan=False)
    if not EDITOR.get_current_level().get_path_name().startswith(LEVEL+".") or not EDITOR.save_current_level():
        raise RuntimeError("Save failed")
    write(REPORT/"Map.json",log)
    ue.log("DC028 saved "+LEVEL)


if __name__=="__main__":
    main()

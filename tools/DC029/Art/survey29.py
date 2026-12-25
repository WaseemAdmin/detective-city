"""Read the actual loaded editor world and record active lighting and object bindings."""
from pathlib import Path
import json
import unreal as u

STAGE=Path("C:/Hackathon/DC029/Stage")
HOME=STAGE/"Saved/Art"
SRC="/Game/BenchmarkBSutherlandPassage"
WORLD="/Game/LightingBSutherlandPassage"
ROOT="/Game/Lighting29"
ED=u.get_editor_subsystem(u.LevelEditorSubsystem)
ACT=u.get_editor_subsystem(u.EditorActorSubsystem)

def check():
    if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()!=STAGE:
        raise RuntimeError("Unexpected Stage")

def write(name,data):
    with (HOME/name).open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2,allow_nan=False)

def vector(p):
    return [round(v,4) for v in (p.x,p.y,p.z)]

def props(obj,keys):
    d={}
    for k in keys.split():
        try:
            v=obj.get_editor_property(k)
        except Exception:
            continue
        d[k]=v if isinstance(v,(bool,float,int,str)) else str(v).split("0x")[0] if not hasattr(v,"r") else [v.r,v.g,v.b]
    return d

def inspect():
    report={}
    for a in ACT.get_all_level_actors():
        kind=a.get_class().get_name()
        mesh=a.get_component_by_class(u.StaticMeshComponent)
        if not (mesh or any(k in kind for k in ("Light","Fog","Atmosphere","PostProcess","Camera","TextRender"))):
            continue
        r=a.get_actor_rotation()
        row=dict(label=a.get_actor_label(),kind=kind,p=vector(a.get_actor_location()),rot=[r.pitch,r.yaw,r.roll])
        report[a.get_name()]=row
        row.update(props(a,"hidden enabled priority blend_weight unbound"))
        if "PostProcess" in kind or "Camera" in kind:
            settings=(a.get_editor_property("settings") if "PostProcess" in kind else
                      a.get_component_by_class(u.CameraComponent).get_editor_property("post_process_settings"))
            keys="auto_exposure_method auto_exposure_bias auto_exposure_apply_physical_camera_exposure ambient_occlusion_intensity bloom_intensity color_saturation white_temp".split()
            row["settings"]=props(settings," ".join(keys+["override_"+k for k in keys]))
        for c in a.get_components_by_class(u.SceneComponent):
            if c==mesh and c.get_editor_property("static_mesh"):
                row["mesh"]=c.get_editor_property("static_mesh").get_name()
                row["slots"]=[m.get_path_name() if m else None for m in c.get_materials()]
                row["blocker"]=a.actor_has_tag("MuirBlock")
            if isinstance(c,(u.LightComponentBase,u.ExponentialHeightFogComponent)):
                row["values"]=props(c,"visible hidden_in_game intensity intensity_units cast_shadows cast_dynamic_shadows cast_volumetric_shadow use_temperature temperature light_color attenuation_radius source_radius source_width source_height contact_shadow_length indirect_lighting_intensity specular_scale volumetric_scattering_intensity fog_density fog_height_falloff start_distance fog_inscattering_color fog_max_opacity enable_volumetric_fog volumetric_fog_distance")
    return report

if __name__=="__main__":
    check()
    if not ED.load_level(SRC):
        raise RuntimeError(SRC)
    write("Before.json",inspect())
    u.log("DC029 audit saved")

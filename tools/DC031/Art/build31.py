"""Integrate the verified delivery and resident loops in one additive street."""
from pathlib import Path
import json
import sys
import unreal as u

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/"Activity")]
from paths31 import OUT,SOURCE,LIVING,NAMESPACE,digest,write
from survey31 import ACT,ED,LIB,stage,survey,signature
from assets31 import truck,import_fbx,rigged_actor
from surfaces31 import finishes
from activity import Routine,install
from ambience import install_rain

ACTIVITY_HASH="6291f37ec9522827e533aac7da8b279bfdd01ba1d434981696c196fa94711afc"


def cart_actor():
    actor,=[a for a in ACT.get_all_level_actors() if a.get_actor_label()=="WatchClose_Market"]
    c=actor.get_component_by_class(u.StaticMeshComponent)
    mesh=c.get_editor_property("static_mesh")
    if mesh.get_name()!="Haul" or actor.actor_has_tag("MuirBlock"):
        raise ValueError("Unexpected original vehicle")
    slots={mesh.get_material(i).get_name():c.get_material(i) for i in range(c.get_num_materials())}
    return actor,c,slots


def cart_replace(actor,c,mesh,materials):
    c.modify()
    c.set_static_mesh(mesh)
    c.set_editor_property("override_materials",[])
    for i in range(c.get_num_materials()):
        key=mesh.get_material(i).get_name()
        c.set_material(i,materials[key])
        if c.get_material(i)!=materials[key]:
            raise RuntimeError(key)
    actor.set_actor_label("DC031 Parked Cart")
    return signature(actor,c)


def rein_rail(materials):
    # The source rein endpoints are 32.3 cm above the cart's oak rail.
    # Mount stepped stanchions on the measured top at 99.8 and 99.6 cm.
    box=LIB.load_asset("/Engine/BasicShapes/Cube")
    marks=[]
    for label,point,scale,yaw,finish in (
        ("Left upright",(554.1,161.6,115.3),(.056,.067,.335),15.,"Keep_Oak"),
        ("Right upright",(569.4,217.9,115.5),(.056,.067,.339),15.,"Keep_Oak"),
        ("Rail",(561.75,189.75,132.05),(.056,.653,.062),-15.,"Keep_Oak"),
        ("Left rein cleat",(554.1,161.6,133.7),(.108,.047,.034),15.,"RC22_Hame"),
        ("Right rein cleat",(569.4,217.9,134.25),(.108,.047,.034),15.,"RC22_Hame"),
    ):
        a=ACT.spawn_actor_from_object(box,u.Vector(*point),u.Rotator(yaw=yaw))
        a.set_actor_label("DC031 "+label)
        a.set_actor_scale3d(u.Vector(*scale))
        c=a.get_component_by_class(u.StaticMeshComponent)
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        c.set_material(0,materials[finish])
        marks.append(signature(a,c))
    return marks


def rain():
    existing=[a for a in ACT.get_all_level_actors() if isinstance(a,u.AmbientSound)]
    if existing:
        raise RuntimeError("Unexpected inherited ambient audio")
    path=install_rain()
    return verify_rain(path)


def verify_rain(path):
    actors=[a for a in ACT.get_all_level_actors() if isinstance(a,u.AmbientSound)]
    rain,=actors
    if rain.get_path_name()!=path or rain.get_actor_label()!="DC031 exterior rain":
        raise RuntimeError("Unexpected rain actor")
    comp=rain.get_component_by_class(u.AudioComponent)
    wave=comp.get_editor_property("sound")
    if not isinstance(wave,u.SoundWave) or not wave.get_editor_property("looping"):
        raise RuntimeError("Expected looping SoundWave")
    if wave.get_path_name()!="/Game/DC031/Audio/BellRainField.BellRainField" or not comp.get_editor_property("auto_activate"):
        raise RuntimeError("Rain binding")
    return dict(actor=path,sound=wave.get_path_name(),loop=True,
                volume=comp.get_editor_property("volume_multiplier"),
                spatial=comp.get_editor_property("attenuation_overrides").get_editor_property("spatialize"))


def audit_players(plans):
    players=[a for a in ACT.get_all_level_actors() if a.actor_has_tag("DC031.ActivityPlayback")]
    if len(players)!=len(plans):
        raise RuntimeError("Activity players")
    for p in plans:
        actor,=[a for a in players if a.get_path_name()==p["player"]]
        seq=actor.get_sequence()
        settings=actor.get_editor_property("playback_settings")
        if seq.get_path_name()!=p["sequence"] or not settings.get_editor_property("auto_play"):
            raise RuntimeError("Activity player sequence")
        (binding,track),=[(b,t) for b in seq.get_bindings() for t in b.get_tracks()]
        section,=track.get_sections()
        anim=section.get_editor_property("params").get_editor_property("animation")
        if not isinstance(track,u.MovieSceneSkeletalAnimationTrack) or anim.get_path_name()!=p["clip"]:
            raise RuntimeError("Activity saved binding")
        subject,=[a for a in ACT.get_all_level_actors() if a.actor_has_tag("DC031."+p["role"])]
        c,=[c for c in subject.get_components_by_class(u.SkeletalMeshComponent) if c.get_name()==p["component"]]
        context=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
        if list(seq.locate_bound_objects(binding,context))!=[c]:
            raise RuntimeError("Activity component did not resolve")
        if any(m is None for m in c.get_materials()) or c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION:
            raise RuntimeError("Activity mesh binding")


def main():
    stage()
    if LIB.does_asset_exist(LIVING) or LIB.does_directory_exist(NAMESPACE):
        raise FileExistsError(LIVING)
    if digest(HERE.parent/"Activity/activity.py")!=ACTIVITY_HASH:
        raise ValueError("Reviewed activity helper changed")
    old=json.loads((OUT/"Before.json").read_bytes())
    spec=json.loads((OUT/"Geometry.json").read_bytes())
    if not ED.new_level_from_template(LIVING,SOURCE):
        raise RuntimeError("Clone street")
    actor,c,bound=cart_actor()
    materials={**bound,**finishes(bound)}
    mesh=truck(spec)
    actors={}
    routines=[]
    for role,record in spec["roles"].items():
        wear,clip=import_fbx(role,record,materials)
        _,part,report=rigged_actor(role,record,wear)
        actors[role]=report
        routines.append(Routine(role,part.get_name(),clip.get_path_name(),tuple(record["bones"])))
    u.log("DC031 geometry and clips saved")
    plans=install(routines)
    cart=cart_replace(actor,c,mesh,materials)
    tied=rein_rail(materials)
    sound=rain()
    verify=survey()
    if sorted(verify["solids"])!=sorted(old["solids"]):
        raise RuntimeError("Changed protected route")
    if not ED.get_current_level().get_path_name().startswith(LIVING+".") or not ED.save_current_level():
        raise RuntimeError("Living map save")
    if not ED.load_level(SOURCE) or not ED.load_level(LIVING):
        raise RuntimeError("Reopen")
    audit_players(plans)
    if verify_rain(sound["actor"])!=sound:
        raise RuntimeError("Rain drift")
    result=survey()
    if sorted(result["solids"])!=sorted(old["solids"]):
        raise RuntimeError("Changed reopened route")
    write("Living.json",dict(level=LIVING,source=SOURCE,activity=plans,geometry=spec,cast=actors,
                             cart=cart,rein_rail=tied,audio=sound,solids=result["solids"]))
    u.log("DC031 living map reopened "+LIVING)

if __name__=="__main__":
    main()

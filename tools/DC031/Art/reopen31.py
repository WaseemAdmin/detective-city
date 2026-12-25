"""Audit the saved map and resolve the actor plus component bindings without package edits."""
from pathlib import Path
import json
import sys
import unreal as u

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from build31 import (ACT,ED,OUT,LIVING,SOURCE,stage,signature,survey,verify_rain)
from paths31 import write
from activity import Routine,sample_clip

def matches(label):
    a,=[a for a in ACT.get_all_level_actors() if a.get_actor_label()==label]
    return a


def bound(seq,binding,world,expected):
    found=list(seq.locate_bound_objects(binding,world))
    if found!=[expected]:
        raise RuntimeError(f"Unresolved sequence binding {binding.get_name()}: {found}")


def role_report(role,record,world):
    player=matches("DC031 Activity "+role)
    subject,=[a for a in ACT.get_all_level_actors() if a.actor_has_tag("DC031."+role)]
    c,=subject.get_components_by_class(u.SkeletalMeshComponent)
    if c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION or subject.actor_has_tag("MuirBlock"):
        raise RuntimeError(role+" collision")
    mesh=c.get_skeletal_mesh_asset()
    if mesh.get_path_name()!=f"/Game/DC031/Cast/{role}/{role}.{role}":
        raise RuntimeError(role+" mesh")
    if len(c.get_materials())!=len(record["slots"]) or any(not m or not m.get_path_name().startswith("/Game/DC031/Finishes/") for m in c.get_materials()):
        raise RuntimeError(role+" material binding")
    seq=player.get_sequence()
    if seq.get_path_name()!=f"/Game/DC031/Activity/LS_{role}.LS_{role}":
        raise RuntimeError(role+" sequence")
    tracks=[(b,t) for b in seq.get_bindings() for t in b.get_tracks()]
    if len(tracks)!=1 or not isinstance(tracks[0][1],u.MovieSceneSkeletalAnimationTrack):
        raise RuntimeError(role+" skeletal track")
    (binding,track),=tracks
    bound(seq,binding,world,c)
    parent=binding.get_parent()
    if parent.is_valid():
        bound(seq,parent,world,subject)
        if parent.get_tracks():
            raise RuntimeError(role+" parent has motion")
    settings=player.get_editor_property("playback_settings")
    if not settings.get_editor_property("auto_play") or settings.get_editor_property("loop_count").value!=-1:
        raise RuntimeError(role+" autoplay/loop")
    section,=track.get_sections()
    params=section.get_editor_property("params")
    clip=params.get_editor_property("animation")
    if clip.get_path_name()!=f"/Game/DC031/Cast/{role}/{role}_Anim.{role}_Anim":
        raise RuntimeError(role+" clip")
    if clip.get_editor_property("skeleton")!=mesh.get_editor_property("skeleton"):
        raise RuntimeError(role+" skeleton")
    spec=Routine(role,c.get_name(),clip.get_path_name(),tuple(record["bones"]))
    frames,audit=sample_clip(u,spec,mesh,clip)
    if seq.get_playback_end()!=frames:
        raise RuntimeError(role+" range")
    report=signature(subject,c)
    error=max(abs(x-y) for a,b in zip(report["bounds"],record["bounds_cm"]) for x,y in zip(a,b))
    if error>1.05:
        raise RuntimeError(role+" rest bounds")
    u.log(f"DC031 verified {role} owner and {c.get_name()} with {audit}")
    return dict(report,sequence=seq.get_path_name(),clip=clip.get_path_name(),component=c.get_path_name(),
                player=player.get_path_name(),rest_bounds_error_cm=error,**audit)


def audit(report="Living.json",require_rail_disabled=False):
    stage()
    if (OUT/report).exists() or not ED.load_level(LIVING):
        raise RuntimeError("Reopen guard")
    geo=json.loads((OUT/"Geometry.json").read_bytes())
    original=json.loads((OUT/"Before.json").read_bytes())
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    activity=[role_report(role,r,world) for role,r in geo["roles"].items()]
    s=survey()
    if sorted(s["solids"])!=sorted(original["solids"]):
        raise RuntimeError("31 solids")
    cart=matches("DC031 Parked Cart")
    cart_record=signature(cart,cart.get_component_by_class(u.StaticMeshComponent))
    before=next(row for row in original["actors"].values() if row["label"]=="WatchClose_Market")
    if any(cart_record[k]!=before[k] for k in ("name","p","rot","collision","actor_tags")):
        raise RuntimeError("Cart transform")
    rain=verify_rain(matches("DC031 exterior rain").get_path_name())
    rail=[]
    for name in ("Left upright","Right upright","Rail","Left rein cleat","Right rein cleat"):
        a=matches("DC031 "+name)
        c=a.get_component_by_class(u.StaticMeshComponent)
        record=signature(a,c)
        # Existing Muir sweeps exclude decorative actors by tag. These fittings
        # sit uphill of the city slice boundary on the fixed cart.
        if a.actor_has_tag("MuirBlock") or record["bounds"][0][0]<540:
            raise RuntimeError(f"Fitting outside parked rail: {name}")
        record["actor_collision"]=a.get_actor_enable_collision()
        record["profile"]=str(c.get_collision_profile_name())
        if require_rail_disabled and (record["actor_collision"] or record["profile"]!="NoCollision" or
                                      c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION):
            raise RuntimeError(f"Decorative collision remains: {name} {record}")
        rail.append(record)
    write(report,dict(level=LIVING,source=SOURCE,activity=activity,geometry=geo,
                      cart=cart_record,rein_rail=rail,audio=rain,solids=s["solids"]))
    u.log("DC031 living map reopened "+LIVING)

if __name__=="__main__":
    audit()

"""Compare the room and inherited actors in a reopened Unreal world."""
import json
import unreal as u
from paths32 import BASE

ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
ED=u.get_editor_subsystem(u.LevelEditorSubsystem)
BASELINE=json.loads((BASE/"Saved/Art031/MaterialFinal.json").read_bytes())


def xyz(v):
    return [round(k,4) for k in (v.x,v.y,v.z)]


def path(obj):
    return obj.get_path_name() if obj else None


def actors():
    return ACT.get_all_level_actors()


def one(label):
    a,=[a for a in actors() if a.get_actor_label()==label]
    return a


def bounds(a):
    p,e=a.get_actor_bounds(False)
    return [xyz(p-e),xyz(p+e)]


def component(c):
    sm=isinstance(c,u.StaticMeshComponent)
    mesh=c.get_editor_property("static_mesh") if sm else c.get_skeletal_mesh_asset()
    return dict(name=c.get_name(),mesh=path(mesh),materials=list(map(path,c.get_materials())),
                profile=str(c.get_collision_profile_name()),collision=str(c.get_collision_enabled()))


def survey():
    solids=[]
    report={}
    for a in actors():
        if a.actor_has_tag("MuirBlock"):
            solids.append([a.get_actor_label().removeprefix("Muir collision "),*xyz(a.get_actor_location()),
                           *(round(v*100,3) for v in xyz(a.get_actor_scale3d()))])
        q=a.get_actor_rotation()
        components=[c for cls in (u.StaticMeshComponent,u.SkeletalMeshComponent) for c in a.get_components_by_class(cls)]
        report[a.get_name()]=dict(label=a.get_actor_label(),kind=a.get_class().get_name(),
                                  xyz=xyz(a.get_actor_location()),rot=[round(k,6) for k in (q.pitch,q.yaw,q.roll)],
                                  scale=xyz(a.get_actor_scale3d()),tags=list(map(str,a.tags)),
                                  hidden=a.get_editor_property("hidden"),
                                  collision=a.get_actor_enable_collision(),
                                  components=sorted(map(component,components),key=lambda d:d["name"]))
    if sorted(solids)!=sorted(BASELINE["solids"]) or len(solids)!=31:
        raise ValueError("Workshop differs from DC031's 31 MuirBlock solids")
    w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    mode=path(w.get_world_settings().get_editor_property("default_game_mode"))
    if mode!="/Script/MuirPreview.MuirMode":
        raise RuntimeError(f"Unexpected game mode: {mode}")
    return dict(actors=report,solids=sorted(solids),mode=mode)


def verify_activity():
    w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    result={}
    for role in ("Horse","Residents"):
        player=one("DC031 Activity "+role)
        a,=[a for a in actors() if a.actor_has_tag("DC031."+role)]
        c,=a.get_components_by_class(u.SkeletalMeshComponent)
        seq=player.get_sequence()
        (b,t),=[(b,t) for b in seq.get_bindings() for t in b.get_tracks()]
        parent=b.get_parent()
        if not isinstance(t,u.MovieSceneSkeletalAnimationTrack):
            raise RuntimeError(f"Unexpected {role} track")
        if (list(seq.locate_bound_objects(b,w))!=[c] or
            (parent.is_valid() and (parent.get_tracks() or list(seq.locate_bound_objects(parent,w))!=[a]))):
            raise RuntimeError(f"Copied {role} level lost its saved activity")
        s,=t.get_sections()
        params=s.get_editor_property("params")
        clip=params.get_editor_property("animation")
        keep=player.get_editor_property("playback_settings")
        if (not keep.get_editor_property("auto_play") or keep.get_editor_property("loop_count").value!=-1
            or clip.get_name()!=role+"_Anim"):
            raise RuntimeError(f"Changed {role} clip or looping")
        rate=seq.get_display_rate()
        tick=seq.get_tick_resolution()
        result[role]=dict(player=player.get_name(),subject=a.get_name(),component=c.get_name(),
                          sequence=path(seq),clip=path(clip),display=[rate.numerator,rate.denominator],
                          tick=[tick.numerator,tick.denominator],
                          playback=[seq.get_playback_start(),seq.get_playback_end()],
                          section=[s.get_start_frame(),s.get_end_frame()],
                          offsets={k:params.get_editor_property(k).value for k in
                                   ("first_loop_start_frame_offset","start_frame_offset","end_frame_offset")},
                          start=keep.get_editor_property("start_time"),
                          no_camera_cuts=keep.get_editor_property("disable_camera_cuts"),
                          loop_count=keep.get_editor_property("loop_count").value)
    return result


def verify_rain():
    a,=[a for a in actors() if isinstance(a,u.AmbientSound)]
    if a.get_actor_label()!="DC031 exterior rain":
        raise RuntimeError("Unexpected rain actor")
    c=a.get_component_by_class(u.AudioComponent)
    wave=c.get_editor_property("sound")
    result=dict(sound=path(wave),loop=wave.get_editor_property("looping"),
                spatial=c.get_editor_property("attenuation_overrides").get_editor_property("spatialize"),
                volume=c.get_editor_property("volume_multiplier"))
    if any(v!=BASELINE["audio"][k] for k,v in result.items()) or not c.get_editor_property("auto_activate"):
        raise RuntimeError("Changed spatial rain")
    return result

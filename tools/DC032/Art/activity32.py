"""Keep the inherited routine's clip and timing, resolving it inside the copied map."""
import unreal as u
from audit32 import actors,one
from paths32 import NAMESPACE

LIB=u.EditorAssetLibrary
TOOLS=u.AssetToolsHelpers.get_asset_tools()


def sequence_track(seq):
    (b,t),=[(b,t) for b in seq.get_bindings() for t in b.get_tracks()]
    if not isinstance(t,u.MovieSceneSkeletalAnimationTrack):
        raise RuntimeError(f"Unexpected activity track in {seq.get_name()}")
    s,=t.get_sections()
    return b,s


def rebind():
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    for role in ("Horse","Residents"):
        player=one("DC031 Activity "+role)
        a,=[a for a in actors() if a.actor_has_tag("DC031."+role)]
        c,=a.get_components_by_class(u.SkeletalMeshComponent)
        source=player.get_sequence()
        old_binding,old_section=sequence_track(source)
        if list(source.locate_bound_objects(old_binding,world))==[c]:
            continue
        if source.get_path_name()!=f"/Game/DC031/Activity/LS_{role}.LS_{role}":
            raise RuntimeError(f"Unexpected inherited {role} sequence")
        settings=old_section.get_editor_property("params")
        clip=settings.get_editor_property("animation")
        if clip.get_editor_property("skeleton")!=c.get_skeletal_mesh_asset().get_editor_property("skeleton"):
            raise RuntimeError(f"Unexpected inherited {role} skeleton")
        seq=TOOLS.create_asset(source.get_name(),NAMESPACE+"/Activity",u.LevelSequence,u.LevelSequenceFactoryNew())
        if not seq:
            raise RuntimeError(f"Could not create workshop-local {role} sequence")
        seq.set_display_rate(source.get_display_rate())
        seq.set_tick_resolution(source.get_tick_resolution())
        seq.set_playback_start(source.get_playback_start())
        seq.set_playback_end(source.get_playback_end())
        b=seq.add_possessable(c)
        track=b.add_track(u.MovieSceneSkeletalAnimationTrack)
        s=track.add_section()
        s.set_range(old_section.get_start_frame(),old_section.get_end_frame())
        s.set_editor_property("params",settings)
        if list(seq.locate_bound_objects(b,world))!=[c] or not LIB.save_loaded_asset(seq,False):
            raise RuntimeError(f"Could not persist workshop-local {role} binding")
        player.modify()
        player.set_sequence(seq)
        u.log(f"DC032 preserved {role} from {source.get_path_name()} on {seq.get_path_name()}")

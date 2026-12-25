"""Install vetted stationary routines as additive Level Sequences in DC031."""
from dataclasses import dataclass
from math import acos, degrees, dist, floor, hypot, isfinite
from pathlib import Path


WORLD = "/Game/LivingSutherlandPassage"
STAGE = Path("C:/Hackathon/DC031/Stage")
ASSETS = "/Game/DC031/Activity"
TAG = "DC031."
PLAYER_TAG = "DC031.ActivityPlayback"
ROLES = {"Horse", "Driver", "Reader", "Worker", "Residents"}
FPS = 60


@dataclass(frozen=True)
class Routine:
    role: str
    component: str
    clip: str
    moving_bones: tuple
    fixed_bones: tuple = ()
    phase_seconds: float = 0.


def xyz(vector):
    return vector.x, vector.y, vector.z


def angle(a, b):
    left = (a.x, a.y, a.z, a.w)
    right = (b.x, b.y, b.z, b.w)
    dot = sum(x*y for x, y in zip(left, right)) / (hypot(*left) * hypot(*right))
    return degrees(2.*acos(min(1., abs(dot))))


def delta(first, second):
    translation = dist(xyz(first.translation), xyz(second.translation))
    rotation = angle(first.rotation, second.rotation)
    scale = dist(xyz(first.scale3d), xyz(second.scale3d))
    if not all(map(isfinite, (translation, rotation, scale))):
        raise ValueError("Nonfinite animation sample")
    return translation, rotation, scale


def validate_specs(routines):
    roles = set()
    for spec in routines:
        if spec.role not in ROLES or spec.role in roles:
            raise ValueError(f"Unknown or repeated role {spec.role}")
        roles.add(spec.role)
        if not spec.component or not spec.clip.startswith(("/Game/DC031/", "/MetaHumanCharacter/")):
            raise ValueError(f"Expected a reviewed clip and mesh component for {spec.role}")
        if not spec.moving_bones or set(spec.fixed_bones) & set(spec.moving_bones):
            raise ValueError(f"Specify distinct animated and fixed joint samples for {spec.role}")
        if not isfinite(spec.phase_seconds) or spec.phase_seconds < 0:
            raise ValueError(f"Invalid phase for {spec.role}")


def resolve(ue, actors, spec):
    matches = [actor for actor in actors if actor.actor_has_tag(TAG + spec.role)]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one actor with tag {TAG + spec.role}")
    actor = matches[0]
    if (actor.actor_has_tag("MuirBlock") or actor.get_editor_property("hidden")
            or "Daniel" in actor.get_class().get_path_name()):
        raise ValueError(f"Protected or hidden actor {actor.get_actor_label()}")
    components = [c for c in actor.get_components_by_class(ue.SkeletalMeshComponent)
                  if c.get_name() == spec.component]
    if len(components) != 1 or not components[0].get_skeletal_mesh_asset():
        raise ValueError(f"No matching skinned component on {actor.get_actor_label()}")
    component = components[0]
    mesh = component.get_skeletal_mesh_asset()
    clip = ue.EditorAssetLibrary.load_asset(spec.clip)
    if not isinstance(clip, ue.AnimSequence):
        raise ValueError(f"Expected Animation Sequence {spec.clip}")
    skeleton = mesh.get_editor_property("skeleton")
    if not skeleton or skeleton != clip.get_editor_property("skeleton"):
        raise ValueError(f"Asset skeleton does not match {mesh.get_path_name()}")
    if clip.get_editor_property("enable_root_motion"):
        raise ValueError(f"Stationary clip has root motion enabled: {spec.clip}")
    return actor, component, mesh, clip


def sample_clip(ue, spec, mesh, clip):
    length = ue.AnimationLibrary.get_sequence_length(clip)
    if not isfinite(length) or not .5 <= length <= 60.:
        raise ValueError(f"Invalid clip length {spec.clip}")
    frames = floor(length * FPS + 1.e-5)
    duration = min(length, frames / FPS)
    if spec.phase_seconds >= duration:
        raise ValueError(f"Phase beyond the end of {spec.clip}")
    evaluator = ue.AnimPoseExtensions
    options = ue.AnimPoseEvaluationOptions()
    options.set_editor_property("evaluation_type", ue.AnimDataEvalType.COMPRESSED)
    options.set_editor_property("optional_skeletal_mesh", mesh)
    space = ue.AnimPoseSpaces.WORLD

    def pose_at(time):
        pose = evaluator.get_anim_pose_at_time(clip, time, options)
        if not evaluator.is_valid(pose):
            raise ValueError(f"Could not evaluate {spec.clip} at {time:.3f}s")
        return pose

    first = pose_at(0.)
    names = [str(n) for n in evaluator.get_bone_names(first)]
    if not names or not set(spec.fixed_bones + spec.moving_bones) <= set(names):
        raise ValueError(f"Missing audit bones on {spec.clip}")
    fixed = set(spec.fixed_bones) | {names[0]}
    moving = set(spec.moving_bones)
    if fixed & moving:
        raise ValueError("Stationary root cannot be an animated audit joint")
    tracked = fixed | moving
    reference = {name: evaluator.get_bone_pose(first, name, space) for name in tracked}
    fixed_distance = fixed_angle = activity_distance = activity_angle = 0.
    # Evaluate at the authored display rate, with the loop boundary checked separately.
    for frame in range(1, frames + 1):
        pose = pose_at(min(frame / FPS, duration))
        for name in tracked:
            shift, turn, scale = delta(reference[name], evaluator.get_bone_pose(pose, name, space))
            if name in fixed:
                fixed_distance = max(fixed_distance, shift)
                fixed_angle = max(fixed_angle, turn)
                if shift > .5 or turn > 1. or scale > .005:
                    raise ValueError(f"{spec.role} fixed joint {name} drifts at frame {frame}")
            else:
                activity_distance = max(activity_distance, shift)
                activity_angle = max(activity_angle, turn)

    # Include the rest of the pose in the seam test to catch a snapping limb or prop.
    last = pose_at(duration)
    for name in names:
        a = evaluator.get_bone_pose(first, name, space)
        b = evaluator.get_bone_pose(last, name, space)
        shift, turn, scale = delta(a, b)
        if shift > .75 or turn > 2. or scale > .01:
            raise ValueError(f"{spec.role} loop seam snaps on {name}")
    if activity_distance < .1 and activity_angle < .5:
        raise ValueError(f"{spec.role} has no measured activity")
    return frames, {"seconds": duration, "frames": frames, "fixed_max_cm": fixed_distance,
                    "fixed_max_deg": fixed_angle, "motion_max_cm": activity_distance,
                    "motion_max_deg": activity_angle}


def make_sequence(ue, actor_tools, spec, component, clip, frames):
    name = "LS_" + spec.role
    sequence = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        name, ASSETS, ue.LevelSequence, ue.LevelSequenceFactoryNew())
    if not sequence:
        raise RuntimeError(f"Could not create {name}")
    sequence.set_display_rate(ue.FrameRate(FPS, 1))
    sequence.set_playback_start(0)
    sequence.set_playback_end(frames)
    # Bind the actual component so nothing else on a multi-part actor gets this sequence.
    binding = sequence.add_possessable(component)
    if not binding.is_valid():
        raise RuntimeError(f"Could not bind {spec.component}")
    track = binding.add_track(ue.MovieSceneSkeletalAnimationTrack)
    section = track.add_section()
    section.set_range(0, frames)
    params = section.get_editor_property("params")
    params.set_editor_property("animation", clip)
    params.set_editor_property("force_custom_mode", True)
    params.set_editor_property("skip_anim_notifiers", True)
    section.set_editor_property("params", params)

    player = actor_tools.spawn_actor_from_class(ue.LevelSequenceActor, ue.Vector(), ue.Rotator())
    if not player:
        raise RuntimeError(f"Could not place sequence player for {spec.role}")
    player.set_actor_label("DC031 Activity " + spec.role)
    player.set_editor_property("tags", [PLAYER_TAG])
    settings = ue.MovieSceneSequencePlaybackSettings()
    settings.set_editor_property("auto_play", True)
    settings.set_editor_property("loop_count", ue.MovieSceneSequenceLoopCount(value=-1))
    settings.set_editor_property("start_time", spec.phase_seconds)
    settings.set_editor_property("disable_camera_cuts", True)
    player.set_editor_property("playback_settings", settings)
    player.set_sequence(sequence)
    return sequence, player


def install(routines):
    """Preflight every routine, then add editor assets and players. Art saves the map."""
    import unreal as ue

    routines = tuple(routines)
    validate_specs(routines)
    world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if project != STAGE or world.get_path_name() != WORLD + "." + Path(WORLD).name:
        raise ValueError("Expected the DC031 living street editor world")
    if not routines:
        return []
    actor_tools = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    actors = actor_tools.get_all_level_actors()
    if any(a.actor_has_tag(PLAYER_TAG) for a in actors):
        raise ValueError("Activity players already exist")
    if sum(a.actor_has_tag("MuirBlock") for a in actors) != 31:
        raise ValueError("Expected 31 preserved movement solids")

    plans = []
    for spec in routines:
        if ue.EditorAssetLibrary.does_asset_exist(ASSETS + "/LS_" + spec.role):
            raise FileExistsError(spec.role)
        actor, component, mesh, clip = resolve(ue, actors, spec)
        frames, audit = sample_clip(ue, spec, mesh, clip)
        plans.append((spec, actor, component, clip, frames, audit))

    output = []
    for spec, actor, component, clip, frames, audit in plans:
        sequence, player = make_sequence(ue, actor_tools, spec, component, clip, frames)
        if not ue.EditorAssetLibrary.save_loaded_asset(sequence, False):
            raise RuntimeError(f"Could not save {sequence.get_path_name()}")
        output.append(dict(role=spec.role, actor=actor.get_path_name(), component=component.get_name(),
                           clip=clip.get_path_name(), sequence=sequence.get_path_name(),
                           player=player.get_path_name(), phase_seconds=spec.phase_seconds, **audit))
    return output

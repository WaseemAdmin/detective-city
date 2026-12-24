"""Move only the floating default pawn's blocked start on the first WatchClose map."""
from hashlib import sha256
from pathlib import Path

FIRST = "d4b17e7c89878e91f21c819104ba74859b167888571e34bdedd3a9f4680419f6"
LEVEL = "/Game/WatchClose"
ROOT = Path("C:/Hackathon/DC015")
BACKUP = ROOT/"WatchCloseFrames/First/WatchClose.umap"


def relocate():
    import unreal as ue

    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if project != ROOT/"Unreal" or not (project/"CityStudy.uproject").is_file():
        raise RuntimeError("Unexpected project")
    for path in (project/"Content/WatchClose.umap", BACKUP):
        if sha256(path.read_bytes()).hexdigest() != FIRST:
            raise RuntimeError(f"Unexpected revision {path}")
    editor = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    if not editor.load_level(LEVEL):
        raise RuntimeError("Could not load first WatchClose")
    if editor.get_current_level().get_path_name() != LEVEL+".WatchClose:PersistentLevel":
        raise RuntimeError("Unexpected level")
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    starts = [a for a in actors.get_all_level_actors() if isinstance(a, ue.PlayerStart)]
    start, = starts
    ue.log(f"DC020 one PlayerStart {start.get_path_name()} at {start.get_actor_location()}")
    # GameModeBase rejects starts inside the street collision and falls back to (0,0,0).
    # DefaultPawn floats. Place it clear of the entire street, behind the auto camera.
    target = ue.Vector(-10000., 0., 10000.)
    start.modify()
    start.set_actor_location(target, False, True)
    p = start.get_actor_location()
    if max(abs(p.x+10000), abs(p.y), abs(p.z-10000)) > .1:
        raise RuntimeError("Start relocation failed")
    if not editor.save_current_level():
        raise RuntimeError("WatchClose save failed")
    ue.log(f"DC020 saved isolated start {start.get_actor_location()}")


relocate()

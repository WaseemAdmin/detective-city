"""Run once per shot with the saved comparison map open and shaders compiled."""
from pathlib import Path
import unreal as ue

project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
if project != Path(__file__).resolve().parent or not (project / "ClockMatch.uproject").exists():
    raise RuntimeError("Run from the dedicated ClockMatch project.")
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
cameras = {a.get_actor_label(): a for a in actors.get_all_level_actors() if isinstance(a, ue.CameraActor)}
out = project.parent / "Results"
out.mkdir(exist_ok=True)
for name in ("Shop", "Daniel", "Street"):
    target = out / ("Unreal" + name + ".png")
    if not target.exists():
        camera = cameras.get("Match_" + name)
        if not camera:
            raise RuntimeError("Run Assemble.py or open WorkshopMap first.")
        ue.AutomationLibrary.take_high_res_screenshot(1920, 1080, str(target), camera=camera, delay=2.5)
        ue.log(f"DC014 requested {target}. Wait for the file before running again.")
        break
else:
    ue.log("DC014 all three files exist. Move them before another test.")
